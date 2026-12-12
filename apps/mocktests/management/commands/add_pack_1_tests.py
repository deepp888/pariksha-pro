import random
from django.core.management.base import BaseCommand
from django.db import transaction
from apps.exams.models import Examination, Subject
from apps.mocktests.models import MockTest, MockTestQuestion
from apps.questions.models import Question


class Command(BaseCommand):
    help = 'Add 100-mark Grammar, 100-mark Constitution, and Full-Length Test 3 (200 marks)'

    def _pick(self, slugs, count, seed):
        qs = list(Question.objects.filter(is_published=True, subject__slug__in=slugs).order_by('id'))
        random.Random(seed).shuffle(qs)
        if len(qs) < count:
            raise ValueError(f"Need {count} for {slugs}, got {len(qs)}")
        return qs[:count]

    def handle(self, *args, **options):
        lrd = Examination.objects.get(slug='gujarat-police-constable')
        gram_sub = Subject.objects.get(slug='gujarati-grammar')
        const_sub = Subject.objects.get(slug='indian-constitution')

        full_3 = (
            self._pick(['reasoning'], 30, 301)
            + self._pick(['mathematics'], 30, 302)
            + self._pick(['gujarati-grammar'], 20, 303)
            + self._pick(['indian-constitution'], 30, 304)
            + self._pick(['general-science', 'gujarat-gk', 'india-gk', 'current-affairs'], 40, 305)
            + self._pick(['history', 'geography'], 50, 306)
        )

        new_tests = [
            ('lrd-full-length-200-test-3', 'LRD સંપૂર્ણ ફુલ-લેન્થ મોક ટેસ્ટ - ૩ (૨૦૦ ગુણ)', MockTest.TestType.FULL_LENGTH, None, 180, full_3),
            ('lrd-sub-gujarati-100', 'ગુજરાતી વ્યાકરણ મહા-ટેસ્ટ (૧૦૦ પ્રશ્નો • ૧૦૦ ગુણ)', MockTest.TestType.SUBJECT_WISE, gram_sub, 75, self._pick(['gujarati-grammar'], 100, 310)),
            ('lrd-sub-constitution-100', 'ભારતીય બંધારણ મહા-ટેસ્ટ (૧૦૦ પ્રશ્નો • ૧૦૦ ગુણ)', MockTest.TestType.SUBJECT_WISE, const_sub, 75, self._pick(['indian-constitution'], 100, 311)),
        ]

        with transaction.atomic():
            for slug, title, ttype, sub_obj, dur, q_list in new_tests:
                mt, _ = MockTest.objects.update_or_create(
                    slug=slug,
                    defaults={
                        'title_gu': title,
                        'test_type': ttype,
                        'examination': lrd,
                        'subject': sub_obj,
                        'duration_minutes': dur,
                        'marks_per_question': 1.00,
                        'negative_marking_enabled': True,
                        'negative_marks_per_wrong': 0.250,
                        'is_published': True,
                        'is_demo_content': False,
                    },
                )
                mt.test_questions.all().delete()
                MockTestQuestion.objects.bulk_create([
                    MockTestQuestion(mock_test=mt, question=q, order=idx)
                    for idx, q in enumerate(q_list, start=1)
                ])
                self.stdout.write(f"  [OK] {title} -> {len(q_list)} Qs | {len(q_list)} Marks | {dur} Min")
