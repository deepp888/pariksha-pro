from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, render
from apps.exams.models import Examination


def exam_list(request):
    query = request.GET.get('q', '').strip()
    body = request.GET.get('body', '').strip()

    exams = Examination.objects.filter(is_active=True).annotate(
        subjects_count=Count('subjects', distinct=True),
        tests_count=Count('mock_tests', filter=Q(mock_tests__is_published=True), distinct=True),
        papers_count=Count('previous_papers', filter=Q(previous_papers__is_published=True), distinct=True),
    )

    if query:
        exams = exams.filter(
            Q(name_gu__icontains=query) |
            Q(name_en__icontains=query) |
            Q(description_gu__icontains=query)
        )

    if body:
        exams = exams.filter(conducting_body__iexact=body)

    bodies = (
        Examination.objects.filter(is_active=True)
        .exclude(conducting_body='')
        .values_list('conducting_body', flat=True)
        .distinct()
    )

    return render(request, 'exams/exam_list.html', {
        'exams': exams,
        'query': query,
        'selected_body': body,
        'bodies': bodies,
    })


def exam_detail(request, slug):
    exam = get_object_or_404(Examination, slug=slug, is_active=True)
    patterns = exam.patterns.filter(is_current=True)
    subjects = exam.subjects.filter(is_active=True).prefetch_related('topics')
    recent_papers = exam.previous_papers.filter(is_published=True)[:5]
    recent_tests = exam.mock_tests.filter(is_published=True)[:5]

    return render(request, 'exams/exam_detail.html', {
        'exam': exam,
        'patterns': patterns,
        'subjects': subjects,
        'recent_papers': recent_papers,
        'recent_tests': recent_tests,
    })
