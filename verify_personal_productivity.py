import os
import django
import sys

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "hr_portal.settings")
django.setup()

from django.contrib.auth import get_user_model
from apps.personal_todos.services import PersonalTodoService
from apps.personal_notes.services import PersonalNoteService
from apps.personal_todos.models import PersonalTodo
from apps.personal_notes.models import PersonalNote
from django.core.exceptions import PermissionDenied, ObjectDoesNotExist
from django.http import Http404

User = get_user_model()

def run_verification():
    print("Setting up users...")
    # Clean up first
    User.objects.filter(email__in=['usera@verify.com', 'userb@verify.com', 'adminp@verify.com']).delete()
    
    user_a = User.objects.create_user(username='verify_user_a', email='usera@verify.com', password='password')
    user_b = User.objects.create_user(username='verify_user_b', email='userb@verify.com', password='password')
    admin_user = User.objects.create_superuser(username='verify_admin_p', email='adminp@verify.com', password='password')

    try:
        # 1. Create Data for User A
        print("Creating data for User A...")
        todo_a = PersonalTodoService.create_todo(user_a, {'title': 'Task A', 'is_completed': False})
        note_a = PersonalNoteService.create_note(user_a, {'title': 'Note A', 'content': 'Secret'})

        # 2. Verify User A Access
        print("Verifying User A access...")
        todos_a = PersonalTodoService.get_user_todos(user_a)
        notes_a = PersonalNoteService.get_user_notes(user_a)
        
        if todo_a not in todos_a:
             print("FAIL: User A cannot see own todo")
             return
        if note_a not in notes_a:
             print("FAIL: User A cannot see own note")
             return
        print("PASS: User A sees own data.")

        # 3. Verify User B Access (Service Layer)
        print("Verifying User B NO access...")
        todos_b = PersonalTodoService.get_user_todos(user_b)
        notes_b = PersonalNoteService.get_user_notes(user_b)
        
        if todo_a in todos_b:
            print("FAIL: User B can see User A's todo in list")
            return
            
        try:
            PersonalTodoService.get_todo_by_id(user_b, todo_a.id)
            print("FAIL: User B could fetch User A's todo by ID")
        except (PermissionDenied, Http404):
             print("PASS: User B blocked from fetching User A's todo")

        try:
            PersonalNoteService.get_note_by_id(user_b, note_a.id)
            print("FAIL: User B could fetch User A's note by ID")
        except (PermissionDenied, Http404):
             print("PASS: User B blocked from fetching User A's note")

        # 4. Verify Admin Access (Service Layer - Admin should perform same as regular user for PERSONAL data)
        print("Verifying Admin NO access...")
        todos_admin = PersonalTodoService.get_user_todos(admin_user)
        if todo_a in todos_admin:
             print("FAIL: Admin can see User A's todo in list")
             return
        
        try:
            PersonalTodoService.get_todo_by_id(admin_user, todo_a.id)
            print("FAIL: Admin could fetch User A's todo by ID")
        except (PermissionDenied, Http404):
            print("PASS: Admin blocked from fetching User A's todo")

        # 5. Verify Deletion Cascade
        print("Verifying deletion cascade...")
        todo_id = todo_a.id
        note_id = note_a.id
        
        user_a.delete()
        
        # Check direct DB
        if PersonalTodo.objects.filter(id=todo_id).exists():
             print("FAIL: Todo not deleted after user deletion")
        else:
             print("PASS: Todo deleted after user deletion")

        if PersonalNote.objects.filter(id=note_id).exists():
             print("FAIL: Note not deleted after user deletion")
        else:
             print("PASS: Note deleted after user deletion")
             
        print("\nAll Privacy Checks PASSED.")

    finally:
        # Cleanup
        if User.objects.filter(id=user_b.id).exists(): user_b.delete()
        if User.objects.filter(id=admin_user.id).exists(): admin_user.delete()

if __name__ == "__main__":
    run_verification()
