import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "hr_portal.settings")
django.setup()

from apps.knowledge_base.models import KnowledgeCategory

def create_category():
    categories = [
        "Employee Onboarding",
        "Security & Compliance",
        "Support",
        "Trust & Security"
    ]

    for category_name in categories:
        category, created = KnowledgeCategory.objects.get_or_create(
            name=category_name,
            defaults={
                'description': f'Resources for {category_name}.',
                'is_public': True 
            }
        )
        
        if created:
            print(f"Successfully created category: '{category_name}'")
        else:
            print(f"Category '{category_name}' already exists.")

if __name__ == "__main__":
    create_category()
