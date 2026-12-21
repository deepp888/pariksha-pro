import json
import os
from decimal import Decimal
from io import BytesIO
from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Count, Max
from django.http import HttpResponse, JsonResponse
from django.shortcuts import resolve_url, get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from apps.exams.models import Subject
from apps.mocktests.models import MockTest, MockTestQuestion, StudentAnswer, TestAttempt
from apps.questions.models import QuestionOption

PART_A_SLUGS = {'reasoning', 'mathematics', 'gujarati-grammar'}
FREE_TRIAL_SLUGS = set()

SUBJECT_STYLE_MAP = {
    'reasoning': {'icon': 'bi-puzzle-fill', 'color': '#7C3AED', 'bg': '#F3E8FF'},
    'mathematics': {'icon': 'bi-calculator-fill', 'color': '#2563EB', 'bg': '#DBEAFE'},
    'gujarati-grammar': {'icon': 'bi-translate', 'color': '#EA580C', 'bg': '#FFEDD5'},
    'indian-constitution': {'icon': 'bi-bank2', 'color': '#0F766E', 'bg': '#CCFBF1'},
    'history': {'icon': 'bi-hourglass-split', 'color': '#B45309', 'bg': '#FEF3C7'},
    'geography': {'icon': 'bi-globe-asia-australia', 'color': '#15803D', 'bg': '#DCFCE7'},
    'general-science': {'icon': 'bi-cpu-fill', 'color': '#0284C7', 'bg': '#E0F2FE'},
    'gujarat-gk': {'icon': 'bi-star-fill', 'color': '#C2410C', 'bg': '#FFEDD5'},
    'india-gk': {'icon': 'bi-award-fill', 'color': '#4F46E5', 'bg': '#E0E7FF'},
}


def _ensure_session_key(request):
    if not request.session.session_key:
        request.session.create()
    return request.session.session_key


def _get_attempt_for_request(request, attempt_id):
    qs = TestAttempt.objects.select_related('mock_test', 'mock_test__examination')
    if request.user.is_authenticated:
        return get_object_or_404(qs, id=attempt_id, student=(request.user if request.user.is_authenticated else _get_trial_or_user(request, mock_test)))
    skey = _ensure_session_key(request)
    return get_object_or_404(qs, id=attempt_id, student__isnull=True, session_key=skey)


def _compute_part_breakdown(attempt):
    mock_test = attempt.mock_test
    mt_questions = (
        MockTestQuestion.objects.filter(mock_test=mock_test)
        .select_related('question', 'question__subject')
        .order_by('order')
    )
    answers_map = {a.question_id: a for a in attempt.answers.select_related('selected_option')}

    parts = {
        'A': {'total_q': 0, 'correct': 0, 'wrong': 0, 'option_e': 0, 'blank': 0},
        'B': {'total_q': 0, 'correct': 0, 'wrong': 0, 'option_e': 0, 'blank': 0},
    }

    for mtq in mt_questions:
        sub_slug = mtq.question.subject.slug
        key = 'A' if sub_slug in PART_A_SLUGS else 'B'
        parts[key]['total_q'] += 1
        ans = answers_map.get(mtq.question_id)
        if ans and ans.selected_option:
            if ans.selected_option.is_correct:
                parts[key]['correct'] += 1
            else:
                parts[key]['wrong'] += 1
        elif ans and ans.is_option_e:
            parts[key]['option_e'] += 1
        else:
            parts[key]['blank'] += 1

    marks_per_q = mock_test.marks_per_question
    neg = mock_test.negative_marks_per_wrong if mock_test.negative_marking_enabled else Decimal('0')

    for key in ('A', 'B'):
        p = parts[key]
        max_m = Decimal(p['total_q']) * marks_per_q
        penalized_count = p['wrong'] + p['blank']
        obt_m = (Decimal(p['correct']) * marks_per_q) - (Decimal(penalized_count) * neg)
        pct = float(max(Decimal('0'), (obt_m / max_m * Decimal('100')))) if max_m > 0 else 0.0
        p['max_marks'] = float(round(max_m, 2))
        p['obtained_marks'] = float(round(obt_m, 2))
        p['percentage'] = round(pct, 1)
        p['qualified'] = (pct >= 40.0) if p['total_q'] > 0 else True

    overall_qualified = parts['A']['qualified'] and parts['B']['qualified']
    return {'part_a': parts['A'], 'part_b': parts['B'], 'overall_qualified': overall_qualified}



