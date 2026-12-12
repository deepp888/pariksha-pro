from datetime import date
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Avg, Count, Q, Sum
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from apps.accounts.models import StudentProfile, User
from apps.engagement.models import Bookmark
from apps.mocktests.models import DailyChallenge, MockTest, MockTestQuestion, TestAttempt
from apps.questions.models import Question
from apps.resources.models import PreviousPaper


@login_required
def bookmarks_view(request):
    question_bms = (
        Bookmark.objects.filter(student=request.user, question__isnull=False)
        .select_related('question', 'question__subject')
        .prefetch_related('question__options')
    )
    paper_bms = (
        Bookmark.objects.filter(student=request.user, paper__isnull=False)
        .select_related('paper', 'paper__examination')
    )
    video_bms = (
        Bookmark.objects.filter(student=request.user, video__isnull=False)
        .select_related('video', 'video__subject')
    )

    return render(request, 'engagement/bookmarks.html', {
        'question_bms': question_bms,
        'paper_bms': paper_bms,
        'video_bms': video_bms,
    })


@login_required
@require_POST
def toggle_question_bookmark(request, question_id):
    question = get_object_or_404(Question, id=question_id, is_published=True)
    bm = Bookmark.objects.filter(student=request.user, question=question).first()
    if bm:
        bm.delete()
        saved = False
    else:
        Bookmark.objects.create(student=request.user, question=question, list_name_gu='મારી રિવિઝન યાદી')
        saved = True

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({'ok': True, 'saved': saved})
    return redirect(request.META.get('HTTP_REFERER') or 'engagement:bookmarks')


@login_required
@require_POST
def toggle_paper_bookmark(request, paper_id):
    paper = get_object_or_404(PreviousPaper, id=paper_id, is_published=True)
    bm = Bookmark.objects.filter(student=request.user, paper=paper).first()
    if bm:
        bm.delete()
    else:
        Bookmark.objects.create(student=request.user, paper=paper, list_name_gu='મહત્વના પ્રશ્નપત્રો')
    return redirect(request.META.get('HTTP_REFERER') or 'engagement:bookmarks')


def leaderboard_view(request):
    completed_statuses = [TestAttempt.Status.SUBMITTED, TestAttempt.Status.AUTO_SUBMITTED]

    students = (
        User.objects.filter(profile__show_on_leaderboard=True)
        .select_related('profile')
        .annotate(
            tests_attempted=Count('test_attempts', filter=Q(test_attempts__status__in=completed_statuses)),
            total_score=Sum('test_attempts__obtained_marks', filter=Q(test_attempts__status__in=completed_statuses)),
            avg_percentage=Avg('test_attempts__percentage', filter=Q(test_attempts__status__in=completed_statuses)),
        )
        .filter(tests_attempted__gt=0)
        .order_by('-total_score', '-avg_percentage')[:50]
    )

    entries = []
    for rank, u in enumerate(students, start=1):
        entries.append({
            'rank': rank,
            'public_name': u.profile.get_public_name(),
            'district': u.profile.district or 'ગુજરાત',
            'tests_attempted': u.tests_attempted,
            'total_score': round(float(u.total_score or 0), 2),
            'avg_percentage': round(float(u.avg_percentage or 0), 1),
            'streak': u.profile.current_streak,
            'is_me': request.user.is_authenticated and u.id == request.user.id,
        })

    return render(request, 'engagement/leaderboard.html', {'entries': entries})


def daily_challenge_view(request):
    today = date.today()
    challenge = DailyChallenge.objects.select_related('mock_test').filter(challenge_date=today, is_active=True).first()

    # Auto-create today's 10-question mixed challenge if none scheduled yet
    if not challenge:
        qs = list(Question.objects.filter(is_published=True).order_by('?')[:10])
        if qs:
            mt, _ = MockTest.objects.get_or_create(
                slug=f"daily-challenge-{today.isoformat()}",
                defaults={
                    'title_gu': f"દૈનિક પ્રેક્ટિસ ચેલેન્જ ({today.strftime('%d-%m-%Y')})",
                    'test_type': MockTest.TestType.DAILY,
                    'duration_minutes': 10,
                    'marks_per_question': 1.00,
                    'negative_marking_enabled': True,
                    'negative_marks_per_wrong': 0.250,
                    'is_published': True,
                    'is_demo_content': True,
                },
            )
            if mt.test_questions.count() == 0:
                for idx, q in enumerate(qs, start=1):
                    MockTestQuestion.objects.get_or_create(mock_test=mt, question=q, defaults={'order': idx})

            challenge, _ = DailyChallenge.objects.get_or_create(
                challenge_date=today,
                defaults={
                    'title_gu': f"આજની દૈનિક ચેલેન્જ — {len(qs)} મિશ્ર પ્રશ્નો",
                    'mock_test': mt,
                    'question_count': 10,
                    'is_active': True,
                },
            )

    recent_challenges = DailyChallenge.objects.select_related('mock_test').filter(is_active=True).exclude(challenge_date=today)[:6]
    profile = None
    if request.user.is_authenticated:
        profile, _ = StudentProfile.objects.get_or_create(user=request.user)

    return render(request, 'engagement/daily_challenge.html', {
        'challenge': challenge,
        'recent_challenges': recent_challenges,
        'profile': profile,
    })
