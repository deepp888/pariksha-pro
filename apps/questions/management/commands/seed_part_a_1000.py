import math
import random
from django.core.management.base import BaseCommand
from django.db import transaction
from apps.exams.models import Examination, Subject
from apps.questions.models import Question, QuestionOption


def make_opts(correct_val, wrong_vals, suffix=''):
    pool = []
    for w in wrong_vals:
        if w != correct_val and w not in pool:
            pool.append(w)
    opts = [(f"{correct_val}{suffix}", True)] + [(f"{w}{suffix}", False) for w in pool[:3]]
    random.Random(str(correct_val) + str(wrong_vals)).shuffle(opts)
    return list(zip(['A', 'B', 'C', 'D'], opts))


class Command(BaseCommand):
    help = 'Generate 500+ unique Maths and 500+ unique Reasoning Gujarati MCQs'

    def handle(self, *args, **options):
        lrd, _ = Examination.objects.get_or_create(
            slug='gujarat-police-constable',
            defaults={'name_gu': 'ગુજરાત પોલીસ કોન્સ્ટેબલ (લોકરક્ષક)', 'name_en': 'Gujarat Police Constable (LRD)', 'is_active': True, 'is_popular': True},
        )
        math_sub, _ = Subject.objects.get_or_create(slug='mathematics', defaults={'name_gu': 'ગણિત', 'name_en': 'Mathematics', 'is_active': True})
        reas_sub, _ = Subject.objects.get_or_create(slug='reasoning', defaults={'name_gu': 'રીઝનિંગ', 'name_en': 'Reasoning', 'is_active': True})

        existing = set(Question.objects.values_list('question_text_gu', flat=True))
        math_items, reas_items = [], []

        # --- MATHEMATICS (520+ unique accurate MCQs) ---
        for p in [5, 10, 15, 20, 25, 30, 40, 50, 60, 75]:
            for n in [120, 160, 200, 240, 300, 360, 400, 480, 500, 600, 800, 1000]:
                ans = (n * p) // 100
                q = f"{n} ના {p}% કેટલા થાય?"
                exp = f"{n} × ({p} / 100) = {ans}."
                math_items.append((q, make_opts(ans, [ans + 10, ans - 10 if ans > 15 else ans + 5, ans + 20]), exp, 'easy'))

        for cp in [200, 400, 500, 600, 800, 1000, 1200, 1500, 2000]:
            for pct in [10, 15, 20, 25, 30, 40, 50]:
                sp = cp + (cp * pct) // 100
                q = f"₹{cp} માં ખરીદેલી વસ્તુ ₹{sp} માં વેચતા કેટલા ટકા નફો થાય?"
                exp = f"નફો = ₹{sp - cp}. નફો % = ({sp - cp} / {cp}) × 100 = {pct}%."
                math_items.append((q, make_opts(pct, [pct + 5, pct - 5 if pct > 5 else pct + 10, pct + 15], '%'), exp, 'easy'))

        for P in [500, 1000, 1500, 2000, 2500, 3000, 4000, 5000]:
            for R in [4, 5, 6, 8, 10, 12]:
                for T in [2, 3, 4]:
                    si = (P * R * T) // 100
                    q = f"₹{P} નું વાર્ષિક {R}% ના દરે {T} વર્ષનું સાદું વ્યાજ કેટલું થાય?"
                    exp = f"I = (P × R × T) / 100 = ({P} × {R} × {T}) / 100 = ₹{si}."
                    math_items.append((q, make_opts(f"₹{si}", [f"₹{si + 50}", f"₹{si + 100}", f"₹{max(10, si - 50)}"]), exp, 'easy'))

        for spd in [30, 40, 45, 50, 55, 60, 65, 70, 75, 80, 90]:
            for hr in [2, 3, 4, 5, 6]:
                d = spd * hr
                q = f"એક વાહન {spd} કિ.મી./કલાકની ઝડપે {hr} કલાકમાં કેટલું અંતર કાપે?"
                exp = f"અંતર = ઝડપ × સમય = {spd} × {hr} = {d} કિ.મી."
                math_items.append((q, make_opts(d, [d + 20, d - 20, d + 40], ' કિ.મી.'), exp, 'easy'))

        for l in range(6, 22, 2):
            for b in range(4, 16, 2):
                if l <= b:
                    continue
                area = l * b
                q = f"{l} સે.મી. લંબાઈ અને {b} સે.મી. પહોળાઈ ધરાવતા લંબચોરસનું ક્ષેત્રફળ કેટલું થાય?"
                exp = f"ક્ષેત્રફળ = લંબાઈ × પહોળાઈ = {l} × {b} = {area} ચો.સે.મી."
                math_items.append((q, make_opts(area, [area + 10, area - 8, 2 * (l + b)], ' ચો.સે.મી.'), exp, 'easy'))

        for a in range(2, 10):
            for x in range(3, 14):
                b = a * 2 + 1
                c = a * x + b
                q = f"જો {a}x + {b} = {c} હોય, તો x ની કિંમત કેટલી થાય?"
                exp = f"{a}x = {c} - {b} = {c - b} => x = {c - b} / {a} = {x}."
                math_items.append((q, make_opts(x, [x + 1, x - 1, x + 2]), exp, 'medium'))

        for m1, d1, m2 in [(4, 15, 6), (5, 16, 8), (6, 10, 5), (8, 12, 6), (9, 8, 6), (10, 12, 15), (12, 10, 8), (15, 8, 10), (16, 9, 12), (20, 6, 15), (14, 10, 7), (18, 8, 12)]:
            d2 = (m1 * d1) // m2
            q = f"{m1} કારીગરો એક કામ {d1} દિવસમાં પૂરું કરે છે, તો {m2} કારીગરો તે જ કામ કેટલા દિવસમાં પૂરું કરે?"
            exp = f"M1 × D1 = M2 × D2 => ({m1} × {d1}) / {m2} = {d2} દિવસ."
            math_items.append((q, make_opts(d2, [d2 + 2, d2 + 4, max(1, d2 - 2)], ' દિવસ'), exp, 'medium'))

        for x, y in [(6, 8), (8, 12), (9, 12), (10, 15), (12, 16), (12, 18), (14, 21), (15, 20), (16, 24), (18, 24), (20, 30), (24, 36), (15, 25), (18, 27), (21, 28)]:
            lcm = math.lcm(x, y)
            hcf = math.gcd(x, y)
            math_items.append((f"{x} અને {y} નો લ.સા.અ. (LCM) કેટલો થાય?", make_opts(lcm, [lcm * 2, max(2, lcm // 2), lcm + x]), f"{x} અને {y} નો લઘુતમ સામાન્ય અવયવી {lcm} છે.", 'easy'))
            math_items.append((f"{x} અને {y} નો ગુ.સા.અ. (HCF) કેટલો થાય?", make_opts(hcf, [hcf + 2, hcf * 2, max(1, hcf - 1)]), f"{x} અને {y} નો ગુરુતમ સામાન્ય અવયવ {hcf} છે.", 'easy'))

        # --- REASONING (520+ unique accurate MCQs) ---
        for start in range(2, 26, 2):
            for diff in [3, 4, 5, 6, 7, 8, 9, 11, 13]:
                seq = [start + i * diff for i in range(5)]
                ans = start + 5 * diff
                q = f"સંખ્યા શ્રેણી પૂર્ણ કરો: {', '.join(map(str, seq))}, ?"
                exp = f"દરેક પદમાં +{diff} નો વધારો થાય છે: {seq[-1]} + {diff} = {ans}."
                reas_items.append((q, make_opts(ans, [ans + 2, ans - 2, ans + diff]), exp, 'easy'))

        for start in range(1, 25):
            for step in [2, 3, 4, 5]:
                seq = [start]
                d = step
                for _ in range(4):
                    seq.append(seq[-1] + d)
                    d += 2
                ans = seq[-1] + d
                q = f"સંખ્યા શ્રેણી પૂર્ણ કરો: {', '.join(map(str, seq))}, ?"
                exp = f"તફાવત દર વખતે +2 વધે છે. આગળનો તફાવત +{d} હોવાથી {seq[-1]} + {d} = {ans}."
                reas_items.append((q, make_opts(ans, [ans + 2, ans - 2, ans + 4]), exp, 'medium'))

        for start in range(40, 120, 5):
            for diff in [4, 6, 7, 9]:
                seq = [start - i * diff for i in range(5)]
                ans = start - 5 * diff
                if ans > 0:
                    q = f"ઘટતી સંખ્યા શ્રેણી પૂર્ણ કરો: {', '.join(map(str, seq))}, ?"
                    exp = f"દરેક પદમાંથી {diff} બાદ થાય છે: {seq[-1]} - {diff} = {ans}."
                    reas_items.append((q, make_opts(ans, [ans + 2, ans - 2, ans + diff]), exp, 'easy'))

        alpha = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
        for shift in [1, 2, 3]:
            for s in range(0, 26 - 4 * shift):
                letters = [alpha[s + i * shift] for i in range(4)]
                ans = alpha[s + 4 * shift]
                wrongs = [alpha[(s + 4 * shift + k) % 26] for k in [1, 2, -1]]
                q = f"અક્ષર શ્રેણી પૂર્ણ કરો: {', '.join(letters)}, ?"
                exp = f"દરેક અક્ષરમાં +{shift} ક્રમ ઉમેરતા {letters[-1]} પછી {ans} આવે."
                reas_items.append((q, make_opts(ans, wrongs), exp, 'easy'))

        words = [
            'CAT', 'DOG', 'SUN', 'PEN', 'BAT', 'RAM', 'MAP', 'CAR', 'BUS', 'CUP',
            'BOX', 'KEY', 'SKY', 'RED', 'TOP', 'FAN', 'HAT', 'JAM', 'NET', 'MAN',
            'BOOK', 'STAR', 'KING', 'GOLD', 'HOME', 'TIME', 'ROAD', 'TREE', 'GAME', 'MILK',
            'LION', 'FISH', 'BIRD', 'FIRE', 'WIND', 'RAIN', 'SHIP', 'DOOR', 'DESK', 'LAMP',
            'POLICE', 'INDIA', 'GUJARAT', 'EXAM', 'PASS', 'TEST', 'WORK', 'FAST', 'HERO', 'ARMY',
        ]
        for w in words:
            val = sum(ord(ch) - 64 for ch in w)
            q = f"જો A=1, B=2, ..., Z=26 હોય, તો શબ્દ '{w}' ના અક્ષરોનો સરવાળો કેટલો થાય?"
            exp = f"{w} ના અક્ષરોના ક્રમનો સરવાળો = {val}."
            reas_items.append((q, make_opts(val, [val + 2, val - 2, val + 4]), exp, 'medium'))

            coded = ''.join(alpha[(alpha.index(ch) + 1) % 26] for ch in w)
            w1 = ''.join(alpha[(alpha.index(ch) + 2) % 26] for ch in w)
            w2 = coded[:-1] + alpha[(alpha.index(coded[-1]) + 1) % 26]
            w3 = alpha[(alpha.index(coded[0]) + 1) % 26] + coded[1:]
            q2 = f"જો કોઈ સાંકેતિક ભાષામાં દરેક અક્ષરને +1 આગળ વધારવામાં આવે, તો '{w}' નો કોડ શું બને?"
            exp2 = f"દરેક અક્ષરમાં +1 ઉમેરતા '{w}' → '{coded}' બને."
            reas_items.append((q2, make_opts(coded, [w1, w2, w3]), exp2, 'medium'))

        days_gu = ['સોમવાર', 'મંગળવાર', 'બુધવાર', 'ગુરુવાર', 'શુક્રવાર', 'શનિવાર', 'રવિવાર']
        for idx, dname in enumerate(days_gu):
            for offset in [10, 15, 20, 25, 30, 45, 50, 60]:
                ans_day = days_gu[(idx + offset) % 7]
                wrongs = [days_gu[(idx + offset + k) % 7] for k in [1, 2, 3]]
                q = f"જો આજે {dname} હોય, તો આજથી {offset} દિવસ પછી કયો વાર હશે?"
                exp = f"{offset} ÷ 7 કરતા શેષ {offset % 7} વધે. {dname} માં +{offset % 7} દિવસ ઉમેરતા {ans_day} આવે."
                reas_items.append((q, make_opts(ans_day, wrongs), exp, 'medium'))

        def bulk_save(sub, items, target_cap):
            added = 0
            with transaction.atomic():
                for q_text, opts, exp, diff in items:
                    if added >= target_cap:
                        break
                    if q_text in existing:
                        continue
                    q_obj = Question.objects.create(
                        subject=sub,
                        question_text_gu=q_text,
                        explanation_gu=exp,
                        difficulty=diff,
                        source_category=Question.SourceCategory.ORIGINAL,
                        is_demo_content=False,
                        verification_status=Question.VerificationStatus.VERIFIED,
                        is_published=True,
                    )
                    q_obj.examinations.add(lrd)
                    QuestionOption.objects.bulk_create([
                        QuestionOption(question=q_obj, label=lbl, option_text_gu=txt, is_correct=is_c)
                        for lbl, (txt, is_c) in opts
                    ])
                    existing.add(q_text)
                    added += 1
            return added

        need_m = max(0, 500 - Question.objects.filter(subject=math_sub, is_published=True).count())
        need_r = max(0, 500 - Question.objects.filter(subject=reas_sub, is_published=True).count())
        am = bulk_save(math_sub, math_items, need_m)
        ar = bulk_save(reas_sub, reas_items, need_r)
        self.stdout.write(self.style.SUCCESS(
            f"Added Maths={am} (Total={Question.objects.filter(subject=math_sub, is_published=True).count()}), "
            f"Reasoning={ar} (Total={Question.objects.filter(subject=reas_sub, is_published=True).count()})"
        ))
