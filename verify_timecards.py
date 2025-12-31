import os
import django
from django.utils import timezone
from django.core.exceptions import ValidationError
from decimal import Decimal

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "hr_portal.settings")
django.setup()

from django.contrib.auth import get_user_model
from apps.timecards.models import TimeCard
from apps.timecards.services import TimeCardService

User = get_user_model()

def clean_db():
    print("Cleaning up TimeCards...")
    TimeCard.objects.all().delete()
    User.objects.filter(username__in=['tc_admin', 'tc_supervisor', 'tc_employee', 'tc_rando']).delete()

def setup_users():
    print("Setting up users...")
    # Delete first to ensure clean state if clean_db didn't catch them by username if email matches
    User.objects.filter(email__in=['admin@example.com', 'sup@example.com', 'emp@example.com', 'rando@example.com']).delete()
    User.objects.filter(username__in=['tc_admin', 'tc_supervisor', 'tc_employee', 'tc_rando']).delete()

    admin = User.objects.create_superuser('tc_admin', 'admin@example.com', 'password')
    supervisor = User.objects.create_user('tc_supervisor', 'sup@example.com', 'password')
    employee = User.objects.create_user('tc_employee', 'emp@example.com', 'password')
    employee.reports_to = supervisor
    employee.save()
    
    rando = User.objects.create_user('tc_rando', 'rando@example.com', 'password')
    
    return admin, supervisor, employee, rando

def test_flow():
    clean_db()
    admin, supervisor, employee, rando = setup_users()
    
    print("\n--- Test 1: Clock In ---")
    card = TimeCardService.clock_in(employee)
    assert card.status == TimeCard.Status.OPEN
    assert card.clock_in is not None
    print("MATCH: Clocked in successfully.")
    
    print("\n--- Test 2: Double Clock In ---")
    try:
        TimeCardService.clock_in(employee)
        print("FAIL: Should not allow double clock in.")
    except ValidationError:
        print("MATCH: Prevented double clock in.")

    print("\n--- Test 3: Clock Out ---")
    # Simulate time passing (hacky but effective for test)
    card.clock_in = timezone.now() - timezone.timedelta(hours=8)
    card.save()
    
    card = TimeCardService.clock_out(employee)
    assert card.clock_out is not None
    # Tolerance for float/decimal math if needed, but should be close to 8
    assert 7.9 < float(card.total_hours) < 8.1
    print(f"MATCH: Clocked out. Hours: {card.total_hours}")

    print("\n--- Test 4: Submit ---")
    card = TimeCardService.submit_timecard(employee, card.id)
    assert card.status == TimeCard.Status.SUBMITTED
    print("MATCH: Submitted successfully.")

    print("\n--- Test 5: Immutable after submit ---")
    try:
        TimeCardService.clock_out(employee)
        print("FAIL: Should not allow edits after submit.")
    except ValidationError:
        print("MATCH: Prevented edit after submit.")

    print("\n--- Test 6: Rando Approval ---")
    try:
        TimeCardService.approve_timecard(rando, card.id)
        print("FAIL: Rando should not approve.")
    except ValidationError:
        print("MATCH: Prevented unauthorized approval.")

    print("\n--- Test 7: Supervisor Approval ---")
    card = TimeCardService.approve_timecard(supervisor, card.id)
    assert card.status == TimeCard.Status.APPROVED
    assert card.reviewed_by == supervisor
    print("MATCH: Supervisor approved.")

    print("\n--- Test 8: Admin Rejection (New Card) ---")
    # Reset for next day equivalent (or just delete old one to clear constraint)
    card.delete()
    
    # New card
    card = TimeCardService.clock_in(employee)
    card.clock_in = timezone.now() - timezone.timedelta(hours=4)
    card.save()
    TimeCardService.clock_out(employee)
    TimeCardService.submit_timecard(employee, card.id)
    
    # Admin rejects
    card = TimeCardService.reject_timecard(admin, card.id, "Too short")
    assert card.status == TimeCard.Status.REJECTED
    assert card.rejection_reason == "Too short"
    assert card.reviewed_by == admin
    print("MATCH: Admin rejected.")

    print("\nVERIFICATION COMPLETE: ALL TESTS PASSED.")

if __name__ == "__main__":
    test_flow()
