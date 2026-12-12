from datetime import date, timedelta
from django.core.management.base import BaseCommand
from apps.resources.models import CurrentAffairsNote


class Command(BaseCommand):
    help = 'Seed daily 5-minute Gujarati Current Affairs points for LRD aspirants'

    def handle(self, *args, **options):
        today = date.today()
        yday = today - timedelta(days=1)

        notes = [
            ('ગુજરાત પોલીસ અને સ્માર્ટ સર્વેલન્સ પહેલ', 'રાજ્યના મુખ્ય શહેરો અને હાઈવે પર ટ્રાફિક નિયમન તથા સુરક્ષા વ્યવસ્થાને વધુ મજબૂત બનાવવા AI-આધારિત કેમેરા અને કમાન્ડ સેન્ટર નેટવર્ક વિસ્તારવામાં આવ્યું છે.', 'gujarat', today),
            ('ગુજરાત દરિયાઈ સુરક્ષા અને કોસ્ટલ પેટ્રોલિંગ', '૧૬૦૦ કિ.મી. લાંબા ગુજરાતના દરિયાકિનારાની સુરક્ષા અને દાણચોરી અટકાવવા આધુનિક પેટ્રોલિંગ વ્યવસ્થા પર ખાસ ભાર મૂકવામાં આવ્યો છે.', 'gujarat', today),
            ('ડિજિટલ નાગરિક સેવા અને ઈ-ગવર્નન્સ', 'સરકારી કચેરીઓમાં ઓનલાઈન પ્રમાણપત્રો અને પારદર્શી સેવાઓ માટે ડિજિટલ પ્લેટફોર્મનો વ્યાપ વધારવામાં આવ્યો છે.', 'national', today),
            ('ભારતીય ન્યાય અને ફોજદારી કાયદા સુધારા', 'નવા ફોજદારી કાયદાઓ (BNS, BNSS, BSA) માં ડિજિટલ પુરાવા અને ઝડપી તપાસ પ્રક્રિયા અંગે પોલીસ કર્મચારીઓ માટે વિશેષ તાલીમ યોજાય છે.', 'polity_law', today),
            ('અવકાશ અને સ્વદેશી ટેકનોલોજી મિશન', 'ISRO દ્વારા સ્વદેશી ઉપગ્રહ પ્રક્ષેપણ અને હવામાન-સંચાર ક્ષેત્રે નવી ટેકનોલોજી વિકસાવવામાં આવી રહી છે.', 'science_tech', today),
            ('રાષ્ટ્રીય રમતગમત અને ફિટનેસ અભિયાન', 'યુવાનોમાં શારીરિક તંદુરસ્તી અને દોડ-રમતગમતને પ્રોત્સાહન આપવા વિવિધ સ્તરે ફિટનેસ સ્પર્ધાઓ યોજાઈ રહી છે.', 'national', yday),
            ('ગુજરાત સાંસ્કૃતિક વારસો અને પર્યટન', 'ગુજરાતના ઐતિહાસિક સ્થળો, વાવ અને અભયારણ્યોના સંરક્ષણ તથા પ્રવાસન વિકાસ માટે વિશેષ યોજનાઓ અમલમાં છે.', 'gujarat', yday),
        ]

        added = 0
        for title, summary, cat, dt in notes:
            _, created = CurrentAffairsNote.objects.get_or_create(
                title_gu=title,
                event_date=dt,
                defaults={'summary_gu': summary, 'category': cat, 'is_published': True},
            )
            if created:
                added += 1

        self.stdout.write(self.style.SUCCESS(f"Daily Current Affairs seeded: {added} new points added!"))
