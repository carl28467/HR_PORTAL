from .models import HelpArticle

class HelpArticleService:
    @staticmethod
    def get_help_articles(user):
        # Optimization: select_related category
        qs = HelpArticle.objects.filter(status='PUBLISHED').select_related('category')

        # Check for Internal Status
        # A user is internal if they have employee_id OR is_superuser OR is_staff.
        # Clients (External) should NOT have these set typically, or we check for Client Membership if needed.
        # But deny-by-default suggests we only allow if we confirm internal status.
        is_internal = user.is_superuser or user.is_staff or (user.employee_id is not None)

        if not is_internal:
            return qs.none()

        # Admin check
        has_admin_privileges = False
        if user.is_superuser:
            has_admin_privileges = True
        elif user.roles.filter(name='Admin').exists():
             has_admin_privileges = True
        
        if has_admin_privileges:
            return qs
        else:
            return qs.filter(audience='ALL_EMPLOYEES')
