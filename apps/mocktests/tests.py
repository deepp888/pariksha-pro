import json
from decimal import Decimal
from django.test import Client, TestCase
from django.urls import reverse
from apps.accounts.models import User
from apps.exams.models import Examination, Subject
from apps.mocktests.models import MockTest, MockTestQuestion, TestAttempt
from apps.questions.models import Question, QuestionOption
from apps.resources.models import PreviousPaper, VideoLecture


class ParikshaProEndToEndTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.student = User.objects.create_user(
            username='student1',
            email='student1@example.com',
            password='StrongPassword@123',
            role=User.Role.STUDENT,
        )
        self.exam = Examination.objects.create(
            name_gu='ગુજરાત પોલીસ કોન્સ્ટેબલ',
            name_en='Gujarat Police Constable',
            slug='test-constable',
            description_gu='ટેસ્ટ પરીક્ષા',
            is_active=True,
        )
        self.subject = Subject.objects.create(
            name_gu='ગુજરાતનું સામાન્ય જ્ઞાન',
            name_en='Gujarat GK',
            slug='test-gujarat-gk',
            is_active=True,
        )

        # Create 2 Gujarati MCQs
        self.q1 = Question.objects.create(
            subject=self.subject,
            question_text_gu='ગુજરાત રાજ્યની સ્થાપના ક્યારે થઈ હતી?',
            explanation_gu='૧ મે, ૧૯૬૦ ના રોજ.',
            is_published=True,
        )
        self.q1_a = QuestionOption.objects.create(question=self.q1, label='A', option_text_gu='૧ મે, ૧૯૬૦', is_correct=True)
        self.q1_b = QuestionOption.objects.create(question=self.q1, label='B', option_text_gu='૧૫ ઓગસ્ટ, ૧૯૪૭', is_correct=False)

        self.q2 = Question.objects.create(
            subject=self.subject,
            question_text_gu='ગુજરાતનું પાટનગર કયું છે?',
            explanation_gu='ગાંધીનગર.',
            is_published=True,
        )
        self.q2_a = QuestionOption.objects.create(question=self.q2, label='A', option_text_gu='અમદાવાદ', is_correct=False)
        self.q2_b = QuestionOption.objects.create(question=self.q2, label='B', option_text_gu='ગાંધીનગર', is_correct=True)

        # Create MockTest with 0.25 negative marking
        self.mock_test = MockTest.objects.create(
            title_gu='ડેમો ટેસ્ટ ૧',
            slug='demo-test-1',
            examination=self.exam,
            duration_minutes=15,
            marks_per_question=Decimal('1.00'),
            negative_marking_enabled=True,
            negative_marks_per_wrong=Decimal('0.250'),
            is_published=True,
        )
        MockTestQuestion.objects.create(mock_test=self.mock_test, question=self.q1, order=1)
        MockTestQuestion.objects.create(mock_test=self.mock_test, question=self.q2, order=2)

        # Paper & Video
        self.paper = PreviousPaper.objects.create(
            examination=self.exam,
            title_gu='ડેમો પેપર ૨૦૨૫',
            exam_year=2025,
            is_published=True,
        )
        self.video = VideoLecture.objects.create(
            title_gu='ગુજરાત GK લેકચર',
            youtube_url='https://www.youtube.com/',
            youtube_video_id='DEMO_TEST_01',
            channel_name='PARIKSHA PRO',
            subject=self.subject,
            is_published=True,
        )

    def test_public_pages_load(self):
        for url_name in ['home', 'exams:list', 'questions:bank', 'mocktests:list', 'resources:paper_list', 'resources:video_list', 'resources:material_list', 'engagement:leaderboard']:
            resp = self.client.get(reverse(url_name))
            self.assertEqual(resp.status_code, 200, f"Failed on {url_name}")

    def test_student_login_and_dashboard(self):
        self.client.login(username='student1', password='StrongPassword@123')
        resp = self.client.get(reverse('accounts:dashboard'))
        self.assertEqual(resp.status_code, 200)

    def test_mock_test_scoring_negative_marking_and_no_duplicate_submit(self):
        self.client.login(username='student1', password='StrongPassword@123')

        # 1. Start test
        start_resp = self.client.get(reverse('mocktests:start', args=[self.mock_test.slug]))
        self.assertEqual(start_resp.status_code, 302)
        attempt = TestAttempt.objects.get(student=self.student, mock_test=self.mock_test)

        # 2. Save 1 correct (Q1 -> A) and 1 wrong (Q2 -> A)
        save_url = reverse('mocktests:save_answer', args=[attempt.id])
        r1 = self.client.post(save_url, json.dumps({'question_id': self.q1.id, 'option_id': self.q1_a.id}), content_type='application/json')
        r2 = self.client.post(save_url, json.dumps({'question_id': self.q2.id, 'option_id': self.q2_a.id}), content_type='application/json')
        self.assertEqual(r1.status_code, 200)
        self.assertEqual(r2.status_code, 200)

        # 3. Submit test
        submit_url = reverse('mocktests:submit', args=[attempt.id])
        sub_resp = self.client.post(submit_url)
        self.assertEqual(sub_resp.status_code, 302)

        attempt.refresh_from_db()
        self.assertEqual(attempt.status, TestAttempt.Status.SUBMITTED)
        self.assertEqual(attempt.correct_count, 1)
        self.assertEqual(attempt.wrong_count, 1)
        self.assertEqual(attempt.negative_marks_deducted, Decimal('0.250'))
        self.assertEqual(attempt.obtained_marks, Decimal('0.750'))

        # 4. Duplicate submission protection: saving after submit must fail
        r_after = self.client.post(save_url, json.dumps({'question_id': self.q2.id, 'option_id': self.q2_b.id}), content_type='application/json')
        self.assertEqual(r_after.status_code, 400)

        # 5. Result page accessible
        res_resp = self.client.get(reverse('mocktests:result', args=[attempt.id]))
        self.assertEqual(res_resp.status_code, 200)

    def test_paper_and_video_detail_pages(self):
        self.assertEqual(self.client.get(reverse('resources:paper_detail', args=[self.paper.pk])).status_code, 200)
        self.assertEqual(self.client.get(reverse('resources:video_detail', args=[self.video.pk])).status_code, 200)
