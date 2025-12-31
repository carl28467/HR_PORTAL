import os
import django
import sys
from datetime import date, timedelta

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hr_portal.settings')
django.setup()

from django.contrib.auth import get_user_model
from apps.leaves.models import LeaveType, LeaveRequest
from apps.leaves.services import LeaveService
from apps.teams.models import Team, TeamProfile
from apps.audit.models import AuditLog
from django.core.exceptions import PermissionDenied, ValidationError

User = get_user_model()

def clean_db():
    print("Cleaning DB...")
    LeaveRequest.objects.all().delete()
    LeaveType.objects.all().delete()
    TeamProfile.objects.all().delete()
    Team.objects.all().delete()
    User.objects.filter(email__endswith='@leavetest.com').delete()

def create_test_users():
    print("Creating Users...")
    admin = User.objects.create_superuser('admin_leave_test', 'admin@leavetest.com', 'password')
    supervisor = User.objects.create_user('sup_leave_test', 'sup@leavetest.com', 'password')
    employee = User.objects.create_user('emp_leave_test', 'emp@leavetest.com', 'password')
    rando = User.objects.create_user('rando_leave_test', 'rando@leavetest.com', 'password')
    return admin, supervisor, employee, rando

def setup_team(supervisor, employee):
    print("Setting up Team...")
    team = Team.objects.create(name="Engineering")
    # Employee profile linked to supervisor
    TeamProfile.objects.create(user=employee, team=team, supervisor=supervisor)

def verify():
    # Helper to print pass/fail
    def assert_true(condition, msg):
        if condition: print(f"✅ PASS: {msg}")
        else: print(f"❌ FAIL: {msg}")

    def assert_raises(exc_type, func, msg):
        try:
            func()
            print(f"❌ FAIL: {msg} (Example: Should have raised {exc_type.__name__})")
        except exc_type as e:
            print(f"✅ PASS: {msg} (Caught {type(e).__name__})")
        except Exception as e:
            print(f"❌ FAIL: {msg} (Caught wrong exception: {type(e).__name__})")

    # 1. Setup
    try:
        clean_db()
        admin, supervisor, employee, rando = create_test_users()
        setup_team(supervisor, employee)
        
        lt_sick = LeaveType.objects.create(name="Sick Leave")
        
        # 2. Request Leave (Employee)
        print("\nTesting Leave Request...")
        leave1 = LeaveService.request_leave(
            employee, lt_sick.id, date(2025, 1, 1), date(2025, 1, 3), "Flu"
        )
        assert_true(leave1.status == 'PENDING', "Leave1 created as PENDING")
        assert_true(leave1.employee == employee, "Leave1 assigned to Employee")

        # 3. Request Invalid Dates
        print("\nTesting Invalid Dates...")
        assert_raises(ValidationError, lambda: LeaveService.request_leave(
            employee, lt_sick.id, date(2025, 1, 5), date(2025, 1, 1), "Bad dates"
        ), "Start > End should fail")

        # 4. Self Approval (Forbidden)
        print("\nTesting Self Approval...")
        assert_raises(PermissionDenied, lambda: LeaveService.approve_leave(
            employee, leave1.id
        ), "Employee cannot approve own leave")

        # 5. Rando Approval (Forbidden)
        print("\nTesting Unauthorized Approval...")
        assert_raises(PermissionDenied, lambda: LeaveService.approve_leave(
            rando, leave1.id
        ), "Random user cannot approve leave")

        # 6. Supervisor Approval (Allowed)
        print("\nTesting Supervisor Approval...")
        LeaveService.approve_leave(supervisor, leave1.id, "Get well soon")
        leave1.refresh_from_db()
        assert_true(leave1.status == 'APPROVED', "Supervisor approved leave")
        assert_true(leave1.reviewed_by == supervisor, "Reviewer set to supervisor")

        # 7. Audit Log Check
        print("\nVerifying Audit Logs...")
        audits = AuditLog.objects.filter(target_id=str(leave1.id))
        assert_true(audits.count() >= 2, "At least 2 audit logs (Request + Approve)")
        request_log = audits.filter(changes__description="LEAVE_REQUESTED").first()
        approve_log = audits.filter(changes__description="LEAVE_APPROVED").first()
        assert_true(request_log is not None, "Request logged")
        assert_true(approve_log is not None, "Approval logged")

        # 8. Admin Approval (Allowed)
        print("\nTesting Admin Approval...")
        leave2 = LeaveService.request_leave(employee, lt_sick.id, date(2025, 2, 1), date(2025, 2, 2), "Admin check")
        LeaveService.approve_leave(admin, leave2.id, "Admin OK")
        leave2.refresh_from_db()
        assert_true(leave2.status == 'APPROVED', "Admin approved leave")

        print("\nAll Tests Completed.")

    except Exception as e:
        print(f"❌ CRITICAL ERROR: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    verify()
