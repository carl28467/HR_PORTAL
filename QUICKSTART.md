# HR Portal - Quick Start Guide

## 🚀 Quick Installation (5 Minutes)

### 1. Prerequisites Check
```powershell
# Verify installations
python --version        # Should be 3.8+
psql --version         # Should be PostgreSQL 12+
redis-cli --version    # Should be Redis 5.0+
```

### 2. Setup Database
```powershell
# Login to PostgreSQL
psql -U postgres

# In PostgreSQL prompt:
CREATE DATABASE hr_portal;
\q
```

### 3. Install & Run
```powershell
# Navigate to project
cd HR_3

# Create virtual environment
python -m venv venv
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Initialize system data
python setup_permissions.py

# Start Redis (in separate terminal)
redis-server

# Run development server
python manage.py runserver
```

### 4. Access the System
- **Admin Panel**: http://127.0.0.1:8000/admin/
- **Employee Portal**: http://127.0.0.1:8000/
- **Client Portal**: http://127.0.0.1:8000/portal/

---

## 📁 Project Overview

```
HR_3/
├── apps/                    # 20 Django applications
│   ├── core/               # RBAC, Roles, Permissions
│   ├── accounts/           # User authentication
│   ├── employees/          # Employee management
│   ├── clients/            # Client organizations
│   ├── teams/              # Team management
│   ├── projects/           # Project & task management
│   ├── leaves/             # Leave management system
│   ├── calendar/           # Calendar integration
│   ├── notifications/      # In-app notifications
│   ├── knowledge_base/     # Knowledge articles
│   ├── help_articles/      # Help documentation
│   ├── project_requests/   # Client project requests
│   ├── team_chat/          # Real-time team chat
│   ├── chat/               # General chat
│   ├── estimates/          # Estimate generation
│   ├── invoices/           # Invoice management
│   ├── payments/           # Payment processing
│   ├── portal/             # Portal views
│   ├── announcements/      # System announcements
│   ├── timecards/          # Employee time tracking
│   ├── personal_todos/     # Personal task list
│   ├── personal_notes/     # Personal notes
│   └── audit/              # Audit logging
├── templates/              # Global templates
├── media/                  # User uploads
├── hr_portal/              # Project settings
├── requirements.txt        # Python dependencies
├── README.md              # Full documentation
└── REQUIREMENTS.md        # System requirements
```

---

## 🔑 Key Features Summary

### For Administrators
✅ User & role management with RBAC  
✅ Leave policy configuration & approval  
✅ Project & team management  
✅ Client project request review  
✅ Knowledge base article publishing  
✅ Complete audit trail  
✅ Financial document management  

### For Employees
✅ Leave request submission & tracking  
✅ Task management & collaboration  
✅ Team chat (real-time)  
✅ Calendar view (tasks & leaves)  
✅ Knowledge base access  
✅ In-app notifications  
✅ Profile management  

### For Clients
✅ Project request submission  
✅ Project progress viewing  
✅ Dedicated client portal  
✅ Task visibility  
✅ Notification system  

---

## 🔐 Default Roles & Permissions

### Admin Role
- Full system access
- User management (`user.create`, `user.update`, `user.delete`, `user.view`)
- Leave approval (`leave.approve`)
- Project management (`project.create`, `project.update`, `project.delete`, `project.view_budget`)
- Knowledge base publishing (`article.publish`)

### Employee Role
- Task viewing and updating (`task.view`, `task.update`)
- Leave request submission (`leave.request`, `leave.view_own`)
- Calendar access (`calendar.view`)
- Knowledge base viewing (`article.view`)
- Team chat access (`chat.view`)

### Client Role
- Portal access (`portal.access`)
- Project request submission (`project_request.create`)
- Assigned project viewing (`project.view`)
- Limited task viewing (`task.view`)

---

## 📊 Common Workflows

### Leave Request (Employee)
1. Navigate to `/leaves/request/`
2. Select leave type, dates, and reason
3. Submit → Status: PENDING
4. Admin reviews at `/leaves/admin/`
5. Admin approves/rejects
6. Employee receives notification
7. Balance updated (if approved)

### Project Request (Client)
1. Client logs in to portal
2. Navigate to `/portal/requests/`
3. Submit request with details
4. Admin receives notification
5. Admin reviews at `/admin/requests/<id>/`
6. Admin approves/declines
7. Client receives notification
8. If approved, project can be created

### Knowledge Article Publishing (Admin)
1. Navigate to `/knowledge-base/create/`
2. Write article (CKEditor)
3. Save as DRAFT
4. Preview and edit as needed
5. Click "Publish"
6. Status → PUBLISHED
7. Broadcast notification sent
8. Article visible to all users

### Task Assignment
1. Admin/Team Lead goes to project
2. Click "Create Task"
3. Fill details (assignee filtered by project)
4. Task created (Status: TODO)
5. Assignee can update status
6. Comments and attachments supported
7. Mark as DONE when complete

---

## 🧪 Verification Scripts

Test system functionality with these scripts:

```powershell
# Verify leave management
python verify_leave_requests.py

# Verify project-team allocation
python verify_project_team_allocation.py

# Verify calendar integration
python verify_calendar.py

# Verify knowledge base
python verify_knowledge_base.py

# Check roles and permissions
python check_role_perms.py

# Debug permissions
python debug_permissions.py

# Debug task assignment
python debug_task_assignee.py

# Verify announcements
python verify_announcements.py

# Verify timecards
python verify_timecards.py

# Verify phase 4 UI
python verify_phase4_ui.py
```

---

## 🔧 Environment Variables (.env)

