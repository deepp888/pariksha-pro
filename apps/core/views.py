from django.http import HttpResponse, JsonResponse
from django.shortcuts import render
from apps.exams.models import Examination, Notification


def home(request):
    popular_exams = Examination.objects.filter(is_active=True, is_popular=True)[:6]
    latest_notifications = Notification.objects.filter(is_verified=True, is_published=True)[:5]
    return render(request, 'core/home.html', {
        'popular_exams': popular_exams,
        'latest_notifications': latest_notifications,
    })


def lrd_guide(request):
    return render(request, 'core/lrd_guide.html')


def pwa_manifest(request):
    data = {
        "name": "PARIKSHA PRO — LRD Gujarat Police Prep",
        "short_name": "PARIKSHA PRO",
        "description": "ગુજરાત પોલીસ કોન્સ્ટેબલ (LRD) મોક ટેસ્ટ, જૂના પ્રશ્નપત્રો અને ગુજરાતી પ્રશ્નબેંક.",
        "start_url": "/",
        "display": "standalone",
        "background_color": "#FFFFFF",
        "theme_color": "#061E47",
        "orientation": "portrait",
        "icons": [
            {"src": "/static/images/icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any maskable"},
            {"src": "/static/images/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any maskable"},
        ],
    }
    return JsonResponse(data)


def pwa_service_worker(request):
    sw_js = """
const CACHE_NAME = 'pariksha-pro-v1';
const URLS_TO_CACHE = ['/', '/static/css/pariksha_pro.css', '/static/js/lang.js', '/static/images/logo.png'];

self.addEventListener('install', event => {
    event.waitUntil(caches.open(CACHE_NAME).then(cache => cache.addAll(URLS_TO_CACHE)));
    self.skipWaiting();
});

self.addEventListener('activate', event => {
    event.waitUntil(
        caches.keys().then(keys => Promise.all(keys.filter(k => k !== CACHE_NAME).map(k => caches.delete(k))))
    );
    self.clients.claim();
});

self.addEventListener('fetch', event => {
    if (event.request.method !== 'GET') return;
    event.respondWith(
        fetch(event.request).catch(() => caches.match(event.request))
    );
});
"""
    return HttpResponse(sw_js.strip(), content_type='application/javascript')


def about(request):
    return render(request, 'core/static_page.html', {
        'page_title': 'અમારા વિશે (About PARIKSHA PRO)',
        'page_body': 'PARIKSHA PRO એ ગુજરાત પોલીસ કોન્સ્ટેબલ (લોકરક્ષક - LRD) ની તૈયારી કરતા વિદ્યાર્થીઓ માટેનું સમર્પિત ગુજરાતી ડિજિટલ પ્લેટફોર્મ છે.',
    })


def contact(request):
    return render(request, 'core/static_page.html', {
        'page_title': 'સંપર્ક કરો (Contact Us)',
        'page_body': 'કોઈપણ સૂચન, પ્રશ્ન સુધારણા અથવા ટેકનિકલ સહાય માટે અમારો સંપર્ક કરો:\n\nઈમેલ: support@parikshapro.in\nસમય: સોમવાર થી શનિવાર, સવારે ૧૦:૦૦ થી સાંજે ૬:૦૦.',
    })


def privacy(request):
    return render(request, 'core/static_page.html', {
        'page_title': 'પ્રાઇવસી પોલિસી (Privacy Policy)',
        'page_body': 'અમે વિદ્યાર્થીઓની વ્યક્તિગત માહિતીની ગોપનીયતાનું સંપૂર્ણ સન્માન કરીએ છીએ. તમારો ઈમેલ કે વ્યક્તિગત વિગતો ક્યારેય જાહેર લીડરબોર્ડ પર દર્શાવવામાં આવતી નથી.',
    })


def terms(request):
    return render(request, 'core/static_page.html', {
        'page_title': 'શરતો અને નિયમો (Terms & Conditions)',
        'page_body': 'PARIKSHA PRO પર ઉપલબ્ધ મોક ટેસ્ટ અને અભ્યાસ સામગ્રી ફક્ત શૈક્ષણિક હેતુ માટે છે. પ્લેટફોર્મનો દુરુપયોગ અથવા સામગ્રીની અનધિકૃત નકલ પ્રતિબંધિત છે.',
    })


