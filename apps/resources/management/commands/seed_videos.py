from django.core.management.base import BaseCommand
from apps.exams.models import Examination, Subject
from apps.resources.models import VideoLecture


class Command(BaseCommand):
    help = 'Seed clearly labeled demo YouTube lecture entries (no fabricated real video IDs)'

    def handle(self, *args, **options):
        all_exams = list(Examination.objects.filter(is_active=True))
        demos = [
            ('gujarati-grammar', 'ગુજરાતી વ્યાકરણ: સમાસ અને સંધિ સંપૂર્ણ લેકચર (ડેમો)', 'DEMO_VID_01', 'PARIKSHA PRO Demo Channel'),
            ('indian-constitution', 'ભારતીય બંધારણ: મૂળભૂત અધિકારો અને અનુચ્છેદો (ડેમો)', 'DEMO_VID_02', 'PARIKSHA PRO Demo Channel'),
            ('mathematics', 'ગણિત: ટકાવારી અને નફો-નુકસાન શોર્ટકટ ટ્રિક્સ (ડેમો)', 'DEMO_VID_03', 'PARIKSHA PRO Demo Channel'),
            ('reasoning', 'રીઝનિંગ: સંખ્યા શ્રેણી અને કોડિંગ-ડિકોડિંગ (ડેમો)', 'DEMO_VID_04', 'PARIKSHA PRO Demo Channel'),
            ('gujarat-gk', 'ગુજરાતનો ઇતિહાસ અને સાંસ્કૃતિક વારસો (ડેમો)', 'DEMO_VID_05', 'PARIKSHA PRO Demo Channel'),
        ]

        for sub_slug, title, vid_id, channel in demos:
            sub = Subject.objects.filter(slug=sub_slug).first()
            if not sub:
                continue
            v, _ = VideoLecture.objects.update_or_create(
                youtube_video_id=vid_id,
                defaults={
                    'title_gu': title,
                    'youtube_url': 'https://www.youtube.com/',
                    'channel_name': channel,
                    'subject': sub,
                    'language': 'ગુજરાતી',
                    'description_gu': 'આ ડેમો એન્ટ્રી છે. Admin Panel માં અસલી YouTube URL અને Video ID ઉમેરીને લાઈવ લેકચર પ્રકાશિત કરો.',
                    'embed_allowed': False,
                    'is_verified': False,
                    'is_published': True,
                },
            )
            v.examinations.set(all_exams)

        self.stdout.write(self.style.SUCCESS('PARIKSHA PRO: 5 Demo Video Lecture entries seeded!'))
