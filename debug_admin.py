import os
import django
import sys

sys.path.append(r'c:\Users\HEXON\Desktop\HR_3')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hr_portal.settings')
django.setup()

from django.contrib import admin
from django.urls import reverse
from apps.help_articles.models import HelpArticle
from apps.knowledge_base.models import KnowledgeArticle

print("Checking HelpArticle...")
is_registered = HelpArticle in admin.site._registry
print(f"HelpArticle Registered: {is_registered}")

if is_registered:
    try:
        url = reverse('admin:help_articles_helparticle_add')
        print(f"HelpArticle URL: {url}")
    except Exception as e:
        print(f"HelpArticle Reverse Error: {e}")

print("\nChecking KnowledgeArticle...")
is_k_registered = KnowledgeArticle in admin.site._registry
print(f"KnowledgeArticle Registered: {is_k_registered}")

if is_k_registered:
    try:
        url = reverse('admin:knowledge_base_knowledgearticle_add')
        print(f"KnowledgeArticle URL: {url}")
    except Exception as e:
        print(f"KnowledgeArticle Reverse Error: {e}")