def _user_has_pro(user):
    if not user or not user.is_authenticated:
        return False
    if user.is_superuser or user.is_staff:
        return True
    profile = getattr(user, 'profile', None)
    if profile and getattr(profile, 'is_lifetime_pro', False):
        return True
    from apps.accounts.models import SubscriptionPayment
    return SubscriptionPayment.objects.filter(
        user=user, status=SubscriptionPayment.Status.APPROVED
    ).exists()


def test_list(request):
    tests_qs = (
        MockTest.objects.filter(is_published=True)
        .select_related('examination', 'subject')
        .annotate(q_count=Count('test_questions'))
        .filter(q_count__gt=0)
        .order_by('-q_count', 'id')
    )

    user_best = {}
    if request.user.is_authenticated:
        completed = [TestAttempt.Status.SUBMITTED, TestAttempt.Status.AUTO_SUBMITTED]
        rows = (
            TestAttempt.objects.filter(student=(request.user if request.user.is_authenticated else _get_trial_or_user(request, mock_test)), status__in=completed)
            .values('mock_test_id')
            .annotate(best_pct=Max('percentage'), attempts=Count('id'))
        )
        user_best = {r['mock_test_id']: r for r in rows}

    full_tests, part_tests, subject_tests = [], [], []
    used_subject_slugs = set()

    for t in tests_qs:
        sub_slug = t.subject.slug if t.subject else ''
        style = SUBJECT_STYLE_MAP.get(sub_slug, {'icon': 'bi-shield-check', 'color': '#061E47', 'bg': '#EFF3F8'})
        t.ui_icon = style['icon']
        t.ui_color = style['color']
        t.ui_bg = style['bg']
        t.user_stat = user_best.get(t.id)
        t.total_marks_int = int(Decimal(t.q_count) * t.marks_per_question)
        t.is_free_trial = t.slug in FREE_TRIAL_SLUGS

        if t.q_count >= 150:
            t.ui_group = 'full'
            t.ui_icon = 'bi-trophy-fill'
            t.ui_color = '#FF6B00'
            t.ui_bg = '#FFF2E6'
            full_tests.append(t)
        elif t.subject is None and t.q_count >= 70:
            t.ui_group = 'parts'
            t.ui_icon = 'bi-layers-fill'
            t.ui_color = '#061E47'
            t.ui_bg = '#E8EEF7'
            part_tests.append(t)
        else:
            t.ui_group = 'subject'
            if sub_slug:
                used_subject_slugs.add(sub_slug)
            subject_tests.append(t)

    subjects = Subject.objects.filter(is_active=True, slug__in=used_subject_slugs).order_by('name_gu')

    is_pro = _user_has_pro(request.user)

    return render(request, 'mocktests/test_list.html', {
        'is_pro': is_pro,
        'full_tests': full_tests,
        'part_tests': part_tests,
        'subject_tests': subject_tests,
        'subjects': subjects,
        'total_tests': len(full_tests) + len(part_tests) + len(subject_tests),
        'initial_cat': request.GET.get('cat', 'all'),
        'initial_subject': request.GET.get('subject', ''),
    })


