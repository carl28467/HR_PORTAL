
from django.utils import timezone
from django.core.cache import cache
from django.utils.deprecation import MiddlewareMixin
import threading

# Thread-local storage for current request/user context if needed for global access
_thread_locals = threading.local()

def get_current_user():
    return getattr(_thread_locals, 'user', None)

class ClientIsolationMiddleware(MiddlewareMixin):
    """
    Middleware to handle Client Isolation.
    Ensures that if the user is a Client User, we might set some global context or 
    ensure they don't see other data. 
    
    For now, we'll keep it simple as a placeholder or to set thread locals if used by managers.
    """
    def process_request(self, request):
        _thread_locals.user = getattr(request, 'user', None)
        # Future: Add isolation logic here (e.g. enforcing filters)
        
    def process_response(self, request, response):
        if hasattr(_thread_locals, 'user'):
            del _thread_locals.user
        return response

class ActiveUserMiddleware(MiddlewareMixin):
    def process_request(self, request):
        if request.user.is_authenticated:
            # Cache key to avoid DB write on every request
            key = f'user_last_online_{request.user.id}'
            if not cache.get(key):
                # Update DB and set cache for 5 minutes
                # Update without changing 'updated_at' if possible? 
                # User.objects.filter(pk=request.user.pk).update(last_online=timezone.now())
                # But 'update' doesn't trigger signals. 'save' does.
                # Let's use save(update_fields)
                request.user.last_online = timezone.now()
                request.user.save(update_fields=['last_online'])
                cache.set(key, True, 300) 
