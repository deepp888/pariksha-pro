from django.core.management.base import BaseCommand
from apps.exams.models import Examination, Subject
from apps.questions.models import Question, QuestionOption


class Command(BaseCommand):
    help = 'Seed 15 accurate Gujarati Unicode Original Practice MCQs with detailed explanations'

    def handle(self, *args, **options):
        all_exams = list(Examination.objects.filter(is_active=True))

        mcqs = [
            (
                'gujarat-gk', 'easy',
                'ગુજરાત રાજ્યની સ્થાપના ક્યારે થઈ હતી?',
                [('A', '૧ મે, ૧૯૬૦', True), ('B', '૧૫ ઓગસ્ટ, ૧૯૪૭', False), ('C', '૨૬ જાન્યુઆરી, ૧૯૫૦', False), ('D', '૧ નવેમ્બર, ૧૯૫૬', False)],
                'બૃહદ મુંબઈ રાજ્યમાંથી અલગ થઈને ૧ મે, ૧૯૬૦ ના રોજ ગુજરાત રાજ્યની સ્થાપના થઈ હતી. આ દિવસને ગુજરાત ગૌરવ દિવસ તરીકે ઉજવવામાં આવે છે.'
            ),
            (
                'gujarat-gk', 'easy',
                'ગુજરાતના પ્રથમ મુખ્યમંત્રી કોણ હતા?',
                [('A', 'ડૉ. જીવરાજ મહેતા', True), ('B', 'બળવંતરાય મહેતા', False), ('C', 'હિતેન્દ્ર દેસાઈ', False), ('D', 'માધવસિંહ સોલંકી', False)],
                'ડૉ. જીવરાજ મહેતા ૧ મે, ૧૯૬૦ થી ૧૯ સપ્ટેમ્બર, ૧૯૬૩ સુધી ગુજરાત રાજ્યના પ્રથમ મુખ્યમંત્રી રહ્યા હતા.'
            ),
            (
                'geography', 'easy',
                'ગુજરાતની સૌથી મોટી (જળરાશિની દ્રષ્ટિએ) નદી કઈ છે?',
                [('A', 'તાપી', False), ('B', 'નર્મદા', True), ('C', 'મહી', False), ('D', 'સાબરમતી', False)],
                'નર્મદા નદી ગુજરાતની જીવાદોરી અને જળરાશિની દ્રષ્ટિએ સૌથી મોટી નદી છે, જેના પર સરદાર સરોવર બંધ બાંધવામાં આવ્યો છે.'
            ),
            (
                'geography', 'easy',
                'ગીર રાષ્ટ્રીય ઉદ્યાન મુખ્યત્વે કયા વન્યપ્રાણી માટે વિશ્વપ્રસિદ્ધ છે?',
                [('A', 'બંગાળ ટાઇગર', False), ('B', 'એશિયાટિક સિંહ', True), ('C', 'એકશિંગી ગેંડો', False), ('D', 'હિમ દીપડો', False)],
                'ગુજરાતનું ગીર રાષ્ટ્રીય ઉદ્યાન એશિયાટિક સિંહોનું વિશ્વમાં એકમાત્ર કુદરતી નિવાસસ્થાન છે.'
            ),
            (
                'indian-constitution', 'medium',
                'ભારતીય બંધારણના કયા અનુચ્છેદમાં અસ્પૃશ્યતા નાબૂદીની જોગવાઈ છે?',
                [('A', 'અનુચ્છેદ ૧૪', False), ('B', 'અનુચ્છેદ ૧૫', False), ('C', 'અનુચ્છેદ ૧૭', True), ('D', 'અનુચ્છેદ ૨૧', False)],
                'ભારતીય બંધારણના ભાગ-૩ (મૂળભૂત અધિકારો) હેઠળ અનુચ્છેદ ૧૭ દ્વારા અસ્પૃશ્યતાને સંપૂર્ણપણે નાબૂદ કરવામાં આવી છે.'
            ),
            (
                'indian-constitution', 'easy',
                'ભારતીય બંધારણ સભાના કાયમી અધ્યક્ષ કોણ હતા?',
                [('A', 'ડૉ. સચ્ચિદાનંદ સિંહા', False), ('B', 'ડૉ. રાજેન્દ્ર પ્રસાદ', True), ('C', 'ડૉ. બી. આર. આંબેડકર', False), ('D', 'જવાહરલાલ નેહરુ', False)],
                '૧૧ ડિસેમ્બર, ૧૯૪૬ ના રોજ ડૉ. રાજેન્દ્ર પ્રસાદને બંધારણ સભાના કાયમી અધ્યક્ષ તરીકે ચૂંટવામાં આવ્યા હતા.'
            ),
            (
                'indian-constitution', 'medium',
                'ભારતીય બંધારણમાં મૂળભૂત ફરજો (Fundamental Duties) કયા દેશના બંધારણમાંથી લેવામાં આવી છે?',
                [('A', 'અમેરિકા', False), ('B', 'બ્રિટન', False), ('C', 'આયર્લેન્ડ', False), ('D', 'રશિયા (USSR)', True)],
                '૪૨મા બંધારણીય સુધારા (૧૯૭૬) દ્વારા સરદાર સ્વર્ણસિંહ સમિતિની ભલામણથી મૂળભૂત ફરજો (અનુચ્છેદ ૫૧-A) રશિયાના બંધારણમાંથી ઉમેરવામાં આવી છે.'
            ),
            (
                'gujarati-grammar', 'easy',
                "'માતાપિતા' શબ્દનો સમાસ ઓળખાવો.",
                [('A', 'દ્વંદ્વ સમાસ', True), ('B', 'તત્પુરુષ સમાસ', False), ('C', 'કર્મધારય સમાસ', False), ('D', 'દ્વિગુ સમાસ', False)],
                'જ્યારે બે પદો "અને" અથવા "કે" થી જોડાયેલા હોય (માતા અને પિતા), ત્યારે તેને દ્વંદ્વ સમાસ કહેવાય છે.'
            ),
            (
                'gujarati-grammar', 'easy',
                "'વિદ્યા + અર્થી' ની સાચી સંધિ શું થાય?",
                [('A', 'વિદ્યાર્થી', True), ('B', 'વિદ્યાર્થિ', False), ('C', 'વિદ્યાઅર્થી', False), ('D', 'વિદ્યર્થી', False)],
                'સ્વર સંધિના નિયમ મુજબ આ + અ = આ થાય છે. તેથી વિદ્યા + અર્થી = વિદ્યાર્થી બને છે.'
            ),
            (
                'gujarati-grammar', 'medium',
                "'ઘીના દીવા કરવા' રૂઢિપ્રયોગનો સાચો અર્થ શું થાય?",
                [('A', 'ખૂબ ખર્ચ કરવો', False), ('B', 'પૂજા કરવી', False), ('C', 'દુઃખી થવું', False), ('D', 'ખૂબ આનંદ થવો', True)],
                "'ઘીના દીવા કરવા' એટલે અત્યંત ખુશી કે આનંદ વ્યક્ત કરવો."
            ),
            (
                'mathematics', 'easy',
                'જો કોઈ વસ્તુ ₹૫૦૦ માં ખરીદીને ₹૬૦૦ માં વેચવામાં આવે, તો કેટલા ટકા નફો થાય?',
                [('A', '૧૫%', False), ('B', '૨૦%', True), ('C', '૨૫%', False), ('D', '૧૦%', False)],
                'નફો = ૬૦૦ - ૫૦૦ = ₹૧૦૦. નફાની ટકાવારી = (નફો / મૂળ કિંમત) × ૧૦૦ = (૧૦૦ / ૫૦૦) × ૧૦૦ = ૨૦%.'
            ),
            (
                'mathematics', 'easy',
                '૧૦, ૨૦, ૩૦, ૪૦ અને ૫૦ ની સરેરાશ કેટલી થાય?',
                [('A', '૨૫', False), ('B', '૩૫', False), ('C', '૩૦', True), ('D', '૪૦', False)],
                'સરેરાશ = (૧૦ + ૨૦ + ૩૦ + ૪૦ + ૫૦) / ૫ = ૧૫૦ / ૫ = ૩૦.'
            ),
            (
                'reasoning', 'medium',
                'સંખ્યા શ્રેણી પૂર્ણ કરો: ૨, ૬, ૧૨, ૨૦, ૩૦, ?',
                [('A', '૩૮', False), ('B', '૪૦', False), ('C', '૪૨', True), ('D', '૪૪', False)],
                'અહીં ક્રમશઃ +૪, +૬, +૮, +૧૦ નો વધારો થાય છે. આગળનો તફાવત +૧૨ હોવાથી ૩૦ + ૧૨ = ૪૨ આવશે.'
            ),
            (
                'history', 'easy',
                'ઈ.સ. ૧૯૩૦ માં મહાત્મા ગાંધીજીએ દાંડીકૂચની શરૂઆત ક્યાંથી કરી હતી?',
                [('A', 'પોરબંદર', False), ('B', 'બારડોલી', False), ('C', 'સાબરમતી આશ્રમ, અમદાવાદ', True), ('D', 'ખેડા', False)],
                '૧૨ માર્ચ, ૧૯૩૦ ના રોજ ગાંધીજીએ અમદાવાદના સાબરમતી આશ્રમથી ૭૮ સાથીઓ સાથે દાંડીકૂચનો પ્રારંભ કર્યો હતો.'
            ),
            (
                'general-science', 'easy',
                'પાણીનું રાસાયણિક સૂત્ર શું છે?',
                [('A', 'H₂O', True), ('B', 'CO₂', False), ('C', 'NaCl', False), ('D', 'O₂', False)],
                'પાણીનો એક અણુ હાઇડ્રોજનના બે પરમાણુ અને ઓક્સિજનના એક પરમાણુથી બનેલો હોય છે, તેથી તેનું રાસાયણિક સૂત્ર H₂O છે.'
            ),
        ]

        created_count = 0
        for sub_slug, diff, q_text, opts, exp in mcqs:
            subject = Subject.objects.filter(slug=sub_slug).first()
            if not subject:
                continue
            question, created = Question.objects.get_or_create(
                subject=subject,
                question_text_gu=q_text,
                defaults={
                    'explanation_gu': exp,
                    'difficulty': diff,
                    'source_category': Question.SourceCategory.ORIGINAL,
                    'is_demo_content': True,
                    'verification_status': Question.VerificationStatus.VERIFIED,
                    'is_published': True,
                },
            )
            if created:
                question.examinations.set(all_exams)
                for label, text, is_corr in opts:
                    QuestionOption.objects.create(
                        question=question,
                        label=label,
                        option_text_gu=text,
                        is_correct=is_corr,
                    )
                created_count += 1

        self.stdout.write(self.style.SUCCESS(f'PARIKSHA PRO: {created_count} Gujarati MCQs seeded successfully!'))
