from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.shortcuts import render
from apps.engagement.models import Bookmark
from apps.exams.models import Subject
from apps.questions.models import Question


@login_required
def question_bank(request):
    base_qs = (
        Question.objects.filter(is_published=True)
        .select_related('subject', 'topic')
        .prefetch_related('options')
        .order_by('-id')
    )

    q = request.GET.get('q', '').strip()
    subject_slug = request.GET.get('subject', '').strip()
    difficulty = request.GET.get('difficulty', '').strip().lower()

    if difficulty not in ('easy', 'medium', 'hard'):
        difficulty = ''

    if q:
        base_qs = base_qs.filter(Q(question_text_gu__icontains=q) | Q(explanation_gu__icontains=q))
    if subject_slug:
        base_qs = base_qs.filter(subject__slug=subject_slug)

    # Calculate live counts for All / Easy / Medium / Hard before applying difficulty filter
    diff_rows = base_qs.values('difficulty').annotate(c=Count('id'))
    diff_counts = {'easy': 0, 'medium': 0, 'hard': 0}
    for row in diff_rows:
        if row['difficulty'] in diff_counts:
            diff_counts[row['difficulty']] = row['c']
    diff_counts['all'] = sum(diff_counts.values())

    questions = base_qs.filter(difficulty=difficulty) if difficulty else base_qs

    paginator = Paginator(questions, 15)
    page_obj = paginator.get_page(request.GET.get('page'))

    bookmarked_ids = set()
    if request.user.is_authenticated:
        page_q_ids = [item.id for item in page_obj]
        bookmarked_ids = set(
            Bookmark.objects.filter(student=request.user, question_id__in=page_q_ids)
            .values_list('question_id', flat=True)
        )

    subjects = (
        Subject.objects.filter(is_active=True, questions__is_published=True)
        .distinct()
        .order_by('name_gu')
    )

    return render(request, 'questions/question_bank.html', {
        'page_obj': page_obj,
        'total_count': paginator.count,
        'subjects': subjects,
        'diff_counts': diff_counts,
        'bookmarked_ids': bookmarked_ids,
        'filters': {
            'q': q,
            'subject': subject_slug,
            'difficulty': difficulty,
        },
    })
