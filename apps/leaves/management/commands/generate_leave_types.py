from django.core.management.base import BaseCommand
from apps.leaves.models import LeaveType

class Command(BaseCommand):
    help = 'Generates default leave types for the system'

    def handle(self, *args, **options):
        leave_types = [
            {
                'name': 'Annual Leave',
                'requires_approval': True
            },
            {
                'name': 'Sick Leave',
                'requires_approval': True
            },
            {
                'name': 'Unpaid Leave',
                'requires_approval': True
            },
            {
                'name': 'Maternity Leave',
                'requires_approval': True
            },
            {
                'name': 'Paternity Leave',
                'requires_approval': True
            },
            {
                'name': 'Casual Leave',
                'requires_approval': True
            },
        ]

        for lt_data in leave_types:
            lt, created = LeaveType.objects.get_or_create(
                name=lt_data['name'],
                defaults={
                    'requires_approval': lt_data['requires_approval']
                }
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f"Created leave type: {lt.name}"))
            else:
                self.stdout.write(f"Leave type already exists: {lt.name}")
