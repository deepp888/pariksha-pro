import csv
import io
import re
from django.contrib import admin, messages
from django.db import transaction
from django.http import HttpResponse
from django.shortcuts import redirect, render
from django.urls import path
from django.utils.text import slugify
from apps.engagement.models import AuditLog
from apps.exams.models import Examination, Subject
from apps.mocktests.models import MockTest, MockTestQuestion
from apps.questions.models import ContentVerification, Question, QuestionOption

GUJARATI_REGEX = re.compile(r'[\u0A80-\u0AFF]')


def _get_client_ip(request):
    xff = request.META.get('HTTP_X_FORWARDED_FOR')
    return xff.split(',')[0].strip() if xff else request.META.get('REMOTE_ADDR')


class QuestionOptionInline(admin.TabularInline):
    model = QuestionOption
    extra = 4
    max_num = 4


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ('short_question', 'subject', 'difficulty', 'source_category', 'verification_status', 'is_published', 'is_demo_content')
    list_filter = ('subject', 'difficulty', 'source_category', 'verification_status', 'is_published', 'is_demo_content')
    search_fields = ('question_text_gu', 'explanation_gu', 'original_exam_name')
    filter_horizontal = ('examinations',)
    inlines = [QuestionOptionInline]
    actions = ['verify_and_publish', 'mark_disputed']
    change_list_template = 'admin/questions/question/change_list.html'

    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path('import-csv/', self.admin_site.admin_view(self.import_csv_view), name='questions_question_import_csv'),
            path('download-csv-template/', self.admin_site.admin_view(self.download_csv_template), name='questions_question_csv_template'),
        ]
        return custom_urls + urls

    @admin.display(description='પ્રશ્ન')
    def short_question(self, obj):
        return obj.question_text_gu[:75]

    @admin.action(description='પસંદ કરેલ પ્રશ્નોને Verify અને Publish કરો')
    def verify_and_publish(self, request, queryset):
        count = queryset.update(
            verification_status=Question.VerificationStatus.VERIFIED,
            is_published=True,
            is_demo_content=False,
            reviewed_by=request.user,
        )
        AuditLog.objects.create(
            actor=request.user,
            action='BULK_VERIFY_PUBLISH',
            target_model='Question',
            details={'count': count},
            ip_address=_get_client_ip(request),
        )
        self.message_user(request, f"{count} પ્રશ્નો સફળતાપૂર્વક Verify અને Publish થયા.")

    @admin.action(description='વિવાદિત (Disputed) તરીકે ફ્લેગ કરો અને Unpublish કરો')
    def mark_disputed(self, request, queryset):
        count = queryset.update(
            verification_status=Question.VerificationStatus.DISPUTED,
            is_published=False,
        )
        AuditLog.objects.create(
            actor=request.user,
            action='BULK_MARK_DISPUTED',
            target_model='Question',
            details={'count': count},
            ip_address=_get_client_ip(request),
        )
        self.message_user(request, f"{count} પ્રશ્નોને Disputed તરીકે ફ્લેગ કરવામાં આવ્યા.")

    def download_csv_template(self, request):
        response = HttpResponse(content_type='text/csv; charset=utf-8-sig')
        response['Content-Disposition'] = 'attachment; filename="pariksha_pro_lrd_questions_template.csv"'
        writer = csv.writer(response)
        writer.writerow([
            'subject_slug', 'difficulty', 'question_text_gu',
            'option_a', 'option_b', 'option_c', 'option_d',
            'correct_option', 'explanation_gu', 'source_category', 'exam_year'
        ])
        writer.writerow([
            'indian-constitution', 'medium', 'ભારતીય બંધારણના કયા અનુચ્છેદમાં સમાનતાનો અધિકાર આપવામાં આવ્યો છે?',
            'અનુચ્છેદ ૧૪', 'અનુચ્છેદ ૧૯', 'અનુચ્છેદ ૨૧', 'અનુચ્છેદ ૩૨',
            'A', 'અનુચ્છેદ ૧૪ કાયદા સમક્ષ સમાનતા અને કાયદાનું સમાન રક્ષણ સુનિશ્ચિત કરે છે.', 'pyq', '2022'
        ])
        return response

    def import_csv_view(self, request):
        if request.method == 'POST' and request.FILES.get('csv_file'):
            csv_file = request.FILES['csv_file']
            auto_publish = request.POST.get('auto_publish') == 'on'
            create_test = request.POST.get('create_mock_test') == 'on'
            mock_test_title = (request.POST.get('mock_test_title') or '').strip()
            mock_test_duration = int(request.POST.get('mock_test_duration') or 180)

            if not csv_file.name.lower().endswith('.csv'):
                messages.error(request, "કૃપા કરીને ફક્ત .csv ફાઇલ અપલોડ કરો.")
                return redirect('..')

            try:
                decoded = csv_file.read().decode('utf-8-sig')
            except UnicodeDecodeError:
                messages.error(request, "ફાઇલ UTF-8 ફોર્મેટમાં નથી. Excel માં 'CSV UTF-8 (Comma delimited)' તરીકે સેવ કરો.")
                return redirect('..')

            lrd_exam = Examination.objects.filter(slug='gujarat-police-constable').first()
            reader = csv.DictReader(io.StringIO(decoded))
            created_count, skipped_duplicates, error_rows = 0, 0, []
            imported_or_matched_qs = []

            with transaction.atomic():
                for row_num, row in enumerate(reader, start=2):
                    q_text = (row.get('question_text_gu') or '').strip()
                    sub_slug = (row.get('subject_slug') or '').strip()
                    correct_opt = (row.get('correct_option') or '').strip().upper()
                    exp_gu = (row.get('explanation_gu') or '').strip()
                    difficulty = (row.get('difficulty') or 'medium').strip().lower()
                    source_cat = (row.get('source_category') or 'original').strip().lower()
                    exam_year_raw = (row.get('exam_year') or '').strip()

                    if not q_text or not GUJARATI_REGEX.search(q_text):
                        error_rows.append(f"Row {row_num}: ગુજરાતી યુનિકોડ પ્રશ્ન જરૂરી છે.")
                        continue

                    existing_q = Question.objects.filter(question_text_gu__iexact=q_text).first()
                    if existing_q:
                        skipped_duplicates += 1
                        imported_or_matched_qs.append(existing_q)
                        continue

                    subject = Subject.objects.filter(slug=sub_slug).first()
                    if not subject:
                        error_rows.append(f"Row {row_num}: અમાન્ય subject_slug '{sub_slug}'.")
                        continue

                    if correct_opt not in ('A', 'B', 'C', 'D'):
                        error_rows.append(f"Row {row_num}: correct_option ફક્ત A/B/C/D હોવો જોઈએ.")
                        continue

                    opts = {
                        'A': (row.get('option_a') or '').strip(),
                        'B': (row.get('option_b') or '').strip(),
                        'C': (row.get('option_c') or '').strip(),
                        'D': (row.get('option_d') or '').strip(),
                    }
                    if not all(opts.values()):
                        error_rows.append(f"Row {row_num}: ચારેય વિકલ્પો (A, B, C, D) ભરવા જરૂરી છે.")
                        continue

                    q = Question.objects.create(
                        subject=subject,
                        question_text_gu=q_text,
                        explanation_gu=exp_gu or 'સમજૂતી ઉમેરવાની બાકી છે.',
                        difficulty=difficulty if difficulty in ('easy', 'medium', 'hard') else 'medium',
                        source_category=source_cat if source_cat in ('pyq', 'original', 'expert') else 'original',
                        exam_year=int(exam_year_raw) if exam_year_raw.isdigit() else None,
                        verification_status=Question.VerificationStatus.VERIFIED if auto_publish else Question.VerificationStatus.PENDING,
                        is_published=auto_publish,
                        is_demo_content=False,
                        reviewed_by=request.user if auto_publish else None,
                    )
                    if lrd_exam:
                        q.examinations.add(lrd_exam)

                    for label, text in opts.items():
                        QuestionOption.objects.create(
                            question=q,
                            label=label,
                            option_text_gu=text,
                            is_correct=(label == correct_opt),
                        )
                    created_count += 1
                    imported_or_matched_qs.append(q)

                created_test_title = None
                if create_test and imported_or_matched_qs:
                    title = mock_test_title or f"LRD મોક ટેસ્ટ ({len(imported_or_matched_qs)} પ્રશ્નો)"
                    base_slug = slugify(title) or f"lrd-csv-test-{MockTest.objects.count() + 1}"
                    slug = base_slug
                    counter = 1
                    while MockTest.objects.filter(slug=slug).exists():
                        slug = f"{base_slug}-{counter}"
                        counter += 1

                    mt = MockTest.objects.create(
                        title_gu=title,
                        slug=slug,
                        test_type=MockTest.TestType.FULL_LENGTH if len(imported_or_matched_qs) >= 100 else MockTest.TestType.SUBJECT_WISE,
                        examination=lrd_exam,
                        duration_minutes=mock_test_duration,
                        marks_per_question=1.00,
                        negative_marking_enabled=True,
                        negative_marks_per_wrong=0.250,
                        is_published=auto_publish,
                        is_demo_content=False,
                    )
                    for idx, q_obj in enumerate(imported_or_matched_qs, start=1):
                        MockTestQuestion.objects.get_or_create(mock_test=mt, question=q_obj, defaults={'order': idx})
                    created_test_title = mt.title_gu

            AuditLog.objects.create(
                actor=request.user,
                action='CSV_BULK_IMPORT',
                target_model='Question',
                details={
                    'created': created_count,
                    'duplicates_skipped': skipped_duplicates,
                    'errors': len(error_rows),
                    'mock_test_created': created_test_title,
                },
                ip_address=_get_client_ip(request),
            )

            msg = f"CSV ઇમ્પોર્ટ પૂર્ણ: {created_count} નવા પ્રશ્નો ઉમેરાયા, {skipped_duplicates} ડુપ્લિકેટ સ્કિપ થયા."
            if created_test_title:
                msg += f" | નવો મોક ટેસ્ટ '{created_test_title}' પણ બની ગયો!"
            messages.success(request, msg)
            if error_rows:
                messages.warning(request, "ભૂલો: " + " | ".join(error_rows[:5]))
            return redirect('..')

        context = {
            **self.admin_site.each_context(request),
            'title': 'ગુજરાતી પ્રશ્નો Bulk CSV Import — PARIKSHA PRO',
            'subjects': Subject.objects.filter(is_active=True),
        }
        return render(request, 'admin/questions/question/import_csv.html', context)


@admin.register(ContentVerification)
class ContentVerificationAdmin(admin.ModelAdmin):
    list_display = ('content_type', 'object_id', 'action', 'reviewer', 'created_at')
    list_filter = ('content_type', 'action')
