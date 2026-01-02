from django.core.management.base import BaseCommand
from apps.help_articles.models import HelpCategory

class Command(BaseCommand):
    help = 'Populates the HelpCategory model with default categories'

    def handle(self, *args, **kwargs):
        categories = [
            'General',
            'HR Policy',
            'IT Support',
            'Benefits',
            'Training',
            'Onboarding'
        ]

        for name in categories:
            category, created = HelpCategory.objects.get_or_create(name=name)
            if created:
                self.stdout.write(self.style.SUCCESS(f'Created category: {name}'))
            else:
                self.stdout.write(self.style.WARNING(f'Category already exists: {name}'))
        
        self.stdout.write(self.style.SUCCESS('Successfully populated help categories'))
