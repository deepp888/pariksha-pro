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
