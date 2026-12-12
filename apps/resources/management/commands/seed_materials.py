from datetime import date
from io import BytesIO
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from apps.exams.models import Examination, Subject
from apps.resources.models import StudyMaterial


def build_material_pdf(title_en, category_label, bullet_lines):
    buf = BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    w, h = A4

    c.setFillColorRGB(0.02, 0.12, 0.28)
    c.rect(0, h - 85, w, 85, fill=1, stroke=0)
    c.setFillColorRGB(1, 1, 1)
    c.setFont("Helvetica-Bold", 18)
    c.drawString(40, h - 42, "PARIKSHA PRO - STUDY MATERIAL (DEMO)")
    c.setFont("Helvetica", 10)
    c.drawString(40, h - 64, f"Category: {category_label} | PREPARE - PRACTICE - PASS")

    c.setFillColorRGB(0.1, 0.1, 0.1)
    c.setFont("Helvetica-Bold", 14)
    c.drawString(40, h - 125, title_en)

    y = h - 165
    c.setFont("Helvetica", 11)
    for line in bullet_lines:
        c.drawString(50, y, f"- {line}")
        y -= 24

    c.setFont("Helvetica-Oblique", 9)
    c.drawString(40, 40, "PARIKSHA PRO | Demo Study Material PDF - Upload official Gujarati PDF via Admin Panel")
    c.save()
    return buf.getvalue()


class Command(BaseCommand):
    help = 'Seed 5 clearly labeled Demo Study Material entries with generated sample PDFs'

    def handle(self, *args, **options):
        all_exams = list(Examination.objects.filter(is_active=True))
        items = [
            (
                'ગુજરાતી વ્યાકરણ: સમાસ, સંધિ અને અલંકાર શોર્ટ નોટ્સ (ડેમો)',
                'Gujarati Grammar Short Notes (Demo)',
                StudyMaterial.Category.NOTES,
                'gujarati-grammar',
                'gujarati_grammar_notes_demo.pdf',
                ['Samas types: Dvandva, Tatpurush, Karmadharay, Dvigu, Bahuvrihi.', 'Sandhi rules: Svar Sandhi, Vyanjan Sandhi, Visarg Sandhi.', 'Alankar: Shabdalanakar & Arthalanakar quick revision.'],
            ),
            (
                'ગણિત: મહત્વના સૂત્રોની શીટ — ટકાવારી, નફો-નુકસાન, વ્યાજ (ડેમો)',
                'Mathematics Formula Sheet (Demo)',
                StudyMaterial.Category.FORMULAS,
                'mathematics',
                'maths_formulas_demo.pdf',
                ['Profit % = (Profit / Cost Price) x 100', 'Simple Interest = (P x R x T) / 100', 'Speed = Distance / Time | Average = Sum / Count'],
            ),
            (
                'ભારતીય બંધારણ: મહત્વના અનુચ્છેદો અને સુધારાઓ રિવિઝન નોટ્સ (ડેમો)',
                'Indian Constitution Revision Notes (Demo)',
                StudyMaterial.Category.REVISION,
                'indian-constitution',
                'constitution_revision_demo.pdf',
                ['Article 14-18: Right to Equality | Article 17: Untouchability abolished', 'Article 19-22: Right to Freedom | Article 32: Constitutional Remedies', '42nd Amendment (1976): Added Fundamental Duties (Article 51A)'],
            ),
            (
                'ગુજરાત પોલીસ કોન્સ્ટેબલ અને PSI — પરીક્ષા અભ્યાસક્રમ માર્ગદર્શિકા (ડેમો)',
                'Gujarat Police Exam Syllabus Guide (Demo)',
                StudyMaterial.Category.SYLLABUS,
                'gujarat-gk',
                'police_syllabus_demo.pdf',
                ['Part A: Reasoning, Quantitative Aptitude, Gujarati Comprehension', 'Part B: Indian Constitution, Current Affairs, Science, Gujarat History & Geography', 'Always verify latest syllabus from official recruitment board website.'],
            ),
            (
                'ગુજરાત અને ભારત વર્તમાન પ્રવાહો — માસિક સારાંશ (ડેમો)',
                'Monthly Current Affairs Digest (Demo)',
                StudyMaterial.Category.CURRENT_AFFAIRS,
                'current-affairs',
                'current_affairs_demo.pdf',
                ['Gujarat state schemes, sports achievements, and national awards.', 'Science & technology updates and international summits.', 'Demo entry for testing Study Material Library.'],
            ),
        ]

        for title_gu, title_en, cat, sub_slug, fname, bullets in items:
            sub = Subject.objects.filter(slug=sub_slug).first()
            mat, _ = StudyMaterial.objects.update_or_create(
                title_gu=title_gu,
                defaults={
                    'category': cat,
                    'subject': sub,
                    'description_gu': 'આ ડેમો અભ્યાસ સામગ્રી છે. Admin Panel માંથી તમારી અસલી ગુજરાતી PDF અપલોડ કરી શકો છો.',
                    'source_name': 'PARIKSHA PRO (Demo Content)',
                    'published_date': date.today(),
                    'allow_download': True,
                    'is_published': True,
                },
            )
            mat.examinations.set(all_exams)
            pdf_bytes = build_material_pdf(title_en, cat, bullets)
            mat.pdf_file.save(fname, ContentFile(pdf_bytes), save=True)

        self.stdout.write(self.style.SUCCESS('PARIKSHA PRO: 5 Demo Study Materials with PDFs seeded!'))
