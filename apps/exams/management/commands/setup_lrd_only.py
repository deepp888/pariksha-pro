from django.core.management.base import BaseCommand
from apps.exams.models import Examination
from apps.mocktests.models import MockTest
from apps.resources.models import PreviousPaper


class Command(BaseCommand):
    help = 'Configure PARIKSHA PRO exclusively for Gujarat Police Constable (LRD)'

    def handle(self, *args, **options):
        # 1. Deactivate all non-LRD exams
        Examination.objects.exclude(slug='gujarat-police-constable').update(is_active=False, is_popular=False)

        # 2. Ensure LRD exam is active and updated
        lrd = Examination.objects.filter(slug='gujarat-police-constable').first()
        if lrd:
            lrd.is_active = True
            lrd.is_popular = True
            lrd.save()

            # 3. Hide non-LRD papers & mock tests so only LRD shows up
            PreviousPaper.objects.exclude(examination=lrd).update(is_published=False)
            MockTest.objects.filter(examination__isnull=False).exclude(examination=lrd).update(is_published=False)

        self.stdout.write(self.style.SUCCESS('PARIKSHA PRO is now 100% dedicated to LRD (Gujarat Police Constable)!'))
