from django.core.exceptions import PermissionDenied

class BaseService:
    """
    Base class for Domain Services.
    Enforces that an `actor` (User) is present for operations.
    """
    def __init__(self, actor):
        self.actor = actor

    def check_permission(self, perm_codename):
        if not self.actor or not self.actor.is_authenticated:
            raise PermissionDenied("User must be authenticated.")
        
        if not self.actor.has_perm(perm_codename):
            raise PermissionDenied(f"Permission denied: {perm_codename}")

    # Example generic create method pattern
    # def create_resource(self, model_class, data, perm_required):
    #     self.check_permission(perm_required)
    #     instance = model_class.objects.create(**data)
    #     return instance
