from django.core.exceptions import PermissionDenied
from django.contrib.auth.mixins import AccessMixin

class PermissionRequiredMixin(AccessMixin):
    """
    CBV Mixin to verify usage of a specific permission.
    Set `required_permission` in the view class.
    """
    required_permission = None

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        
        if self.required_permission and not request.user.has_app_permission(self.required_permission):
            raise PermissionDenied(f"Missing permission: {self.required_permission}")
            
        return super().dispatch(request, *args, **kwargs)
