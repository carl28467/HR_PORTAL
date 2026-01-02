from django.core.management.base import BaseCommand
from apps.core.models import Role

class Command(BaseCommand):
    help = 'Creates default non-HR roles if they do not exist'

    def handle(self, *args, **options):
        roles_to_create = [
            'Senior Developer',
            'Junior Developer',
            'Intern',
            'UI/UX Designer',
            'Tester',
            'DevOps Engineer'
        ]

        self.stdout.write('Creating roles...')

        for role_name in roles_to_create:
            role, created = Role.objects.get_or_create(name=role_name)
            if created:
                self.stdout.write(self.style.SUCCESS(f'Created role: {role_name}'))
            else:
                self.stdout.write(f'Role already exists: {role_name}')

        self.stdout.write(self.style.SUCCESS('Role creation process completed.'))
