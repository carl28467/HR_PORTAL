import os
import django
from dotenv import load_dotenv

load_dotenv()
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hr_portal.settings')
django.setup()

from apps.core.models import Role, Permission
from apps.accounts.models import User
from apps.audit.models import AuditLog
from apps.core.services.base import BaseService
from django.test import RequestFactory
from apps.audit.middleware import _thread_locals
import pytest

def verify():
    print("\n--- 1. Timestamp Verification ---")
    # Verify TimeStampedModel inheritance
    role = Role.objects.create(name='Timestamp Role')
    print(f"Role created_at: {role.created_at}")
    assert role.created_at is not None, "Role missing created_at"
    assert role.updated_at is not None, "Role missing updated_at"
    role.delete()

    print("\n--- 2. Automated Audit Verification ---")
    # Clean previous logs
    AuditLog.objects.all().delete()
    
    # Create User via ORM - should trigger signal (User is authenticated in 'system' context technically none, so actor=None but log exists)
    # To test fully, we simulate middleware thread local
    superuser = User.objects.filter(is_superuser=True).first()
    _thread_locals.user = superuser
    
    perm = Permission.objects.create(codename='audit.test', module='audit', description='Test')
    
    log = AuditLog.objects.last()
    print(f"Audit Log for Permission Create: {log}")
    assert log is not None, "Audit Log not created for Permission"
    assert log.action == 'CREATE'
    assert log.target_model == 'Permission'
    assert log.actor == superuser
    
    _thread_locals.user = None # access cleanup

    print("\n--- 3. Service Layer Verification ---")
    service = BaseService(actor=superuser)
    # Superuser has all permissions
    try:
        service.check_permission('any.perm')
        print("Service Permission check passed for Superuser")
    except Exception as e:
        print(f"Service Permission check FAILED: {e}")
        raise e

    print("\n✅ Deep Constraint Verification Successful!")

if __name__ == '__main__':
    verify()
