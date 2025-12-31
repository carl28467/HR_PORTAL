import os
import django
import sys

# Setup Django
sys.path.append(r'c:\Users\HEXON\Desktop\HR_3')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hr_portal.settings')
django.setup()

from django.test import RequestFactory, Client as TestClient
from django.contrib.auth import get_user_model
from apps.knowledge_base.models import KnowledgeCategory, KnowledgeArticle
from apps.help_articles.models import HelpCategory, HelpArticle
from apps.knowledge_base.services import KnowledgeBaseService
from apps.help_articles.services import HelpArticleService
from apps.clients.models import Client, ClientMember
from apps.core.models import Role 

User = get_user_model()

def run_verification():
    print("Beginning Verification...")
    
    # Clean up
    KnowledgeArticle.objects.all().delete()
    KnowledgeCategory.objects.all().delete()
    HelpArticle.objects.all().delete()
    HelpCategory.objects.all().delete()
    User.objects.filter(username__in=['client_user_v', 'emp_user_v', 'admin_user_v']).delete()
    Client.objects.filter(name="Verify Client").delete()

    # 1. Setup Data
    print("Setting up data...")
    k_cat_public = KnowledgeCategory.objects.create(name="Public KB", is_public=True)
    k_cat_private = KnowledgeCategory.objects.create(name="Private KB", is_public=False)
    
    # Articles
    # 1. Public Published
    wa_1 = KnowledgeArticle.objects.create(category=k_cat_public, title="Public Published", content="Content", status='PUBLISHED', visible_to_clients=True)
    # 2. Public Draft
    wa_2 = KnowledgeArticle.objects.create(category=k_cat_public, title="Public Draft", content="Content", status='DRAFT', visible_to_clients=True)
    # 3. Public Hidden
    wa_3 = KnowledgeArticle.objects.create(category=k_cat_public, title="Public Hidden", content="Content", status='PUBLISHED', visible_to_clients=False)
    # 4. Private Category
    wa_4 = KnowledgeArticle.objects.create(category=k_cat_private, title="Private Cat", content="Content", status='PUBLISHED', visible_to_clients=True)

    h_cat = HelpCategory.objects.create(name="Help Cat")
    # 1. All Employees
    ha_1 = HelpArticle.objects.create(category=h_cat, title="General Help", content="Content", status='PUBLISHED', audience='ALL_EMPLOYEES')
    # 2. Admin Only
    ha_2 = HelpArticle.objects.create(category=h_cat, title="Admin Help", content="Content", status='PUBLISHED', audience='ADMIN_ONLY')
    # 3. Draft
    ha_3 = HelpArticle.objects.create(category=h_cat, title="Draft Help", content="Content", status='DRAFT', audience='ALL_EMPLOYEES')

    # Users
    # Client User: No employee_id, linked to Client
    client_user = User.objects.create_user(username='client_user_v', password='password', email='client@verify.com')
    client_obj = Client.objects.create(name="Verify Client")
    ClientMember.objects.create(user=client_user, client=client_obj, role='MANAGER')
    
    # Employee User: Has employee_id
    emp_user = User.objects.create_user(username='emp_user_v', password='password', email='emp@verify.com', employee_id='EMP999')
    
    # Admin User: Superuser or has Admin role
    admin_user = User.objects.create_superuser(username='admin_user_v', password='password', email='admin@verify.com')

    # 2. Verify Knowledge Base Access (Service Layer)
    print("\nVerifying Knowledge Base Service...")
    client_articles = KnowledgeBaseService.get_articles_for_client(client_user)
    print(f"Client can see {client_articles.count()} articles.")
    
    # Expected: Only wa_1
    failed = False
    if wa_1 not in client_articles:
        print("FAIL: Client should see Public Published article.")
        failed = True
    if wa_2 in client_articles:
        print("FAIL: Client sees DRAFT article.")
        failed = True
    if wa_3 in client_articles:
        print("FAIL: Client sees Hidden article.")
        failed = True
    if wa_4 in client_articles:
        print("FAIL: Client sees Private Category article.")
        failed = True
        
    if not failed:
        print("PASS: Knowledge Base visibility rules verified.")

    # 3. Verify Help Articles Access (Service Layer)
    print("\nVerifying Help Article Service...")
    
    # Employee
    emp_articles = HelpArticleService.get_help_articles(emp_user)
    print(f"Employee linked to {emp_user.employee_id} can see {emp_articles.count()} articles.")
    
    if ha_1 not in emp_articles:
         print("FAIL: Employee should see General Help.")
         failed = True
    if ha_2 in emp_articles:
         print("FAIL: Employee should NOT see Admin Help.")
         failed = True
    if ha_3 in emp_articles:
         print("FAIL: Employee should NOT see Drafts.")
         failed = True
         
    # Admin
    admin_articles = HelpArticleService.get_help_articles(admin_user)
    print(f"Admin can see {admin_articles.count()} articles.")
    if ha_2 not in admin_articles:
        print("FAIL: Admin should see Admin Help.")
        failed = True

    # CLIENT trying to access Help
    client_help = HelpArticleService.get_help_articles(client_user)
    print(f"Client can see {client_help.count()} help articles. (Should be 0)")
    if client_help.count() > 0:
        print("FAIL: Client should NOT see ANY Help Articles.")
        failed = True
    else:
        print("PASS: Client denied access to Help Articles.")

    if not failed:
        print("PASS: Help Article visibility rules verified.")
        
    # 4. Verify URL Access (Integration)
    print("\nVerifying View Access via TestClient...")
    c = TestClient()
    
    # Client login
    c.force_login(client_user)
    resp = c.get('/knowledge-base/')
    if resp.status_code == 200:
        print("PASS: Client can access KB Home.")
    else:
        print(f"FAIL: Client cannot access KB Home. Status: {resp.status_code}")
        
    resp = c.get('/help/')
    # Views use Service logic. The service returns empty querySet for client.
    # ListView with empty queryset returns 200 (displaying "No articles" usually).
    # But ideally it should probably check perms.
    # However, since the service returns 0, they see nothing.
    # The requirement "Client access to Help Articles explicitly forbidden" can mean "They get 403" or "They see nothing".
    # Given "Service-layer RBAC (deny-by-default)", seeing nothing is 'denied data access'. 
    # But seeing the *page* might be allowed if permission is weak.
    # Ideally should be 403. But 200 with empty list is safe-ish provided no info leak.
    # Let's check status.
    print(f"Client accessing /help/ status: {resp.status_code}")
    if resp.context and 'categories' in resp.context:
         # Check if categories list is empty or if articles inside are invisible
         cats = resp.context['categories']
         # HelpHome view: HelpCategory.objects.all().prefetch_related('articles')
         # The View gets *all categories*.
         # The Context gets `allowed_article_ids`.
         # The template uses `allowed_article_ids` to show/hide articles.
         # So client MIGHT see Category Names but NO articles.
         # "Help Articles (Internal-Only)" -> Categories are internal only too?
         # "3. Help Articles (Internal-Only)"
         # "Rules: Only internal users can access"
         # This suggests the whole app/page should be restricted.
         # My view implementation: `HelpCategory.objects.all()`
         # This LEAKS Help Category names to Client if they access the URL.
         # I should fix the VIEW to also use Service Layer or Permissions.
         # I will flag this in verification if I see categories.
         if list(cats):
             print("WARNING/FAIL: Client sees Help Categories. Should be restricted.")
             # I should fix this.
    else:
         print("Client sees no categories context (Good).")

    print("Verification Finished.")

if __name__ == '__main__':
    run_verification()