def start_test(request, slug):
    mock_test = get_object_or_404(MockTest, slug=slug, is_published=True)
    is_trial = mock_test.slug in FREE_TRIAL_SLUGS

    if not request.user.is_authenticated and not str(slug).startswith('daily-challenge'):
        messages.info(request, "મોક ટેસ્ટ આપવા માટે કૃપા કરીને લોગિન કરો. (ડેઈલી ક્વિઝ લોગિન વગર ફ્રી છે!)")
        return redirect(f"{resolve_url(settings.LOGIN_URL)}?next={request.path}")

    is_pro = _user_has_pro(request.user) or str(getattr(mock_test, 'slug', '')).startswith('daily-challenge')
    if not is_pro:
        messages.warning(request, "તમામ મોક ટેસ્ટ અનલોક કરવા માટે ₹88 લાઇફટાઇમ PRO એક્ટિવેટ કરો!")
        return redirect('pro_upgrade')

    total_qs = mock_test.test_questions.count()
    if total_qs == 0:
        messages.warning(request, "આ મોક ટેસ્ટમાં હજુ પ્રશ્નો ઉમેરવામાં આવ્યા નથી.")
        return redirect('mocktests:list')

    if request.user.is_authenticated:
        attempt = TestAttempt.objects.filter(
            student=(request.user if request.user.is_authenticated else _get_trial_or_user(request, mock_test)),
            mock_test=mock_test,
            status=TestAttempt.Status.IN_PROGRESS,
        ).first()
        if not attempt:
            attempt = TestAttempt.objects.create(
                student=(request.user if request.user.is_authenticated else _get_trial_or_user(request, mock_test)),
                mock_test=mock_test,
                total_questions=total_qs,
                total_marks=Decimal(total_qs) * mock_test.marks_per_question,
            )
    else:
        skey = _ensure_session_key(request)
        attempt = TestAttempt.objects.filter(
            student__isnull=True,
            session_key=skey,
            mock_test=mock_test,
            status=TestAttempt.Status.IN_PROGRESS,
        ).first()
        if not attempt:
            attempt = TestAttempt.objects.create(
                student=None,
                session_key=skey,
                mock_test=mock_test,
                total_questions=total_qs,
                total_marks=Decimal(total_qs) * mock_test.marks_per_question,
            )

    return redirect('mocktests:take', attempt_id=attempt.id)


def take_test(request, attempt_id):
    attempt = _get_attempt_for_request(request, attempt_id)
    if attempt.status != TestAttempt.Status.IN_PROGRESS:
        return redirect('mocktests:result', attempt_id=attempt.id)

    mock_test = attempt.mock_test
    elapsed = int((timezone.now() - attempt.started_at).total_seconds())
    remaining_seconds = max(0, (mock_test.duration_minutes * 60) - elapsed)

    if remaining_seconds == 0:
        _finalize_attempt(attempt, auto_submitted=True)
        return redirect('mocktests:result', attempt_id=attempt.id)

    mt_questions = (
        MockTestQuestion.objects.filter(mock_test=mock_test)
        .select_related('question', 'question__subject')
        .prefetch_related('question__options')
        .order_by('order')
    )
    saved_answers = {
        ans.question_id: {
            'option_id': ans.selected_option_id,
            'review': ans.is_marked_for_review,
            'option_e': ans.is_option_e,
        }
        for ans in attempt.answers.all()
    }

    questions_payload = []
    for idx, mtq in enumerate(mt_questions, start=1):
        q = mtq.question
        saved = saved_answers.get(q.id, {})
        questions_payload.append({
            'index': idx,
            'id': q.id,
            'subject': q.subject.name_gu,
            'text': q.question_text_gu,
            'options': [{'id': opt.id, 'label': opt.label, 'text': opt.option_text_gu} for opt in q.options.all()],
            'selected_option_id': saved.get('option_id'),
            'is_marked_for_review': saved.get('review', False),
            'is_option_e': saved.get('option_e', False),
        })

    return render(request, 'mocktests/take_test.html', {
        'attempt': attempt,
        'mock_test': mock_test,
        'remaining_seconds': remaining_seconds,
        'questions_json': json.dumps(questions_payload, ensure_ascii=False),
    })


