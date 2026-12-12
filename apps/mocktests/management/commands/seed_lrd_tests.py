from django.core.management.base import BaseCommand
from apps.exams.models import Examination
from apps.mocktests.models import MockTest, MockTestQuestion
from apps.questions.models import Question


class Command(BaseCommand):
    help = 'Build 5 structured LRD Mock Tests (Full Part-A+B, Part-A Special, Part-B Special, Speed Tests)'

    def handle(self, *args, **options):
        lrd = Examination.objects.filter(slug='gujarat-police-constable').first()
        part_a_qs = list(Question.objects.filter(is_published=True, subject__slug__in=['reasoning', 'mathematics', 'gujarati-grammar']).order_by('id'))
        part_b_qs = list(Question.objects.filter(is_published=True, subject__slug__in=['indian-constitution', 'history', 'geography', 'general-science', 'gujarat-gk']).order_by('id'))

        configs = [
            ('lrd-full-model-test-1', 'LRD નવી ભરતી — સંપૂર્ણ મોડેલ ટેસ્ટ ૧ (ભાગ-A + ભાગ-B)', MockTest.TestType.FULL_LENGTH, 60, part_a_qs[:25] + part_b_qs[:35]),
            ('lrd-full-model-test-2', 'LRD નવી ભરતી — સંપૂર્ણ મોડેલ ટેસ્ટ ૨ (ભાગ-A + ભાગ-B)', MockTest.TestType.FULL_LENGTH, 60, part_a_qs[25:50] + part_b_qs[25:55]),
            ('lrd-part-a-special', 'LRD ભાગ-A સ્પેશિયલ ટેસ્ટ (રીઝનિંગ + ગણિત + ગુજરાતી)', MockTest.TestType.SUBJECT_WISE, 35, part_a_qs[:40]),
            ('lrd-part-b-special', 'LRD ભાગ-B સ્પેશિયલ ટેસ્ટ (બંધારણ + ઇતિહાસ + ભૂગોળ + વિજ્ઞાન)', MockTest.TestType.SUBJECT_WISE, 40, part_b_qs[:45]),
            ('lrd-constitution-gk-sprint', 'LRD બંધારણ અને ગુજરાત GK સ્પીડ ટેસ્ટ (૨૫ પ્રશ્નો)', MockTest.TestType.TOPIC_WISE, 20, list(Question.objects.filter(is_published=True, subject__slug__in=['indian-constitution', 'gujarat-gk'])[:25])),
        ]

        for slug, title, ttype, dur, qlist in configs:
            if not qlist:
                continue
            mt, _ = MockTest.objects.update_or_create(
                slug=slug,
                defaults={
                    'title_gu': title,
                    'test_type': ttype,
                    'examination': lrd,
                    'duration_minutes': dur,
                    'marks_per_question': 1.00,
                    'negative_marking_enabled': True,
                    'negative_marks_per_wrong': 0.250,
                    'is_published': True,
                    'is_demo_content': False,
                },
            )
            mt.test_questions.all().delete()
            for idx, q in enumerate(qlist, start=1):
                MockTestQuestion.objects.create(mock_test=mt, question=q, order=idx)

        self.stdout.write(self.style.SUCCESS('PARIKSHA PRO: 5 Structured LRD Mock Tests created!'))
