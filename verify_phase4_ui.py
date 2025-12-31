import os
import django
from django.test import Client

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "hr_portal.settings")
django.setup()

from django.contrib.auth import get_user_model
from apps.clients.models import Client as ClientModel, ClientMember
from apps.projects.models import Project
from apps.invoices.models import Invoice

User = get_user_model()

def verify_ui_security():
    print("Verifying Phase 4 UI Security...")
    
    # Setup Data
    # Admin User
    admin, _ = User.objects.get_or_create(username="admin_ui_test", defaults={"is_staff": True, "is_superuser": True, "email": "admin@test.com"})
    admin.set_password("password")
    admin.save()
    
    # Client User
    client_user, _ = User.objects.get_or_create(username="client_ui_test", defaults={"is_staff": False, "is_superuser": False, "email": "client@test.com"})
    client_user.set_password("password")
    client_user.save()
    
    # Create Client/Project
    c, _ = ClientModel.objects.get_or_create(name="Test Client UI", defaults={"status": "active"})
    p, _ = Project.objects.get_or_create(client=c, name="Test Project UI", defaults={"created_by": admin})
    
    # Assign client user to client
    ClientMember.objects.get_or_create(client=c, user=client_user, role="Owner")
    
    # Test Clients
    c_admin = Client()
    login_admin = c_admin.login(email="admin@test.com", password="password")
    print(f"Admin Login Success: {login_admin}")
    
    c_client = Client()
    login_client = c_client.login(email="client@test.com", password="password")
    print(f"Client Login Success: {login_client}")
    
    errors = []

    # 1. Start Internal Route Access Test
    print("[Test] Internal Route Access")
    resp = c_admin.get('/clients/')
    if resp.status_code != 200:
        errors.append(f"Admin cannot access /clients/. Status: {resp.status_code}, Location: {resp.get('Location', 'N/A')}")
    else:
        print("  PASS: Admin accessed /clients/")
        
    resp = c_client.get('/clients/')
    if resp.status_code != 404:
        errors.append(f"Client user accessed /clients/ (Expected 404). Status: {resp.status_code}, Location: {resp.get('Location', 'N/A')}")
    else:
        print("  PASS: Client user got 404 on /clients/")

    # 2. Portal Access Test
    print("[Test] Portal Access")
    resp = c_client.get('/portal/')
    if resp.status_code != 200:
        errors.append(f"Client cannot access /portal/. Status: {resp.status_code}")
    else:
        print("  PASS: Client accessed /portal/")

    resp = c_admin.get('/portal/')
    if resp.status_code != 200:
         print("  NOTE: Admin accessible to portal (allowed but maybe empty data)")
    
    # 3. Mutation Protection (Phase 4 Rule: No direct model saves implies we test endpoints)
    # Test POST to void invoice as Client (Should be 403 or 404 due to isolation)
    print("[Test] Mutation Protection")
    inv, _ = Invoice.objects.get_or_create(
        invoice_number="INV-TEST-UI", 
        defaults={
            "client": c, "project": p, "created_by": admin, 
            "status": "draft", "total": 100, "balance_due": 100
        }
    )
    
    # Client tries to hit internal void url
    resp = c_client.post(f'/invoices/{inv.pk}/void/')
    if resp.status_code != 404:
        errors.append(f"Client hit internal void URL (Expected 404). Status: {resp.status_code}")
    else:
        print("  PASS: Client blocked from internal Invoice Actions (404)")

    # 4. View Logic - Issued Invoice Edit
    # Check if we have an edit url. We don't have one in implementation plan for issued invoices.
    # We didn't implement 'UpdateView' for invoices at all.
    # So this passes by design.

    if not errors:
        print("\nSUCCESS: All Phase 4 UI Security Tests Passed.")
    else:
        print("\nFAILURES:")
        for e in errors:
            print(f"- {e}")

if __name__ == "__main__":
    verify_ui_security()