@require_POST
def save_answer(request, attempt_id):
    attempt = _get_attempt_for_request(request, attempt_id)
    if attempt.status != TestAttempt.Status.IN_PROGRESS:
        return JsonResponse({'ok': False, 'error': 'Test already submitted.'}, status=400)

    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({'ok': False, 'error': 'Invalid JSON'}, status=400)

    question_id = data.get('question_id')
    option_id = data.get('option_id')
    is_review = bool(data.get('is_marked_for_review', False))
    is_option_e = bool(data.get('is_option_e', False))

    if not MockTestQuestion.objects.filter(mock_test=attempt.mock_test, question_id=question_id).exists():
        return JsonResponse({'ok': False, 'error': 'Invalid question'}, status=400)

    if is_option_e:
        selected_option = None
    else:
        selected_option = get_object_or_404(QuestionOption, id=option_id, question_id=question_id) if option_id else None

    StudentAnswer.objects.update_or_create(
        attempt=attempt,
        question_id=question_id,
        defaults={
            'selected_option': selected_option,
            'is_marked_for_review': is_review,
            'is_option_e': is_option_e,
        },
    )
    return JsonResponse({'ok': True})


def _finalize_attempt(attempt, auto_submitted=False):
    with transaction.atomic():
        attempt = TestAttempt.objects.select_for_update().get(id=attempt.id)
        if attempt.status != TestAttempt.Status.IN_PROGRESS:
            return attempt

        mock_test = attempt.mock_test
        mt_questions = list(
            MockTestQuestion.objects.filter(mock_test=mock_test)
            .select_related('question')
            .prefetch_related('question__options')
        )
        answers_map = {a.question_id: a for a in attempt.answers.select_related('selected_option')}

        correct_count = wrong_count = option_e_count = blank_count = 0
        for mtq in mt_questions:
            ans = answers_map.get(mtq.question.id)
            if ans and ans.selected_option:
                if ans.selected_option.is_correct:
                    correct_count += 1
                    ans.is_correct = True
                else:
                    wrong_count += 1
                    ans.is_correct = False
                ans.save(update_fields=['is_correct'])
            elif ans and ans.is_option_e:
                option_e_count += 1
            else:
                blank_count += 1

        total_qs = len(mt_questions)
        marks_per_q = mock_test.marks_per_question
        total_marks = Decimal(total_qs) * marks_per_q

        # Real GPRB OMR Rule: Both wrong answers AND blank (unmarked) questions deduct negative marks; Option E = 0
        penalized_total = wrong_count + blank_count
        neg_deducted = (Decimal(penalized_total) * mock_test.negative_marks_per_wrong) if mock_test.negative_marking_enabled else Decimal('0.000')
        obtained = (Decimal(correct_count) * marks_per_q) - neg_deducted
        percentage = (obtained / total_marks * Decimal('100')) if total_marks > 0 else Decimal('0.00')
        percentage = max(Decimal('0.00'), min(Decimal('100.00'), percentage))

        now = timezone.now()
        attempt.status = TestAttempt.Status.AUTO_SUBMITTED if auto_submitted else TestAttempt.Status.SUBMITTED
        attempt.submitted_at = now
        attempt.time_taken_seconds = int((now - attempt.started_at).total_seconds())
        attempt.total_questions = total_qs
        attempt.correct_count = correct_count
        attempt.wrong_count = wrong_count
        attempt.unattempted_count = option_e_count + blank_count
        attempt.negative_marks_deducted = neg_deducted
        attempt.obtained_marks = obtained
        attempt.total_marks = total_marks
        attempt.percentage = round(percentage, 2)
        attempt.save()
        return attempt


@require_POST
def submit_test(request, attempt_id):
    attempt = _get_attempt_for_request(request, attempt_id)
    _finalize_attempt(attempt, auto_submitted=(request.POST.get('auto_submit') == '1'))
    return redirect('mocktests:result', attempt_id=attempt.id)