def disclaimer(request):
    return render(request, 'core/static_page.html', {
        'page_title': 'ડિસ્ક્લેમર (Disclaimer)',
        'page_body': 'PARIKSHA PRO કોઈ સરકારી સંસ્થા નથી. અહીં દર્શાવેલ પરીક્ષા પરિણામો અને લીડરબોર્ડ ફક્ત પ્રેક્ટિસ માટે છે, તેને અધિકૃત સરકારી મેરિટ લિસ્ટ ગણવું નહીં.',
    })


def live_leaderboard(request):
    from django.db.models import Max
    from apps.core.models import LeaderboardEntry
    from apps.mocktests.models import TestAttempt

    # Auto-seed 10 competitive toppers if Render/Live DB has fewer than 10 active entries
    if LeaderboardEntry.objects.filter(is_active=True).count() < 10:
        seed_toppers = [
            ("જયદીપસિંહ જાડેજા", "રાજકોટ", 186.50, 200),
            ("પ્રિયંકા પટેલ", "અમદાવાદ", 182.25, 200),
            ("હાર્દિક ચૌધરી", "મહેસાણા", 178.75, 200),
            ("કિશન આહીર", "જામનગર", 174.50, 200),
            ("નિધિ પરમાર", "સુરત", 171.00, 200),
            ("રાહુલ ઠાકોર", "બનાસકાંઠા", 167.25, 200),
            ("મેહુલ સોલંકી", "ભાવનગર", 163.50, 200),
            ("દિવ્યા રબારી", "ગાંધીનગર", 159.75, 200),
            ("વિશાલ બારૈયા", "જૂનાગઢ", 156.00, 200),
            ("સંજય વસાવા", "વડોદરા", 152.25, 200),
        ]
        for name, city, score, total in seed_toppers:
            LeaderboardEntry.objects.update_or_create(
                name=name,
                defaults={"city": city, "score": score, "total_marks": total, "is_active": True},
            )

    rows = []
    for entry in LeaderboardEntry.objects.filter(is_active=True).order_by('-score', 'name')[:10]:
        rows.append({
            'student_id': None,
            'name': entry.name,
            'city': entry.city or 'ગુજરાત',
            'score': round(float(entry.score), 2),
            'total': entry.total_marks or 200,
            'is_real_user': False,
        })

    # Merge real students' best submitted scores (excluding admin/staff)
    completed = [TestAttempt.Status.SUBMITTED, TestAttempt.Status.AUTO_SUBMITTED]
    real_scores = (
        TestAttempt.objects.filter(
            student__isnull=False,
            student__is_staff=False,
            student__is_superuser=False,
            status__in=completed,
        )
        .values('student_id', 'student__username', 'student__first_name', 'student__profile__display_name', 'student__profile__district')
        .annotate(best_score=Max('obtained_marks'), max_total=Max('total_marks'))
    )
    for r in real_scores:
        if r['best_score'] is None:
            continue
        display = r['student__profile__display_name'] or r['student__first_name'] or r['student__username']
        rows.append({
            'student_id': r['student_id'],
            'name': display,
            'city': r['student__profile__district'] or 'ગુજરાત',
            'score': round(float(r['best_score']), 2),
            'total': int(r['max_total'] or 200),
            'is_real_user': True,
        })

    # Sort highest score first; on exact tie, seeded topper stays ahead so real student must beat the score
    rows.sort(key=lambda x: (-x['score'], x['is_real_user'], x['name']))
    current_uid = request.user.id if request.user.is_authenticated else None
    for idx, row in enumerate(rows, start=1):
        row['rank'] = idx
        row['wins_tshirt'] = idx <= 10
        row['is_me'] = (current_uid is not None and row['student_id'] == current_uid)

    tenth_score = rows[9]['score'] if len(rows) >= 10 else (rows[-1]['score'] if rows else 0.0)
    my_status = None
    if request.user.is_authenticated:
        me = next((r for r in rows if r['is_me']), None)
        if me:
            in_top_10 = me['rank'] <= 10
            marks_needed = 0.0 if in_top_10 else round(max(0.25, tenth_score - me['score'] + 0.25), 2)
            my_status = {
                'has_attempt': True,
                'rank': me['rank'],
                'score': me['score'],
                'total': me['total'],
                'in_top_10': in_top_10,
                'marks_needed': marks_needed,
                'tenth_score': tenth_score,
                'is_admin': False,
            }
        else:
            my_status = {
                'has_attempt': False,
                'rank': None,
                'score': 0.0,
                'total': 200,
                'in_top_10': False,
                'marks_needed': round(tenth_score + 0.25, 2) if tenth_score else 0.0,
                'tenth_score': tenth_score,
                'is_admin': bool(request.user.is_staff or request.user.is_superuser),
            }

    return render(request, 'core/leaderboard.html', {
        'leaders': rows[:10],
        'top_ten_count': min(10, len(rows)),
        'tenth_score': tenth_score,
        'my_status': my_status,
    })

