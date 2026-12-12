import random
from django.core.management.base import BaseCommand
from django.db import transaction
from apps.exams.models import Examination, Subject
from apps.mocktests.models import DailyChallenge, MockTest, MockTestQuestion
from apps.questions.models import Question


class Command(BaseCommand):
    help = 'Delete all incomplete/demo tests and build 12 100%-complete LRD tests with exact marks and timelines'

    def _pick(self, slugs, count, seed_offset=0):
        qs = list(Question.objects.filter(is_published=True, subject__slug__in=slugs).order_by('id'))
        rng = random.Random(100 + seed_offset)
        rng.shuffle(qs)
        if len(qs) < count:
            raise ValueError(f"Insufficient questions for {slugs}: need {count}, found {len(qs)}")
        return qs[:count]

    def handle(self, *args, **options):
        lrd = Examination.objects.get(slug='gujarat-police-constable')
        subs = {s.slug: s for s in Subject.objects.all()}

        # 1. Remove ALL old/incomplete/demo mock tests & stale daily challenges
        with transaction.atomic():
            DailyChallenge.objects.all().delete()
            deleted_count, _ = MockTest.objects.all().delete()
        self.stdout.write(f"Purane / incomplete tests delete kiye: {deleted_count}")

        # Exact LRD Blueprints
        full_1 = (
            self._pick(['reasoning'], 30, 1)
            + self._pick(['mathematics'], 30, 1)
            + self._pick(['gujarati-grammar'], 20, 1)
            + self._pick(['indian-constitution'], 30, 1)
            + self._pick(['general-science', 'gujarat-gk', 'india-gk', 'current-affairs'], 40, 1)
            + self._pick(['history', 'geography'], 50, 1)
        )
        full_2 = (
            self._pick(['reasoning'], 30, 2)
            + self._pick(['mathematics'], 30, 2)
            + self._pick(['gujarati-grammar'], 20, 2)
            + self._pick(['indian-constitution'], 30, 2)
            + self._pick(['general-science', 'gujarat-gk', 'india-gk', 'current-affairs'], 40, 2)
            + self._pick(['history', 'geography'], 50, 2)
        )
        part_a_80 = (
            self._pick(['reasoning'], 30, 3)
            + self._pick(['mathematics'], 30, 3)
            + self._pick(['gujarati-grammar'], 20, 3)
        )
        part_b_120 = (
            self._pick(['indian-constitution'], 30, 4)
            + self._pick(['general-science', 'gujarat-gk', 'india-gk', 'current-affairs'], 40, 4)
            + self._pick(['history', 'geography'], 50, 4)
        )

        test_specs = [
            # Full-Length (200 Qs • 200 Marks • 180 Mins)
            ('lrd-full-length-200-test-1', 'LRD સંપૂર્ણ ફુલ-લેન્થ મોક ટેસ્ટ - ૧ (૨૦૦ ગુણ)', MockTest.TestType.FULL_LENGTH, None, 180, 200, full_1),
            ('lrd-full-length-200-test-2', 'LRD સંપૂર્ણ ફુલ-લેન્થ મોક ટેસ્ટ - ૨ (૨૦૦ ગુણ)', MockTest.TestType.FULL_LENGTH, None, 180, 200, full_2),
            # Part-A (80 Qs • 80 Marks • 75 Mins) & Part-B (120 Qs • 120 Marks • 105 Mins)
            ('lrd-part-a-80-complete', 'LRD ભાગ-A સંપૂર્ણ ટેસ્ટ (૮૦ પ્રશ્નો • ૮૦ ગુણ)', MockTest.TestType.FULL_LENGTH, None, 75, 80, part_a_80),
            ('lrd-part-b-120-complete', 'LRD ભાગ-B સંપૂર્ણ ટેસ્ટ (૧૨૦ પ્રશ્નો • ૧૨૦ ગુણ)', MockTest.TestType.FULL_LENGTH, None, 105, 120, part_b_120),
            # Subject-Wise Complete Tests (50 Qs • 50 Marks • Proper Timeline)
            ('lrd-sub-reasoning-50', 'રીઝનિંગ સંપૂર્ણ ટેસ્ટ (૫૦ પ્રશ્નો • ૫૦ ગુણ)', MockTest.TestType.SUBJECT_WISE, subs.get('reasoning'), 45, 50, self._pick(['reasoning'], 50, 11)),
            ('lrd-sub-maths-50', 'ગણિત સંપૂર્ણ ટેસ્ટ (૫૦ પ્રશ્નો • ૫૦ ગુણ)', MockTest.TestType.SUBJECT_WISE, subs.get('mathematics'), 45, 50, self._pick(['mathematics'], 50, 12)),
            ('lrd-sub-gujarati-50', 'ગુજરાતી વ્યાકરણ સંપૂર્ણ ટેસ્ટ (૫૦ પ્રશ્નો • ૫૦ ગુણ)', MockTest.TestType.SUBJECT_WISE, subs.get('gujarati-grammar'), 40, 50, self._pick(['gujarati-grammar'], 50, 13)),
            ('lrd-sub-constitution-50', 'ભારતીય બંધારણ સંપૂર્ણ ટેસ્ટ (૫૦ પ્રશ્નો • ૫૦ ગુણ)', MockTest.TestType.SUBJECT_WISE, subs.get('indian-constitution'), 40, 50, self._pick(['indian-constitution'], 50, 14)),
            ('lrd-sub-history-50', 'ઇતિહાસ સંપૂર્ણ ટેસ્ટ (૫૦ પ્રશ્નો • ૫૦ ગુણ)', MockTest.TestType.SUBJECT_WISE, subs.get('history'), 40, 50, self._pick(['history'], 50, 15)),
            ('lrd-sub-geography-50', 'ભૂગોળ સંપૂર્ણ ટેસ્ટ (૫૦ પ્રશ્નો • ૫૦ ગુણ)', MockTest.TestType.SUBJECT_WISE, subs.get('geography'), 40, 50, self._pick(['geography'], 50, 16)),
            ('lrd-sub-science-50', 'સામાન્ય વિજ્ઞાન સંપૂર્ણ ટેસ્ટ (૫૦ પ્રશ્નો • ૫૦ ગુણ)', MockTest.TestType.SUBJECT_WISE, subs.get('general-science'), 40, 50, self._pick(['general-science'], 50, 17)),
            ('lrd-sub-gk-50', 'ગુજરાત અને ભારત GK સંપૂર્ણ ટેસ્ટ (૫૦ પ્રશ્નો • ૫૦ ગુણ)', MockTest.TestType.SUBJECT_WISE, subs.get('gujarat-gk'), 40, 50, self._pick(['gujarat-gk', 'india-gk'], 50, 18)),
        ]

        with transaction.atomic():
            for slug, title, ttype, sub_obj, dur, expected_n, q_list in test_specs:
                assert len(q_list) == expected_n, f"{slug}: Expected {expected_n}, got {len(q_list)}"
                mt = MockTest.objects.create(
                    title_gu=title,
                    slug=slug,
                    test_type=ttype,
                    examination=lrd,
                    subject=sub_obj,
                    duration_minutes=dur,
                    marks_per_question=1.00,
                    negative_marking_enabled=True,
                    negative_marks_per_wrong=0.250,
                    is_published=True,
                    is_demo_content=False,
                )
                MockTestQuestion.objects.bulk_create([
                    MockTestQuestion(mock_test=mt, question=q, order=idx)
                    for idx, q in enumerate(q_list, start=1)
                ])
                self.stdout.write(f"  [OK] {title}  ->  {len(q_list)} Qs | {len(q_list)} Marks | {dur} Min")

        self.stdout.write(self.style.SUCCESS("ALL 12 COMPLETE LRD MOCK TESTS BUILT & VERIFIED!"))
