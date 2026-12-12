from django.core.management.base import BaseCommand
from apps.exams.models import Examination
from apps.mocktests.models import MockTest, MockTestQuestion
from apps.questions.models import Question


class Command(BaseCommand):
    help = 'Seed 2 ready-to-take Demo Gujarati Mock Tests from published questions'

    def handle(self, *args, **options):
        questions = list(Question.objects.filter(is_published=True)[:15])
        if not questions:
            self.stdout.write(self.style.WARNING('No published questions found. Run seed_questions first.'))
            return

        constable = Examination.objects.filter(slug='gujarat-police-constable').first()
        psi = Examination.objects.filter(slug='gujarat-police-psi').first()

        t1, _ = MockTest.objects.update_or_create(
            slug='constable-demo-mock-test-1',
            defaults={
                'title_gu': 'ગુજરાત પોલીસ કોન્સ્ટેબલ — ડેમો મોક ટેસ્ટ ૧',
                'test_type': MockTest.TestType.FULL_LENGTH,
                'examination': constable,
                'duration_minutes': 15,
                'marks_per_question': 1.00,
                'negative_marking_enabled': True,
                'negative_marks_per_wrong': 0.250,
                'is_published': True,
                'is_demo_content': True,
            },
        )
        for idx, q in enumerate(questions, start=1):
            MockTestQuestion.objects.update_or_create(mock_test=t1, question=q, defaults={'order': idx})

        t2, _ = MockTest.objects.update_or_create(
            slug='psi-quick-practice-test-1',
            defaults={
                'title_gu': 'PSI અને GPSC — ઝડપી પ્રેક્ટિસ ટેસ્ટ (૧૦ પ્રશ્નો)',
                'test_type': MockTest.TestType.SUBJECT_WISE,
                'examination': psi,
                'duration_minutes': 10,
                'marks_per_question': 1.00,
                'negative_marking_enabled': True,
                'negative_marks_per_wrong': 0.333,
                'is_published': True,
                'is_demo_content': True,
            },
        )
        for idx, q in enumerate(questions[:10], start=1):
            MockTestQuestion.objects.update_or_create(mock_test=t2, question=q, defaults={'order': idx})

        self.stdout.write(self.style.SUCCESS('PARIKSHA PRO: 2 Demo Gujarati Mock Tests seeded successfully!'))