def test_result(request, attempt_id):
    attempt = _get_attempt_for_request(request, attempt_id)
    if attempt.status == TestAttempt.Status.IN_PROGRESS:
        return redirect('mocktests:take', attempt_id=attempt.id)

    mt_questions = (
        MockTestQuestion.objects.filter(mock_test=attempt.mock_test)
        .select_related('question', 'question__subject', 'question__topic')
        .prefetch_related('question__options')
        .order_by('order')
    )
    answers_map = {a.question_id: a for a in attempt.answers.select_related('selected_option')}

    review_items = []
    subject_stats = {}
    option_e_total = 0
    blank_total = 0

    for idx, mtq in enumerate(mt_questions, start=1):
        q = mtq.question
        ans = answers_map.get(q.id)
        selected_opt = ans.selected_option if ans else None
        is_opt_e = ans.is_option_e if ans else False
        correct_opt = next((o for o in q.options.all() if o.is_correct), None)

        sub_name = q.subject.name_gu
        subject_stats.setdefault(sub_name, {'total': 0, 'correct': 0, 'wrong': 0, 'unattempted': 0})
        subject_stats[sub_name]['total'] += 1

        if selected_opt:
            status = 'correct' if selected_opt.is_correct else 'wrong'
            subject_stats[sub_name][status] += 1
        elif is_opt_e:
            status = 'option_e'
            option_e_total += 1
            subject_stats[sub_name]['unattempted'] += 1
        else:
            status = 'blank'
            blank_total += 1
            subject_stats[sub_name]['unattempted'] += 1

        review_items.append({
            'index': idx,
            'question': q,
            'selected_option': selected_opt,
            'is_option_e': is_opt_e,
            'correct_option': correct_opt,
            'status': status,
        })

    lrd_parts = _compute_part_breakdown(attempt)

    return render(request, 'mocktests/test_result.html', {
        'attempt': attempt,
        'mock_test': attempt.mock_test,
        'review_items': review_items,
        'subject_stats': subject_stats,
        'lrd_parts': lrd_parts,
        'option_e_total': option_e_total,
        'blank_total': blank_total,
    })


