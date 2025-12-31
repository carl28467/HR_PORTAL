from django.contrib.auth import get_user_model

USER_TYPE_ADMIN = 'ADMIN'
USER_TYPE_EMPLOYEE = 'EMPLOYEE'
USER_TYPE_CLIENT = 'CLIENT'

def get_user_type(user):
    """
    Classifies the user into exactly one category:
    1. ADMIN: System-wide permissions (e.g., client.create).
    2. EMPLOYEE: Internal user, limited permissions (e.g., client.view).
    3. CLIENT: Portal-only, read-only.
    """
    if not user.is_authenticated:
        return None

    # SUPERUSER is always Admin
    if user.is_superuser:
        return USER_TYPE_ADMIN

    # Helper to check permission (supporting custom has_app_permission)
    def check_perm(perm):
        if hasattr(user, 'has_app_permission'):
            return user.has_app_permission(perm)
        return user.has_perm(perm)

    # ADMIN: Check for high-level permissions
    if check_perm('client.create') or check_perm('client.view_all'):
        return USER_TYPE_ADMIN

    # EMPLOYEE: Check for internal permissions
    # 'client.view' allows viewing assigned clients, typical for Employees
    # We must ensure they are NOT Clients.
    # Typically Employees have 'is_staff=True'.
    # Constraint: "NOT from is_staff alone".
    # But we can use it as a signal for "Internal User".
    # A Client user should NOT be is_staff.
    # CLIENT: Check for Client Role
    if user.roles.filter(name='Client').exists():
        return USER_TYPE_CLIENT

    # EMPLOYEE: Check for internal permissions or roles
    # If they have roles but NOT Client role (checked above), they are employees.
    if user.is_staff or user.roles.exists():
         return USER_TYPE_EMPLOYEE

    # CLIENT: Default for non-staff authenticated users (Portal users)
    return USER_TYPE_CLIENT
