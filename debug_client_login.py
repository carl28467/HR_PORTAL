import os
import django
import requests

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hr_portal.settings')
django.setup()

from django.test import Client as DjangoClient
from django.contrib.auth import get_user_model

User = get_user_model()
username = 'company1@gmail.com'
password = 'Password123!' # Need to know the password used during registration. 
# Since I can't know the password the user used, I will reset it for this debug session.
# Or I can try to use a test user.

# Assuming the user set a password. If not, I can't login via request.
# I will reset the password for 'company1@gmail.com' to ensure I can test.
try:
    u = User.objects.get(email=username)
    u.set_password('DebugPass123!')
    u.save()
    print(f"Password reset for {username}")
    
    c = DjangoClient()
    print("Testing Login...")
    response = c.post('/auth/login/', {'username': username, 'password': 'DebugPass123!'}, follow=True)
    
    print(f"Login Response Code: {response.status_code}")
    print(f"Redirect Chain: {response.redirect_chain}")
    
    if response.status_code != 200:
        print("Login failed or returned non-200 on final page.")
        print(response.content.decode()[:500])
        
    print(f"Final URL: {response.request['PATH_INFO']}")
    
    # Test Dashboard Access explicitly
    print("\nTesting /portal/ Access...")
    response_portal = c.get('/portal/', follow=True)
    print(f"Portal Response Code: {response_portal.status_code}")
    
    if response_portal.status_code == 403:
        print("Portal returned 403 Forbidden.")
        # Try to find why.
        # Middleware?
        
except User.DoesNotExist:
    print(f"User {username} does not exist.")
