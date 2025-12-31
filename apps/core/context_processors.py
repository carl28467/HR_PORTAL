from .utils import get_user_type, USER_TYPE_ADMIN, USER_TYPE_EMPLOYEE, USER_TYPE_CLIENT

def current_user_type(request):
    if hasattr(request, 'user') and request.user.is_authenticated:
        return {
            'user_type': get_user_type(request.user),
            'USER_TYPE_ADMIN': USER_TYPE_ADMIN,
            'USER_TYPE_EMPLOYEE': USER_TYPE_EMPLOYEE,
            'USER_TYPE_CLIENT': USER_TYPE_CLIENT,
        }
    return {}
