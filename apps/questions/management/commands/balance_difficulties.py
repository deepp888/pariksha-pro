from django.core.management.base import BaseCommand
from django.db import transaction
from apps.exams.models import Subject
from apps.questions.models import Question


class Command(BaseCommand):
    help = 'Properly classify published LRD questions into Easy, Medium, and Hard across all subjects'

    def handle(self, *args, **options):
        hard_keywords = [
            'ચક્રવૃદ્ધિ', 'કારીગરો', 'સાંકેતિક', 'અનુચ્છેદ ૧', 'અનુચ્છેદ ૨', 'અનુચ્છેદ ૩',
            'સુધારો', 'અનુસૂચિ', 'મહાભિયોગ', 'વટહુકમ', 'રિટ', 'બહુવ્રીહિ', 'અવ્યયીભાવ',
            'વિસર્ગ', 'વ્યંજન સંધિ', 'સાચી જોડણી', 'રાસાયણિક સૂત્ર', 'UNESCO', 'શિલાલેખ',
            'સમિતિ', 'કેબિનેટ', 'કટોકટી', 'ઘટતી સંખ્યા', 'દિવસ પછી',
        ]
        medium_keywords = [
            'સમાસ', 'સંધિ', 'અલંકાર', 'રૂઢિપ્રયોગ', 'શબ્દસમૂહ', 'તળપદા',
            'ગુ.સા.અ.', 'લ.સા.અ.', 'ગુણોત્તર', 'ક્ષેત્રફળ', 'વર્તુળ', 'સમઘન',
            'સરવાળો', 'અક્ષર શ્રેણી', 'દિશા', 'બંધારણ', 'અનુચ્છેદ', 'યુદ્ધ', 'સત્યાગ્રહ',
            'બંધ', 'અભયારણ્ય', 'સાધન', 'ઉણપ', 'મુખ્ય મથક',
        ]

        updated = []
        for sub in Subject.objects.filter(is_active=True):
            qs = list(Question.objects.filter(subject=sub, is_published=True).order_by('id'))
            if not qs:
                continue

            # Score each question for difficulty
            scored = []
            for idx, q in enumerate(qs):
                txt = q.question_text_gu
                score = 0
                if any(k in txt for k in hard_keywords):
                    score += 3
                if any(k in txt for k in medium_keywords):
                    score += 1
                if len(txt) > 65:
                    score += 1
                scored.append((score, idx, q))

            # Sort highest complexity first so top ~22% = hard, next ~38% = medium, rest ~40% = easy
            scored.sort(key=lambda x: (x[0], x[1]), reverse=True)
            total = len(scored)
            hard_cut = max(1, int(total * 0.22))
            med_cut = hard_cut + max(1, int(total * 0.38))

            for rank, (_, _, q) in enumerate(scored):
                if rank < hard_cut:
                    new_diff = Question.Difficulty.HARD
                elif rank < med_cut:
                    new_diff = Question.Difficulty.MEDIUM
                else:
                    new_diff = Question.Difficulty.EASY

                if q.difficulty != new_diff:
                    q.difficulty = new_diff
                    updated.append(q)

        with transaction.atomic():
            if updated:
                Question.objects.bulk_update(updated, ['difficulty'], batch_size=500)

        easy_c = Question.objects.filter(is_published=True, difficulty='easy').count()
        med_c = Question.objects.filter(is_published=True, difficulty='medium').count()
        hard_c = Question.objects.filter(is_published=True, difficulty='hard').count()
        self.stdout.write(self.style.SUCCESS(
            f"Difficulty balanced! Easy={easy_c}, Medium={med_c}, Hard={hard_c} (Updated {len(updated)} questions)"
        ))
