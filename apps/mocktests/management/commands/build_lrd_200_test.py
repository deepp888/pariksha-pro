from django.core.management.base import BaseCommand
from apps.exams.models import Examination
from apps.mocktests.models import MockTest, MockTestQuestion
from apps.questions.models import Question


class Command(BaseCommand):
    help = 'Generate an official GPRB 200-Mark (Part-A 80 + Part-B 120, 180 mins) LRD Full-Length Mock Test'

    def add_arguments(self, parser):
        parser.add_argument('--number', type=int, default=1, help='Full-length test number')

    def handle(self, *args, **options):
        num = options['number']
        lrd = Examination.objects.filter(slug='gujarat-police-constable').first()

        # Official GPRB LRD 200-Mark Weightage Blueprint
        blueprint = [
            (['reasoning'], 30),
            (['mathematics'], 30),
            (['gujarati-grammar'], 20),
            (['indian-constitution'], 30),
            (['current-affairs', 'general-science', 'gujarat-gk', 'india-gk'], 40),
            (['history', 'geography'], 50),
        ]

        selected = []
        used_ids = set()

        for slugs, quota in blueprint:
            qs = list(
                Question.objects.filter(is_published=True, subject__slug__in=slugs)
                .exclude(id__in=used_ids)
                .order_by('id')[:quota]
            )
            for q in qs:
                selected.append(q)
                used_ids.add(q.id)

        slug = f"lrd-200-mark-full-test-{num}"
        mt, _ = MockTest.objects.update_or_create(
            slug=slug,
            defaults={
                'title_gu': f"LRD ૨૦૨૬ સંપૂર્ણ ફુલ-લેન્થ મોક ટેસ્ટ - {num} (૨૦૦ ગુણ • ૩ કલાક)",
                'test_type': MockTest.TestType.FULL_LENGTH,
                'examination': lrd,
                'duration_minutes': 180,
                'marks_per_question': 1.00,
                'negative_marking_enabled': True,
                'negative_marks_per_wrong': 0.250,
                'is_published': True,
                'is_demo_content': False,
            },
        )
        mt.test_questions.all().delete()
        for idx, q in enumerate(selected, start=1):
            MockTestQuestion.objects.create(mock_test=mt, question=q, order=idx)

        self.stdout.write(self.style.SUCCESS(f"PARIKSHA PRO: '{mt.title_gu}' created with {len(selected)}/200 questions!"))
