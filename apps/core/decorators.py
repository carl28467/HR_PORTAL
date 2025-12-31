from functools import wraps
from django.core.exceptions import PermissionDenied

def requires_permission(perm_codename):
    """
    Decorator to check if the user has a specific permission.
    Raises 403 PermissionDenied if not.
    """
    def decorator(view_func):
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            if not request.user.is_authenticated:
                from django.contrib.auth.views import redirect_to_login
                return redirect_to_login(request.get_full_path())
            if not request.user.has_app_permission(perm_codename):
                raise PermissionDenied(f"Missing permission: {perm_codename}")
            return view_func(request, *args, **kwargs)
        return _wrapped_view
    return decorator
