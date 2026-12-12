from io import BytesIO
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from apps.exams.models import Examination
from apps.resources.models import PreviousPaper


def build_demo_pdf(exam_name_en, title_en, year):
    buffer = BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4

    # Page 1
    c.setFillColorRGB(0.02, 0.12, 0.28)
    c.rect(0, height - 90, width, 90, fill=1, stroke=0)
    c.setFillColorRGB(1, 1, 1)
    c.setFont("Helvetica-Bold", 20)
    c.drawString(40, height - 45, "PARIKSHA PRO - DEMO MODEL PAPER")
    c.setFont("Helvetica", 11)
    c.drawString(40, height - 68, f"{exam_name_en} | Year: {year} | PREPARE - PRACTICE - PASS")

    c.setFillColorRGB(0.1, 0.1, 0.1)
    c.setFont("Helvetica-Bold", 13)
    c.drawString(40, height - 130, f"Paper: {title_en}")
    c.setFont("Helvetica", 11)
    c.drawString(40, height - 155, "Note: This is a sample Demo Model Paper generated for PDF.js viewer testing.")
    c.drawString(40, height - 175, "Replace with verified official PDFs via Admin Panel.")

    y = height - 220
    sample_qs = [
        ("Q1. When was Gujarat state established?", "A) 1 May 1960   B) 15 Aug 1947   C) 26 Jan 1950   D) 1 Nov 1956"),
        ("Q2. Which is the capital of Gujarat?", "A) Ahmedabad   B) Surat   C) Gandhinagar   D) Vadodara"),
        ("Q3. Gir National Park is famous for:", "A) Bengal Tiger   B) Asiatic Lion   C) Rhino   D) Snow Leopard"),
        ("Q4. Longest river flowing through Gujarat:", "A) Sabarmati   B) Tapi   C) Narmada   D) Mahi"),
    ]
    for q, opts in sample_qs:
        c.setFont("Helvetica-Bold", 11)
        c.drawString(40, y, q)
        c.setFont("Helvetica", 10)
        c.drawString(55, y - 18, opts)
        y -= 55

    c.setFont("Helvetica-Oblique", 9)
    c.drawString(40, 40, "PARIKSHA PRO | Demo PDF - Page 1 of 2")
    c.showPage()

    # Page 2
    c.setFont("Helvetica-Bold", 16)
    c.drawString(40, height - 60, "PARIKSHA PRO - Demo Answer Key (Page 2)")
    c.setFont("Helvetica", 11)
    c.drawString(40, height - 100, "Q1 -> A (1 May 1960)")
    c.drawString(40, height - 125, "Q2 -> C (Gandhinagar)")
    c.drawString(40, height - 150, "Q3 -> B (Asiatic Lion)")
    c.drawString(40, height - 175, "Q4 -> C (Narmada)")
    c.setFont("Helvetica-Oblique", 9)
    c.drawString(40, 40, "PARIKSHA PRO | Demo PDF - Page 2 of 2")
    c.save()

    return buffer.getvalue()


class Command(BaseCommand):
    help = 'Seed clearly labeled demo model papers with generated sample PDFs'

    def handle(self, *args, **options):
        demos = [
            ('gujarat-police-constable', 'ગુજરાત પોલીસ કોન્સ્ટેબલ — ડેમો મોડેલ પેપર ૨૦૨૫', 'Constable Demo Paper 2025', 2025),
            ('gujarat-police-psi', 'ગુજરાત પોલીસ PSI — ડેમો મોડેલ પેપર ૨૦૨૫', 'PSI Demo Paper 2025', 2025),
            ('gpsc-class-1-2', 'GPSC વર્ગ ૧ અને ૨ — ડેમો મોડેલ પેપર ૨૦૨૪', 'GPSC Class 1-2 Demo Paper 2024', 2024),
            ('revenue-talati', 'રેવન્યુ તલાટી — ડેમો મોડેલ પેપર ૨૦૨૪', 'Revenue Talati Demo Paper 2024', 2024),
        ]

        for slug, title_gu, title_en, year in demos:
            exam = Examination.objects.filter(slug=slug).first()
            if exam:
                paper, _ = PreviousPaper.objects.update_or_create(
                    examination=exam,
                    title_gu=title_gu,
                    defaults={
                        'exam_year': year,
                        'paper_type': PreviousPaper.PaperType.MODEL,
                        'language': 'ગુજરાતી',
                        'is_official_verified': False,
                        'verification_notes': 'Sample demo PDF for development.',
                        'is_published': True,
                    },
                )
                pdf_bytes = build_demo_pdf(exam.name_en, title_en, year)
                paper.pdf_file.save(f"{slug}_demo_{year}.pdf", ContentFile(pdf_bytes), save=True)

        self.stdout.write(self.style.SUCCESS('PARIKSHA PRO: 4 Demo Papers with real 2-page PDFs generated!'))
