import os
import django
import random
from django.utils import timezone

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hr_portal.settings')
django.setup()

from django.contrib.auth import get_user_model
from apps.core.models import Role

User = get_user_model()

def seed_employees():
    print("Seeding employees...")
    
    # Ensure Roles exist
    role_dev, _ = Role.objects.get_or_create(name="Developer", defaults={'description': 'Software Developer'})
    role_des, _ = Role.objects.get_or_create(name="Designer", defaults={'description': 'UI/UX Designer'})
    role_hr, _ = Role.objects.get_or_create(name="HR Manager", defaults={'description': 'Human Resources'})
    role_qa, _ = Role.objects.get_or_create(name="QA Engineer", defaults={'description': 'Quality Assurance'})
    
    employees = [
        {
            'email': 'alice.dev@company.com',
            'first_name': 'Alice',
            'last_name': 'Cooper',
            'role': role_dev,
            'phone': '+1-555-0101',
            'address': '123 Code Lane, Silicon Valley',
            'employee_id': 'E001'
        },
        {
            'email': 'bob.design@company.com',
            'first_name': 'Bob',
            'last_name': 'Ross',
            'role': role_des,
            'phone': '+1-555-0102',
            'address': '456 Palette St, Artville',
            'employee_id': 'E002'
        },
        {
            'email': 'charlie.hr@company.com',
            'first_name': 'Charlie',
            'last_name': 'Chaplin',
            'role': role_hr,
            'phone': '+1-555-0103',
            'address': '789 People Rd, Humania',
            'employee_id': 'E003'
        },
        {
            'email': 'dave.led@company.com',
            'first_name': 'Dave',
            'last_name': 'Grohl',
            'role': role_dev,
            'phone': '+1-555-0104',
            'address': '321 Rock Blvd, Melody City',
            'employee_id': 'E004'
        },
        {
            'email': 'eve.qa@company.com',
            'first_name': 'Eve',
            'last_name': 'Polastri',
            'role': role_qa,
            'phone': '+1-555-0105',
            'address': '654 Bug Free Way, Testland',
            'employee_id': 'E005'
        }
    ]
    
    created_count = 0
    for emp in employees:
        if not User.objects.filter(email=emp['email']).exists():
            user = User.objects.create_user(
                email=emp['email'],
                username=emp['email'],
                password='password123',
                first_name=emp['first_name'],
                last_name=emp['last_name'],
                phone_number=emp['phone'],
                address=emp['address'],
                employee_id=emp['employee_id'],
                is_verified=True
            )
            user.roles.add(emp['role'])
            created_count += 1
            print(f"Created {user.email} ({emp['role'].name})")
        else:
            print(f"Skipped {emp['email']} (already exists)")

    print(f"Seeding complete. Created {created_count} new employees.")

if __name__ == '__main__':
    seed_employees()