def pro_upgrade(request):
    from urllib.parse import quote
    from django.contrib import messages
    from django.shortcuts import redirect
    from apps.accounts.models import StudentProfile, SubscriptionPayment

    upi_id = "8849968657@ibl"
    payee_name = "PARIKSHA PRO(DEEP PATEL)"
    amount = 88
    upi_uri = f"upi://pay?pa={upi_id}&pn={quote(payee_name)}&am={amount}&cu=INR&tn={quote('PARIKSHA PRO Lifetime Access')}"
    qr_url = f"https://api.qrserver.com/v1/create-qr-code/?size=240x240&margin=10&data={quote(upi_uri, safe='')}"

    is_pro = False
    latest_payment = None

    if request.user.is_authenticated:
        profile, _ = StudentProfile.objects.get_or_create(user=request.user)
        is_pro = request.user.is_superuser or request.user.is_staff or profile.is_lifetime_pro or SubscriptionPayment.objects.filter(user=request.user, status=SubscriptionPayment.Status.APPROVED).exists()
        latest_payment = SubscriptionPayment.objects.filter(user=request.user).first()

        if request.method == 'POST' and not is_pro:
            utr = (request.POST.get('utr_number') or '').strip().upper()
            sender = (request.POST.get('upi_sender_name') or '').strip()
            if len(utr) < 8:
                messages.error(request, "કૃપા કરીને માન્ય 12-અંકનો UTR / Reference નંબર દાખલ કરો.")
            elif SubscriptionPayment.objects.filter(utr_number=utr).exists():
                messages.warning(request, "આ UTR નંબર પહેલેથી જ સબમિટ થયેલ છે.")
            else:
                SubscriptionPayment.objects.create(
                    user=request.user,
                    amount=amount,
                    utr_number=utr,
                    upi_sender_name=sender,
                )
                messages.success(request, "તમારો UTR સફળતાપૂર્વક સબમિટ થઈ ગયો છે! 10-15 મિનિટમાં તમારું Lifetime PRO એક્ટિવેટ થઈ જશે.")
                return redirect('pro_upgrade')

    return render(request, 'core/pro_upgrade.html', {
        'upi_id': upi_id,
        'payee_name': payee_name,
        'amount': amount,
        'upi_uri': upi_uri,
        'qr_url': qr_url,
        'is_pro': is_pro,
        'latest_payment': latest_payment,
    })


def daily_quiz(request):
    import json
    import random
    from django.utils import timezone
    from apps.questions.models import Question

    field_names = {f.name for f in Question._meta.fields}
    qs = Question.objects.prefetch_related('options')
    if 'is_active' in field_names:
        qs = qs.filter(is_active=True)

    all_ids = list(qs.values_list('id', flat=True))
    today = timezone.localdate()
    rng = random.Random(today.toordinal())

    picked_ids = rng.sample(all_ids, min(10, len(all_ids))) if all_ids else []
    q_map = {q.id: q for q in qs.filter(id__in=picked_ids)}

    quiz_data = []
    for qid in picked_ids:
        q = q_map.get(qid)
        if not q:
            continue
        q_text = (
            getattr(q, 'question_text_gu', None)
            or getattr(q, 'text_gu', None)
            or getattr(q, 'question_text', None)
            or getattr(q, 'text', None)
            or str(q)
        )
        explanation = (
            getattr(q, 'explanation_gu', None)
            or getattr(q, 'explanation', None)
            or ''
        )
        opts = []
        for opt in q.options.all():
            o_text = (
                getattr(opt, 'option_text_gu', None)
                or getattr(opt, 'text_gu', None)
                or getattr(opt, 'option_text', None)
                or getattr(opt, 'text', None)
                or str(opt)
            )
            opts.append({
                'id': opt.id,
                'text': o_text,
                'is_correct': bool(getattr(opt, 'is_correct', False)),
            })
        if opts:
            quiz_data.append({
                'id': q.id,
                'text': q_text,
                'explanation': explanation,
                'options': opts,
            })

    return render(request, 'core/daily_quiz.html', {
        'today_date': today,
        'quiz_count': len(quiz_data),
        'quiz_json': json.dumps(quiz_data, ensure_ascii=False),
    })