@login_required
def download_result_pdf(request, attempt_id):
    attempt = get_object_or_404(
        TestAttempt.objects.select_related('mock_test', 'student'),
        id=attempt_id,
        student=(request.user if request.user.is_authenticated else _get_trial_or_user(request, mock_test)),
    )
    if attempt.status == TestAttempt.Status.IN_PROGRESS:
        return redirect('mocktests:take', attempt_id=attempt.id)

    lrd_parts = _compute_part_breakdown(attempt)
    buf = BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    w, h = A4

    c.setFillColorRGB(0.024, 0.118, 0.278)
    c.rect(0, h - 110, w, 110, fill=1, stroke=0)

    c.setFillColorRGB(1, 1, 1)
    c.setFont("Helvetica-Bold", 24)
    c.drawString(40, h - 48, "PARIKSHA PRO")
    c.setFillColorRGB(1, 0.62, 0)
    c.setFont("Helvetica-Bold", 10)
    c.drawString(40, h - 68, "PREPARE  •  PRACTICE  •  PASS")
    c.setFillColorRGB(0.85, 0.90, 0.96)
    c.setFont("Helvetica", 10)
    c.drawString(40, h - 88, "GUJARAT POLICE CONSTABLE (LRD)  |  OFFICIAL PRACTICE SCORE CARD")

    y = h - 150
    c.setFillColorRGB(0.06, 0.09, 0.16)
    c.setFont("Helvetica-Bold", 13)
    c.drawString(40, y, f"Candidate: {attempt.student.first_name or attempt.student.username} (@{attempt.student.username})")
    c.setFont("Helvetica", 11)
    y -= 22
    c.drawString(40, y, f"Mock Test ID: {attempt.mock_test.slug}")
    y -= 20
    submitted_str = attempt.submitted_at.strftime('%d %b %Y, %I:%M %p') if attempt.submitted_at else '-'
    c.drawString(40, y, f"Submitted On: {submitted_str}   |   Time Taken: {attempt.time_taken_seconds // 60}m {attempt.time_taken_seconds % 60}s")

    y -= 95
    c.setFillColorRGB(0.965, 0.973, 0.984)
    c.roundRect(40, y, w - 80, 75, 10, fill=1, stroke=0)
    c.setFillColorRGB(0.024, 0.118, 0.278)
    c.setFont("Helvetica-Bold", 14)
    c.drawString(60, y + 45, f"Total Marks: {attempt.obtained_marks} / {attempt.total_marks}  ({attempt.percentage}%)")
    c.setFont("Helvetica", 11)
    c.drawString(60, y + 20, f"Correct: {attempt.correct_count}   |   Wrong: {attempt.wrong_count}   |   Unattempted/E: {attempt.unattempted_count}   |   Negative: -{attempt.negative_marks_deducted}")

    y -= 45
    c.setFillColorRGB(0.024, 0.118, 0.278)
    c.setFont("Helvetica-Bold", 13)
    c.drawString(40, y, "LRD New Pattern 40% Qualifying Rule Check:")

    y -= 26
    pa = lrd_parts['part_a']
    pb = lrd_parts['part_b']
    c.setFont("Helvetica", 11)
    if pa['total_q'] > 0:
        st_a = "QUALIFIED (>=40%)" if pa['qualified'] else "NOT QUALIFIED (<40%)"
        c.drawString(50, y, f"Part-A (Reasoning, Maths, Gujarati): {pa['obtained_marks']} / {pa['max_marks']} ({pa['percentage']}%)  ->  {st_a}")
        y -= 22
    if pb['total_q'] > 0:
        st_b = "QUALIFIED (>=40%)" if pb['qualified'] else "NOT QUALIFIED (<40%)"
        c.drawString(50, y, f"Part-B (Constitution, GK, History, Geo, Sci): {pb['obtained_marks']} / {pb['max_marks']} ({pb['percentage']}%)  ->  {st_b}")
        y -= 28

    final_status = "OVERALL LRD STATUS: QUALIFIED" if lrd_parts['overall_qualified'] else "OVERALL LRD STATUS: NEEDS IMPROVEMENT (<40% IN A PART)"
    c.setFillColorRGB(0.09, 0.64, 0.29) if lrd_parts['overall_qualified'] else c.setFillColorRGB(0.86, 0.15, 0.15)
    c.setFont("Helvetica-Bold", 12)
    c.drawString(40, y, final_status)

    c.setFillColorRGB(0.4, 0.45, 0.52)
    c.setFont("Helvetica-Oblique", 9)
    c.drawString(40, 40, "Generated by PARIKSHA PRO — For LRD Practice & Self-Assessment Only (Not an official government merit card).")
    c.save()

    response = HttpResponse(buf.getvalue(), content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="PARIKSHA_PRO_ScoreCard_{attempt.id}.pdf"'
    return response


def _get_trial_or_user(request, mock_test):
    """Allow only the 1st published MockTest for guests; lock all others."""
    if request.user.is_authenticated:
        return request.user
    first_test = MockTest.objects.filter(is_published=True).order_by('id').first()
    if first_test and mock_test.id == first_test.id:
        from django.contrib.auth import get_user_model
        User = get_user_model()
        guest, _ = User.objects.get_or_create(
            username='guest_lrd_trial',
            defaults={'first_name': 'Guest', 'last_name': 'Student', 'is_active': True},
        )
        return guest
    return None


def _resolve_mocktest_user(request, mock_test):
    """Return logged-in user, or guest user ONLY for the 1st published mock test."""
    if request.user.is_authenticated:
        return request.user
    first_test = MockTest.objects.filter(is_published=True).order_by('id').first()
    if first_test and mock_test.id == first_test.id:
        from django.contrib.auth import get_user_model
        User = get_user_model()
        guest, _ = User.objects.get_or_create(
            username='guest_lrd_trial',
            defaults={'first_name': 'Guest', 'last_name': 'Student', 'is_active': True},
        )
        return guest
    return None



def daily_challenge_go(request):
    from django.shortcuts import redirect
    latest_dc = (
        MockTest.objects.filter(is_published=True, slug__startswith='daily-challenge')
        .order_by('-id')
        .first()
    )
    if latest_dc:
        return redirect('mocktests:start', slug=latest_dc.slug)
    return redirect('mocktests:list')