```env
# Database
DB_NAME=hr_portal
DB_USER=postgres
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=5432

# Django
SECRET_KEY=your_secret_key_here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Redis (for chat)
REDIS_HOST=localhost
REDIS_PORT=6379

# Email (optional)
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your_email@gmail.com
EMAIL_HOST_PASSWORD=your_app_password

# Stripe (optional)
STRIPE_PUBLIC_KEY=pk_test_xxx
STRIPE_SECRET_KEY=sk_test_xxx
STRIPE_WEBHOOK_SECRET=whsec_xxx
```

---

## ⚠️ Troubleshooting Quick Fixes

### Database Connection Error
```powershell
# Check if PostgreSQL is running
Get-Service postgresql*

# If not running, start it
Start-Service postgresql-x64-14
```

### Redis Not Running (Chat doesn't work)
```powershell
# Start Redis
redis-server

# Test connection
redis-cli ping  # Should return PONG
```

### Permission Denied
```powershell
# Re-run permission setup
python setup_permissions.py

# Verify user roles in admin panel
# http://127.0.0.1:8000/admin/
```

### Template Not Found
```powershell
# Clear Python cache
Get-ChildItem -Recurse -Filter __pycache__ | Remove-Item -Recurse -Force

# Restart server
python manage.py runserver
```

### Static Files Not Loading
```powershell
# For development, ensure DEBUG=True in settings
# For production, collect static files
python manage.py collectstatic
```

---

## 📚 Essential URLs

| Feature | URL | Access |
|---------|-----|--------|
| Admin Panel | `/admin/` | Superuser/Admin |
| Employee Dashboard | `/` | Internal users |
| Client Portal | `/portal/` | Clients |
| My Leaves | `/leaves/` | Employees |
| Leave Request | `/leaves/request/` | Employees |
| HR Leave Admin | `/leaves/admin/` | HR/Admin |
| Calendar | `/calendar/` | All authenticated |
| Knowledge Base | `/knowledge-base/` | All authenticated |
| Help Articles | `/help/` | All authenticated |
| Teams | `/teams/` | Internal users |
| Projects | `/projects/` | Internal users |
| Notifications | `/notifications/` | All authenticated |
| Team Chat | `/team-chat/<team_id>/` | Team members |
| Project Requests (Client) | `/portal/requests/` | Clients |
| Project Requests (Admin) | `/admin/requests/` | Admins |

---

## 🚀 Deployment Checklist

Before deploying to production:

- [ ] Set `DEBUG = False`
- [ ] Change `SECRET_KEY` to a strong, unique value
- [ ] Update `ALLOWED_HOSTS` with your domain
- [ ] Configure production database (credentials in `.env`)
- [ ] Set up SSL/TLS certificates (HTTPS)
- [ ] Configure email backend for notifications
- [ ] Set up Redis for production (persistent)
- [ ] Configure static files serving (WhiteNoise/CDN)
- [ ] Set up database backups (automated)
- [ ] Configure logging and monitoring
- [ ] Run `python manage.py collectstatic`
- [ ] Run migrations on production database
- [ ] Test in staging environment first
- [ ] Set up web server (Nginx/Apache)
- [ ] Configure process manager (Supervisor/systemd)
- [ ] Set up firewall rules
- [ ] Configure CSRF trusted origins
- [ ] Review security settings

---

## 💡 Useful Django Commands

```powershell
# Create new app
python manage.py startapp app_name

# Make migrations
python manage.py makemigrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Interactive shell
python manage.py shell

# Database shell
python manage.py dbshell

# Run tests
python manage.py test

# Check for issues
python manage.py check

# Collect static files (production)
python manage.py collectstatic

# Clear migrations (careful!)
# Delete migration files, then:
python manage.py makemigrations
python manage.py migrate --fake-initial
```

---

## 📖 Documentation Files

- **README.md**: Complete documentation with installation, features, architecture, workflows, troubleshooting
- **REQUIREMENTS.md**: Detailed functional/non-functional requirements, user stories, business rules
- **requirements.txt**: Python package dependencies
- **QUICKSTART.md**: This file - quick reference guide

---

## 🤝 Getting Help

1. **Check Documentation**: README.md has detailed explanations
2. **Review Requirements**: REQUIREMENTS.md has all specifications
3. **Run Verification Scripts**: Test specific functionality
4. **Check Django Admin**: Many features configurable via admin panel
5. **Check Logs**: Look for errors in console output
6. **Debug Mode**: Ensure `DEBUG=True` during development

---

## 📊 System Statistics

- **Django Version**: 5.1.4
- **Python Version**: 3.8+ (3.10+ recommended)
- **Database**: PostgreSQL 12+
- **Real-time**: Django Channels + Redis
- **Apps**: 20 Django applications
- **Models**: 50+ database models
- **Features**: 15+ major feature modules
- **Lines of Code**: ~10,000+ (estimated)

---

## 🎯 Next Steps After Installation

1. **Create Roles**: Go to `/admin/core/role/` and verify default roles exist
2. **Create Permissions**: Run `python setup_permissions.py`
3. **Create Leave Types**: Go to `/admin/leaves/leavetype/` and add leave types (Sick, Vacation, etc.)
4. **Create Leave Policies**: Set annual quotas for each role-leave type combination
5. **Create Teams**: Go to `/admin/teams/team/` and create teams
6. **Add Employees**: Create user accounts and assign Employee role
7. **Create Clients**: Go to `/admin/clients/client/` and add client organizations
8. **Create Projects**: Link projects to clients and assign teams
9. **Test Leave Request**: Submit a leave request as employee
10. **Test Project Request**: Submit a project request as client

---

**Pro Tip**: Start with the README.md for comprehensive documentation, then refer to this Quick Start for common tasks and troubleshooting.

**Last Updated**: December 31, 2025
