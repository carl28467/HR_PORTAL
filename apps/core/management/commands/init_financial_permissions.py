from django.core.management.base import BaseCommand
from apps.core.models import Permission, Role

class Command(BaseCommand):
    help = 'Initialize financial permissions and roles'

    def handle(self, *args, **options):
        permissions = [
            # Estimates
            {'codename': 'estimate.create', 'description': 'Can create estimates', 'module': 'Estimates'},
            {'codename': 'estimate.view', 'description': 'Can view estimates', 'module': 'Estimates'},
            {'codename': 'estimate.update', 'description': 'Can update estimates', 'module': 'Estimates'},
            {'codename': 'estimate.approve', 'description': 'Can approve estimates', 'module': 'Estimates'},
            {'codename': 'estimate.convert_to_invoice', 'description': 'Can convert estimates to invoices', 'module': 'Estimates'},
            
            # Invoices
            {'codename': 'invoice.create', 'description': 'Can create invoices', 'module': 'Invoices'},
            {'codename': 'invoice.issue', 'description': 'Can issue invoices', 'module': 'Invoices'},
            {'codename': 'invoice.view', 'description': 'Can view invoices', 'module': 'Invoices'},
            {'codename': 'invoice.void', 'description': 'Can void invoices', 'module': 'Invoices'},
            
            # Payments
            {'codename': 'payment.record', 'description': 'Can record payments', 'module': 'Payments'},
            {'codename': 'payment.view', 'description': 'Can view payments', 'module': 'Payments'},
        ]

        created_count = 0
        for perm_data in permissions:
            perm, created = Permission.objects.get_or_create(
                codename=perm_data['codename'],
                defaults={
                    'description': perm_data['description'],
                    'module': perm_data['module']
                }
            )
            if created:
                created_count += 1
                self.stdout.write(self.style.SUCCESS(f"Created permission: {perm.codename}"))
            else:
                 self.stdout.write(f"Permission already exists: {perm.codename}")

        self.stdout.write(self.style.SUCCESS(f"Initialized {created_count} new permissions."))
