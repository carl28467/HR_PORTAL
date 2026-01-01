from django.core.management.base import BaseCommand
from apps.core.models import Role

class Command(BaseCommand):
    help = 'Generates default roles for the system'

    def handle(self, *args, **options):
        roles = [
            {
                'name': 'Employee',
                'description': 'Standard employee role with access to personal dashboard and basic features.',
                'is_system_role': True
            },
            {
                'name': 'Project Manager',
                'description': 'Manages projects, tasks, and team assignments.',
                'is_system_role': False
            },
            {
                'name': 'Finance Manager',
                'description': 'Manages estimates, invoices, and payments.',
                'is_system_role': False
            },
        ]

        for role_data in roles:
            role, created = Role.objects.get_or_create(
                name=role_data['name'],
                defaults={
                    'description': role_data['description'],
                    'is_system_role': role_data['is_system_role']
                }
            )
            if created:
                self.stdout.write(self.style.SUCCESS(f"Created role: {role.name}"))
            else:
                self.stdout.write(f"Role already exists: {role.name}")
