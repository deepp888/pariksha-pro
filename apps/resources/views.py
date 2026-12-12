from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from apps.engagement.models import Bookmark
from apps.exams.models import Examination, Subject
from apps.resources.models import PreviousPaper, StudyMaterial, VideoLecture


def paper_list(request):
    papers = PreviousPaper.objects.filter(is_published=True).select_related('examination', 'subject').prefetch_related('answer_keys')

    q = request.GET.get('q', '').strip()
    exam_slug = request.GET.get('exam', '').strip()
    year = request.GET.get('year', '').strip()
    subject_slug = request.GET.get('subject', '').strip()
    paper_type = request.GET.get('type', '').strip()

    if q:
        papers = papers.filter(Q(title_gu__icontains=q) | Q(examination__name_gu__icontains=q))
    if exam_slug:
        papers = papers.filter(examination__slug=exam_slug)
    if year.isdigit():
        papers = papers.filter(exam_year=int(year))
    if subject_slug:
        papers = papers.filter(subject__slug=subject_slug)
    if paper_type:
        papers = papers.filter(paper_type=paper_type)

    paginator = Paginator(papers, 12)
    page_obj = paginator.get_page(request.GET.get('page'))
    years = PreviousPaper.objects.filter(is_published=True).values_list('exam_year', flat=True).distinct().order_by('-exam_year')

    return render(request, 'resources/paper_list.html', {
        'page_obj': page_obj,
        'exams': Examination.objects.filter(is_active=True),
        'subjects': Subject.objects.filter(is_active=True),
        'years': years,
        'paper_types': PreviousPaper.PaperType.choices,
        'filters': {'q': q, 'exam': exam_slug, 'year': year, 'subject': subject_slug, 'type': paper_type},
    })


def paper_detail(request, pk):
    paper = get_object_or_404(
        PreviousPaper.objects.select_related('examination', 'subject').prefetch_related('answer_keys'),
        pk=pk,
        is_published=True,
    )
    pdf_url = paper.pdf_file.url if paper.pdf_file else paper.external_pdf_url
    return render(request, 'resources/paper_detail.html', {
        'paper': paper,
        'pdf_url': pdf_url,
    })


def video_list(request):
    videos = (
        VideoLecture.objects.filter(is_published=True)
        .select_related('subject', 'topic')
        .prefetch_related('examinations')
    )

    q = request.GET.get('q', '').strip()
    exam_slug = request.GET.get('exam', '').strip()
    subject_slug = request.GET.get('subject', '').strip()

    if q:
        videos = videos.filter(
            Q(title_gu__icontains=q) | Q(channel_name__icontains=q) | Q(description_gu__icontains=q)
        )
    if exam_slug:
        videos = videos.filter(examinations__slug=exam_slug)
    if subject_slug:
        videos = videos.filter(subject__slug=subject_slug)

    videos = videos.distinct()
    paginator = Paginator(videos, 12)
    page_obj = paginator.get_page(request.GET.get('page'))

    saved_ids = set()
    completed_ids = set()
    if request.user.is_authenticated:
        bms = Bookmark.objects.filter(student=request.user, video__isnull=False)
        saved_ids = set(bms.values_list('video_id', flat=True))
        completed_ids = set(bms.filter(video_completed=True).values_list('video_id', flat=True))

    return render(request, 'resources/video_list.html', {
        'page_obj': page_obj,
        'exams': Examination.objects.filter(is_active=True),
        'subjects': Subject.objects.filter(is_active=True),
        'saved_ids': saved_ids,
        'completed_ids': completed_ids,
        'filters': {'q': q, 'exam': exam_slug, 'subject': subject_slug},
    })


def video_detail(request, pk):
    video = get_object_or_404(
        VideoLecture.objects.select_related('subject', 'topic').prefetch_related('examinations'),
        pk=pk,
        is_published=True,
    )
    bookmark = None
    if request.user.is_authenticated:
        bookmark = Bookmark.objects.filter(student=request.user, video=video).first()

    related_videos = (
        VideoLecture.objects.filter(is_published=True, subject=video.subject)
        .exclude(pk=video.pk)[:4]
    )

    return render(request, 'resources/video_detail.html', {
        'video': video,
        'bookmark': bookmark,
        'related_videos': related_videos,
    })


@login_required
@require_POST
def toggle_video_bookmark(request, pk):
    video = get_object_or_404(VideoLecture, pk=pk, is_published=True)
    bm = Bookmark.objects.filter(student=request.user, video=video).first()
    if bm:
        bm.delete()
    else:
        Bookmark.objects.create(student=request.user, video=video, list_name_gu='મારા પસંદગીના વિડિયો')
    return redirect('resources:video_detail', pk=video.pk)


@login_required
@require_POST
def toggle_video_completed(request, pk):
    video = get_object_or_404(VideoLecture, pk=pk, is_published=True)
    bm, _ = Bookmark.objects.get_or_create(
        student=request.user,
        video=video,
        defaults={'list_name_gu': 'મારા પસંદગીના વિડિયો'},
    )
    bm.video_completed = not bm.video_completed
    bm.save(update_fields=['video_completed'])
    return redirect('resources:video_detail', pk=video.pk)


def material_list(request):
    materials = (
        StudyMaterial.objects.filter(is_published=True)
        .select_related('subject')
        .prefetch_related('examinations')
    )

    q = request.GET.get('q', '').strip()
    category = request.GET.get('category', '').strip()
    exam_slug = request.GET.get('exam', '').strip()
    subject_slug = request.GET.get('subject', '').strip()

    if q:
        materials = materials.filter(
            Q(title_gu__icontains=q) | Q(description_gu__icontains=q) | Q(source_name__icontains=q)
        )
    if category:
        materials = materials.filter(category=category)
    if exam_slug:
        materials = materials.filter(examinations__slug=exam_slug)
    if subject_slug:
        materials = materials.filter(subject__slug=subject_slug)

    materials = materials.distinct()
    paginator = Paginator(materials, 12)
    page_obj = paginator.get_page(request.GET.get('page'))

    return render(request, 'resources/material_list.html', {
        'page_obj': page_obj,
        'categories': StudyMaterial.Category.choices,
        'exams': Examination.objects.filter(is_active=True),
        'subjects': Subject.objects.filter(is_active=True),
        'filters': {'q': q, 'category': category, 'exam': exam_slug, 'subject': subject_slug},
    })


def material_detail(request, pk):
    material = get_object_or_404(
        StudyMaterial.objects.select_related('subject').prefetch_related('examinations'),
        pk=pk,
        is_published=True,
    )
    pdf_url = material.pdf_file.url if material.pdf_file else material.external_url
    related_materials = (
        StudyMaterial.objects.filter(is_published=True, category=material.category)
        .exclude(pk=material.pk)[:4]
    )
    return render(request, 'resources/material_detail.html', {
        'material': material,
        'pdf_url': pdf_url,
        'related_materials': related_materials,
    })


from apps.resources.models import CurrentAffairsNote


def current_affairs_view(request):
    qs = CurrentAffairsNote.objects.filter(is_published=True).order_by('-event_date', '-id')
    cat = request.GET.get('cat', '').strip()
    if cat:
        qs = qs.filter(category=cat)

    return render(request, 'resources/current_affairs.html', {
        'notes': qs[:30],
        'categories': CurrentAffairsNote.Category.choices,
        'selected_cat': cat,
    })
