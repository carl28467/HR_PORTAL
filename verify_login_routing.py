import os
import django
from django.conf import settings

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hr_portal.settings')
django.setup()

from django.test import RequestFactory
from django.urls import reverse
from django.contrib.auth.models import AnonymousUser

from apps.core.utils import get_user_type, USER_TYPE_ADMIN, USER_TYPE_EMPLOYEE, USER_TYPE_CLIENT
from apps.accounts.views import CustomLoginView
from apps.core.views import AdminDashboardView, EmployeeDashboardView
from django.core.exceptions import PermissionDenied
from django.http import Http404

def verify_routing():
    print("--- Verifying Login Routing & Access ---")
    User = django.contrib.auth.get_user_model()
    
    # 1. Setup Users
    # Admin
    admin_user, _ = User.objects.get_or_create(username='routing_admin', email='r_admin@test.com')
    admin_user.set_password('pass')
    admin_user.is_staff = True
    admin_user.save()
    # Grant Admin-like permission
    from apps.core.models import Permission, Role
    perm_create, _ = Permission.objects.get_or_create(codename='client.create', module='Clients')
    role_admin, _ = Role.objects.get_or_create(name='TestAdminRole')
    role_admin.permissions.add(perm_create)
    admin_user.roles.add(role_admin)
    
    # Employee
    emp_user, _ = User.objects.get_or_create(username='routing_emp', email='r_emp@test.com')
    emp_user.set_password('pass')
    emp_user.is_staff = True # Internal
    emp_user.save()
    # Grant Employee-like permission (View only)
    perm_view, _ = Permission.objects.get_or_create(codename='client.view', module='Clients')
    role_emp, _ = Role.objects.get_or_create(name='TestEmpRole')
    role_emp.permissions.add(perm_view)
    emp_user.roles.add(role_emp)
    
    # Client User
    client_user, _ = User.objects.get_or_create(username='routing_client', email='r_client@test.com')
    client_user.set_password('pass')
    client_user.is_staff = False # External
    client_user.save()
    
    # 2. Verify Classification
    print(f"Admin Type: {get_user_type(admin_user)} (Expected: {USER_TYPE_ADMIN})")
    print(f"Emp Type: {get_user_type(emp_user)} (Expected: {USER_TYPE_EMPLOYEE})")
    print(f"Client Type: {get_user_type(client_user)} (Expected: {USER_TYPE_CLIENT})")
    
    assert get_user_type(admin_user) == USER_TYPE_ADMIN
    assert get_user_type(emp_user) == USER_TYPE_EMPLOYEE
    assert get_user_type(client_user) == USER_TYPE_CLIENT
    
    # 3. Verify Login Redirect
    factory = RequestFactory()
    
    def check_redirect(user, expected_url):
        view = CustomLoginView()
        request = factory.get('/auth/login/')
        request.user = user
        view.request = request
        url = view.get_success_url()
        print(f"User {user.username} -> {url}")
        assert str(url) == expected_url
        
    print("\nChecking Redirects:")
    check_redirect(admin_user, reverse('admin_dashboard'))
    check_redirect(emp_user, reverse('dashboard'))
    check_redirect(client_user, reverse('portal:dashboard'))
    print("PASS: Redirects correct.")
    
    # 4. Verify Access Control (Admin Dashboard)
    print("\nChecking Admin Dashboard Access:")
    view = AdminDashboardView.as_view()
    
    # Admin accessing Admin Dash
    req_admin = factory.get(reverse('admin_dashboard'))
    req_admin.user = admin_user
    resp_admin = view(req_admin)
    print(f"Admin accessing AdminDash: {resp_admin.status_code}")
    assert resp_admin.status_code == 200
    
    # Employee accessing Admin Dash (Should be 403)
    req_emp = factory.get(reverse('admin_dashboard'))
    req_emp.user = emp_user
    try:
        view(req_emp)
        print("FAIL: Employee accessed AdminDash!")
    except PermissionDenied:
        print("PASS: Employee denied access to AdminDash.")
        
    print("\nVERIFICATION SUCCESSFUL")

if __name__ == '__main__':
    verify_routing()
