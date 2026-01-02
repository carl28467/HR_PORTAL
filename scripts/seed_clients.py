from django.contrib.auth import get_user_model
from apps.clients.services import ClientService
from apps.clients.models import Client
from apps.core.models import Role

User = get_user_model()
# Find a superuser to act as the creator (Service requires an actor)
admin = User.objects.filter(is_superuser=True).first()

if not admin:
    print("No admin user found. Creating a temporary system admin for seeding...")
    # Fallback if no admin exists (unlikely in dev but good for robustness)
    # Actually, better to error out or pick the first user if any.
    # Let's assume there is one as user is logged in.
    admin = User.objects.first()

if not admin:
    print("CRITICAL: No users found in database. Cannot run service.")
    exit(1)

print(f"Using actor: {admin}")

service = ClientService(admin)

clients_data = [
    {
        "name": "TechFlow Solutions",
        "contact_email": "contact@techflow.com",
        "contact_phone": "+1-555-0101",
        "notes": "Leading provider of flow technology and enterprise solutions.",
        "status": "ACTIVE",
        "password": "ClientPass123!",
        "password_confirm": "ClientPass123!"
    },
    {
        "name": "Nebula Corp",
        "contact_email": "info@nebulacorp.io",
        "contact_phone": "+1-555-0102",
        "notes": "Cloud infrastructure and distributed systems specialists.",
        "status": "ACTIVE",
        "password": "ClientPass123!",
        "password_confirm": "ClientPass123!"
    },
    {
        "name": "Apex Innovations",
        "contact_email": "hello@apexinnovations.net",
        "contact_phone": "+1-555-0103",
        "notes": "Top tier innovation lab focusing on AI and ML.",
        "status": "ACTIVE",
        "password": "ClientPass123!",
        "password_confirm": "ClientPass123!"
    },
    {
        "name": "Quantum Systems",
        "contact_email": "support@quantumsys.org",
        "contact_phone": "+1-555-0104",
        "notes": "Quantum computing research partners and hardware suppliers.",
        "status": "ACTIVE",
        "password": "ClientPass123!",
        "password_confirm": "ClientPass123!"
    }
]

for data in clients_data:
    email = data['contact_email']
    
    # Check if client or user already exists to avoid duplication errors
    if Client.objects.filter(contact_email=email).exists():
        print(f"SKIP: Client with email {email} already exists.")
        continue
        
    if User.objects.filter(email=email).exists():
        print(f"SKIP: User with email {email} already exists. Cannot create client user.")
        continue

    try:
        print(f"Creating client: {data['name']}...")
        # create_client modifies the dict by popping passwords, so we pass a copy? 
        # No, we can just pass it, we don't reuse the dict.
        client = service.create_client(data)
        print(f"  SUCCESS: Created Client ID {client.id}")
        
        # Verify user
        if User.objects.filter(email=email).exists():
             u = User.objects.get(email=email)
             print(f"  SUCCESS: Created User {u.username} (ID: {u.id})")
             if u.roles.filter(name='Client').exists():
                 print("  SUCCESS: User has 'Client' role")
             else:
                 print("  WARNING: User missing 'Client' role")
        else:
             print(f"  ERROR: User account was NOT created for {email}")
             
    except Exception as e:
        print(f"  ERROR: Failed to create client {data['name']}: {e}")
        import traceback
        traceback.print_exc()

print("\nSeeding complete.")
