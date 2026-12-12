from django.core.management.base import BaseCommand
from apps.exams.models import Examination, ExamPattern, Subject, Topic


class Command(BaseCommand):
    help = 'Seed initial 8 Gujarat Government Exams, Exam Patterns, 10 Subjects and Topics'

    def handle(self, *args, **options):
        exams_data = [
            {
                'name_gu': 'ગુજરાત પોલીસ કોન્સ્ટેબલ (લોકરક્ષક)',
                'name_en': 'Gujarat Police Constable (LRD)',
                'slug': 'gujarat-police-constable',
                'conducting_body': 'LRB Gujarat',
                'icon_class': 'bi-shield-check',
                'is_popular': True,
                'display_order': 1,
                'description_gu': 'ગુજરાત પોલીસ ભરતી બોર્ડ દ્વારા લેવાતી લોકરક્ષક દળ (LRD) ની પરીક્ષા માટે સંપૂર્ણ તૈયારી.',
                'official_syllabus_gu': 'ભાગ-A: રીઝનિંગ, ડેટા ઇન્ટરપ્રિટેશન, ગણિત, ગુજરાતી ભાષા સમજ.\nભાગ-B: ભારતનું બંધારણ, વર્તમાન પ્રવાહો, વિજ્ઞાન, ગુજરાતનો ઇતિહાસ અને ભૂગોળ.',
                'pattern': {'stage': 'લેખિત પરીક્ષા (MCQ)', 'qs': 200, 'marks': 200, 'dur': 180, 'neg': 0.250},
            },
            {
                'name_gu': 'ગુજરાત પોલીસ PSI',
                'name_en': 'Gujarat Police PSI',
                'slug': 'gujarat-police-psi',
                'conducting_body': 'GPRB',
                'icon_class': 'bi-award',
                'is_popular': True,
                'display_order': 2,
                'description_gu': 'પોલીસ સબ ઇન્સ્પેક્ટર (PSI) ની પરીક્ષા માટે બંધારણ, રીઝનિંગ, ગુજરાતી અને અંગ્રેજીની સંપૂર્ણ તૈયારી.',
                'official_syllabus_gu': 'પેપર-૧ (MCQ): રીઝનિંગ, ગણિત, ભારતનું બંધારણ, જાહેર વહીવટ, ઇતિહાસ, ભૂગોળ, વર્તમાન પ્રવાહો.\nપેપર-૨: ગુજરાતી અને અંગ્રેજી ભાષા કૌશલ્ય.',
                'pattern': {'stage': 'પેપર-૧ (MCQ)', 'qs': 200, 'marks': 200, 'dur': 180, 'neg': 0.250},
            },
            {
                'name_gu': 'GPSC વર્ગ ૧ અને ૨',
                'name_en': 'GPSC Class 1 and 2',
                'slug': 'gpsc-class-1-2',
                'conducting_body': 'GPSC',
                'icon_class': 'bi-bank',
                'is_popular': True,
                'display_order': 3,
                'description_gu': 'ગુજરાત જાહેર સેવા આયોગ (GPSC) વર્ગ ૧ અને ૨ ની પ્રિલિમ્સ અને મેઇન્સ પરીક્ષા માટે.',
                'official_syllabus_gu': 'સામાન્ય અભ્યાસ ૧: ઇતિહાસ, સાંસ્કૃતિક વારસો, ભારતીય બંધારણ, તાર્કિક કસોટી.\nસામાન્ય અભ્યાસ ૨: અર્થતંત્ર, ભૂગોળ, વિજ્ઞાન અને ટેકનોલોજી, વર્તમાન પ્રવાહો.',
                'pattern': {'stage': 'પ્રિલિમ્સ (GS-1 & GS-2)', 'qs': 200, 'marks': 200, 'dur': 180, 'neg': 0.333},
            },
            {
                'name_gu': 'રેવન્યુ તલાટી',
                'name_en': 'Revenue Talati',
                'slug': 'revenue-talati',
                'conducting_body': 'GSSSB / Revenue',
                'icon_class': 'bi-file-earmark-text',
                'is_popular': True,
                'display_order': 4,
                'description_gu': 'મહેસૂલ તલાટી પરીક્ષા માટે ગુજરાતી વ્યાકરણ, ગણિત અને ગુજરાતના સામાન્ય જ્ઞાનની તૈયારી.',
                'official_syllabus_gu': 'ગુજરાતી વ્યાકરણ, સામાન્ય જ્ઞાન, ભારતીય બંધારણ, ગણિત, રીઝનિંગ અને વર્તમાન પ્રવાહો.',
                'pattern': {'stage': 'લેખિત પરીક્ષા', 'qs': 100, 'marks': 100, 'dur': 60, 'neg': 0.250},
            },
            {
                'name_gu': 'જુનિયર ક્લાર્ક',
                'name_en': 'Junior Clerk',
                'slug': 'junior-clerk',
                'conducting_body': 'GSSSB / GPSSB',
                'icon_class': 'bi-laptop',
                'is_popular': True,
                'display_order': 5,
                'description_gu': 'જુનિયર ક્લાર્ક અને CCE પરીક્ષા માટે સમયબદ્ધ ઓનલાઈન મોક ટેસ્ટ અને પ્રશ્નબેંક.',
                'official_syllabus_gu': 'રીઝનિંગ, ગણિત, ગુજરાતી વ્યાકરણ, અંગ્રેજી વ્યાકરણ, સામાન્ય જ્ઞાન.',
                'pattern': {'stage': 'પ્રિલિમ્સ (CCE)', 'qs': 100, 'marks': 100, 'dur': 60, 'neg': 0.250},
            },
            {
                'name_gu': 'GSSSB પરીક્ષાઓ (CCE)',
                'name_en': 'GSSSB Examinations',
                'slug': 'gsssb-exams',
                'conducting_body': 'GSSSB',
                'icon_class': 'bi-building-check',
                'is_popular': True,
                'display_order': 6,
                'description_gu': 'ગુજરાત ગૌણ સેવા પસંદગી મંડળ દ્વારા લેવાતી વિવિધ વર્ગ-૩ ની સ્પર્ધાત્મક પરીક્ષાઓ.',
                'official_syllabus_gu': 'સંયુક્ત સ્પર્ધાત્મક પરીક્ષા (CCE) મુજબ રીઝનિંગ, ગણિત, ગુજરાતી અને અંગ્રેજી.',
                'pattern': {'stage': 'CCE પ્રિલિમ્સ', 'qs': 100, 'marks': 100, 'dur': 60, 'neg': 0.250},
            },
            {
                'name_gu': 'ફોરેસ્ટ ગાર્ડ (વનરક્ષક)',
                'name_en': 'Forest Guard',
                'slug': 'forest-guard',
                'conducting_body': 'Gujarat Forest Dept',
                'icon_class': 'bi-tree',
                'is_popular': False,
                'display_order': 7,
                'description_gu': 'વનરક્ષક પરીક્ષા માટે પર્યાવરણ, વન્યજીવ, ભૂગોળ અને ગુજરાતી વ્યાકરણની ખાસ તૈયારી.',
                'official_syllabus_gu': 'પર્યાવરણ અને વન્યજીવ (૫૦%), સામાન્ય જ્ઞાન, સામાન્ય ગણિત, ગુજરાતી ભાષા.',
                'pattern': {'stage': 'લેખિત પરીક્ષા', 'qs': 100, 'marks': 200, 'dur': 120, 'neg': 0.250},
            },
            {
                'name_gu': 'અન્ય ગુજરાત સરકારી પરીક્ષાઓ',
                'name_en': 'Other Gujarat Government Examinations',
                'slug': 'other-gujarat-exams',
                'conducting_body': 'Gujarat Govt',
                'icon_class': 'bi-mortarboard',
                'is_popular': False,
                'display_order': 8,
                'description_gu': 'TET, TAT, હાઈકોર્ટ ક્લાર્ક અને અન્ય ગુજરાત રાજ્યની ભરતી પરીક્ષાઓ.',
                'official_syllabus_gu': 'સંબંધિત પરીક્ષાના અધિકૃત જાહેરનામા મુજબ સામાન્ય જ્ઞાન, ગુજરાતી, ગણિત અને રીઝનિંગ.',
                'pattern': {'stage': 'સામાન્ય પેટર્ન', 'qs': 100, 'marks': 100, 'dur': 90, 'neg': 0.250},
            },
        ]

        created_exams = []
        for item in exams_data:
            pat = item.pop('pattern')
            exam, _ = Examination.objects.update_or_create(slug=item['slug'], defaults=item)
            ExamPattern.objects.update_or_create(
                examination=exam,
                stage_name_gu=pat['stage'],
                defaults={
                    'total_questions': pat['qs'],
                    'total_marks': pat['marks'],
                    'duration_minutes': pat['dur'],
                    'negative_marking_enabled': True,
                    'negative_marks_per_wrong': pat['neg'],
                    'is_current': True,
                },
            )
            created_exams.append(exam)

        subjects_data = [
            ('ગુજરાતી વ્યાકરણ', 'Gujarati Grammar', 'gujarati-grammar', ['સમાસ', 'સંધિ', 'અલંકાર', 'સમાનાર્થી શબ્દો', 'વિરુદ્ધાર્થી શબ્દો', 'જોડણી', 'રૂઢિપ્રયોગ', 'કહેવતો']),
            ('ભારતીય બંધારણ', 'Indian Constitution', 'indian-constitution', ['બંધારણની રચના', 'મૂળભૂત અધિકારો', 'મૂળભૂત ફરજો', 'રાષ્ટ્રપતિ', 'સંસદ', 'સુપ્રીમ કોર્ટ', 'રાજ્ય સરકાર']),
            ('ઇતિહાસ', 'History', 'history', ['ગુજરાતનો પ્રાચીન ઇતિહાસ', 'મધ્યકાલીન ગુજરાત', 'આધુનિક ભારત અને સ્વાતંત્ર્ય સંગ્રામ']),
            ('ભૂગોળ', 'Geography', 'geography', ['ગુજરાતની નદીઓ અને પર્વતો', 'ગુજરાતના જિલ્લાઓ', 'ભારતની ભૂગોળ']),
            ('સામાન્ય વિજ્ઞાન', 'General Science', 'general-science', ['ભૌતિક વિજ્ઞાન', 'રસાયણ વિજ્ઞાન', 'જીવ વિજ્ઞાન']),
            ('ગણિત', 'Mathematics', 'mathematics', ['ટકાવારી', 'નફો અને નુકસાન', 'સરેરાશ', 'ગુણોત્તર', 'સમય અને અંતર', 'સાદું વ્યાજ']),
            ('રીઝનિંગ', 'Reasoning', 'reasoning', ['સંખ્યા શ્રેણી', 'અક્ષર શ્રેણી', 'કોડિંગ-ડિકોડિંગ', 'દિશા પરીક્ષણ', 'રક્ત સંબંધ', 'વર્ગીકરણ']),
            ('ગુજરાતનું સામાન્ય જ્ઞાન', 'Gujarat GK', 'gujarat-gk', ['ગુજરાતની સ્થાપના', 'સાંસ્કૃતિક વારસો અને મેળાઓ', 'પ્રખ્યાત સ્થળો']),
            ('ભારતનું સામાન્ય જ્ઞાન', 'India GK', 'india-gk', ['રાષ્ટ્રીય પ્રતીકો', 'મહત્વના પુરસ્કારો', 'આંતરરાષ્ટ્રીય સંસ્થાઓ']),
            ('વર્તમાન પ્રવાહો', 'Current Affairs', 'current-affairs', ['ગુજરાત વર્તમાન પ્રવાહો', 'રાષ્ટ્રીય સમાચાર', 'રમતગમત અને વિજ્ઞાન']),
        ]

        for idx, (name_gu, name_en, slug, topics) in enumerate(subjects_data, start=1):
            sub, _ = Subject.objects.update_or_create(
                slug=slug,
                defaults={'name_gu': name_gu, 'name_en': name_en, 'display_order': idx, 'is_active': True},
            )
            sub.examinations.set(created_exams)
            for t_idx, t_name in enumerate(topics, start=1):
                Topic.objects.update_or_create(
                    subject=sub,
                    slug=f"{slug}-t{t_idx}",
                    defaults={'name_gu': t_name, 'display_order': t_idx, 'is_active': True},
                )

        self.stdout.write(self.style.SUCCESS('PARIKSHA PRO: 8 Exams, Patterns, 10 Subjects & Topics seeded successfully!'))
