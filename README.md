# HR Portal - Comprehensive HR & Project Management System

![Version](https://img.shields.io/badge/version-1.0.0-blue.svg)
![Django](https://img.shields.io/badge/Django-5.1.4-green.svg)
![Python](https://img.shields.io/badge/Python-3.8+-yellow.svg)
![License](https://img.shields.io/badge/license-MIT-red.svg)

## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [System Architecture](#system-architecture)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Configuration](#configuration)
- [Database Setup](#database-setup)
- [Running the Application](#running-the-application)
- [Application Modules](#application-modules)
- [User Roles & Permissions](#user-roles--permissions)
- [Workflows](#workflows)
- [API Documentation](#api-documentation)
- [Testing](#testing)
- [Deployment](#deployment)
- [Troubleshooting](#troubleshooting)
- [Contributing](#contributing)

---

## 🎯 Overview

**HR Portal** is a comprehensive, enterprise-grade Human Resources and Project Management System built with Django 5.1.4. It provides a unified platform for managing employees, clients, projects, leave requests, knowledge base articles, real-time chat, and much more.

### Key Highlights

- **Role-Based Access Control (RBAC)**: Fine-grained permission system with custom roles and atomic permissions
- **Multi-tenant Architecture**: Support for both internal employees and external clients
- **Real-time Communication**: WebSocket-based team chat and notifications
- **Complete Project Lifecycle**: From client requests to project completion and invoicing
- **Leave Management**: Comprehensive leave policy, allocation, and approval workflow
- **Knowledge Management**: Built-in knowledge base and help articles with publishing workflow
- **Audit Logging**: Complete audit trail for all critical operations

---

## ✨ Features

### 👥 User Management
- Custom user model extending Django's AbstractUser
- Email-based authentication
- **Profile Management**: Self-service profile editing and avatar upload
- **Security**: Self-service password change functionality
- Role assignment and history tracking
- Direct reporting relationships (reports_to)
- Last online tracking

### 🔐 Role-Based Access Control (RBAC)
- Atomic permission units (e.g., `user.create`, `project.view_budget`)
- Role definitions with permission aggregation
- System roles (cannot be deleted)
- Dynamic permission checking integrated with Django's auth system
- Permission inheritance and role history

### 👔 Employee Management
- Employee profiles with unique IDs
- Department and role assignment
- Direct supervisor/manager relationships
- Activity tracking
- Role history management

### 🏢 Client Management
- Client organization profiles
- Contact information management
- Client status tracking (Active, Inactive, Archived)
- Client-specific portals
- Project request submission
- Client isolation middleware for data security

### 📊 Project Management
- Complete project lifecycle (Draft → Active → On Hold → Completed → Archived)
- Project member assignment with roles (Lead, Contributor, Observer)
- Task management with priorities and status tracking
- Task comments and attachments
- Project proposals with approval workflow
- Recurring task templates
- Progress tracking and reporting
- Team assignment to projects

### 👨‍👩‍👧‍👦 Team Management
- Team creation and management
- Team member roles (Lead, Member)
- Team-project allocation
- Team-based chat rooms
- Team visibility controls

### 📝 Task Management
- Task creation by Admins and Team Leads
- Task assignment and status tracking
- Priority levels (Low, Medium, High)
- Labels and categorization
- Due dates and deadlines
- Comments and attachments
- Task filtering by assignee (project context-aware)

### 🏖️ Leave Management
- Multiple leave types (Sick, Vacation, Unpaid)
- Leave policies per role
- Annual leave allocation with carry-forward support
- Leave request submission and approval workflow
- Balance tracking and reporting
- HR admin overview with pagination
- Leave calendar integration

### 📅 Calendar Integration
- Full calendar view with FullCalendar.js
- Task deadline visualization
- Leave request viewing
- Event creation and management
- Calendar API endpoints for data synchronization

### 📚 Knowledge Base
- Article creation and management
- Publishing workflow (Draft → Published)
- Article categories and tags
- Rich text editor (CKEditor)
- Admin-only creation interface
- Public viewing for published articles
- Notification on article publication

### 🆘 Help Articles
- Separate help article system
- Similar publishing workflow
- CKEditor for rich content
- Admin creation interface
- Article detail views

### 💬 Real-time Chat
- Team-based chat rooms
- WebSocket implementation with Django Channels
- Redis backend for message handling
- Room membership validation
- Chat history storage

### 🔔 Notifications
- In-app notification system
- Broadcast notifications
- User-specific notifications
- Notification linking to resources
- Mark as read functionality
- Real-time notification delivery

### 💰 Financial Management
- Estimate generation and management
- Invoice creation and tracking
- Payment processing integration (Stripe)
- Client-specific financial documents

### 📣 Announcements
- Global and role-based announcements
- Rich text support
- Announcement expiration
- Dashboard integration

### ⏱️ Time Cards (Employee)
- Daily clock-in/clock-out
- Hours tracking
- Weekly/Monthly summaries
- Supervisor approval workflow

### 📝 Personal Productivity
- **Todos**: Personal task list with priority and deadlines
- **Notes**: Personal rich-text notes
- Dashboard widgets for quick access

### 📄 Project Requests (Client Portal)
- Clients can submit project requests
- Attachment support
- Status tracking (Pending, Approved, Declined)
- Admin review interface
- Separate client and admin templates
- Automatic notification on status changes

### 🔍 Audit & Compliance
- Comprehensive audit logging middleware
- Action tracking (Create, Update, Delete, View, Auth)
- User activity monitoring
- IP address and timestamp logging
- Audit trail for compliance

### 🌐 Portal Views
- Dedicated client portal (`base_portal.html`)
- Internal employee portal (`base_custom.html`)
- Dashboard views for employees and clients
- Personalized content based on user type

---

## 🏗️ System Architecture

### Project Structure

```
HR_3/
├── hr_portal/                  # Main project configuration
│   ├── settings.py            # Django settings
│   ├── urls.py                # Root URL configuration
│   ├── wsgi.py                # WSGI application
│   └── asgi.py                # ASGI application (for Channels)
│
├── apps/                       # All Django applications
│   ├── core/                  # Core models (Permission, Role, Organization)
│   ├── accounts/              # User management and authentication
│   ├── employees/             # Employee-specific functionality
│   ├── clients/               # Client management
│   ├── teams/                 # Team management
│   ├── projects/              # Project and task management
│   ├── leaves/                # Leave management system
│   ├── calendar/              # Calendar integration
│   ├── chat/                  # WebSocket chat (legacy)
│   ├── team_chat/             # Team-based chat
│   ├── notifications/         # Notification system
│   ├── knowledge_base/        # Knowledge base articles
│   ├── help_articles/         # Help documentation
│   ├── project_requests/      # Client project request system
│   ├── estimates/             # Estimate generation
│   ├── invoices/              # Invoice management
│   ├── payments/              # Payment processing
│   ├── portal/                # Portal views (client/employee dashboards)
│   └── audit/                 # Audit logging
│
├── templates/                  # Global templates
│   ├── base/                  # Base templates
│   │   ├── base_custom.html  # Internal employee base
│   │   └── base_portal.html  # Client portal base
│   ├── includes/              # Reusable template components
│   └── ...                    # App-specific templates
│
├── media/                      # User-uploaded files
├── avatars/                   # User profile pictures
├── estimates/                 # Generated estimates
├── invoices/                  # Generated invoices
│
├── manage.py                  # Django management script
├── requirements.txt           # Python dependencies
├── .env                       # Environment variables (not in version control)
└── README.md                  # This file
```

### Database Schema Overview

#### Core Models
- **User**: Custom user model with email authentication
- **Permission**: Atomic permission units
- **Role**: Permission aggregation with many-to-many to User
- **Organization**: Single-tenant organization configuration

#### Domain Models
- **Client**: Client organizations
- **Project**: Projects linked to clients with team assignments
- **Task**: Project tasks with assignments and tracking
- **Team**: Internal teams with members
- **LeaveRequest**: Employee leave requests
- **Notification**: In-app notifications
- **Article**: Knowledge base and help articles

### Technology Stack

| Component | Technology |
|-----------|-----------|
| **Backend Framework** | Django 5.1.4 |
| **Database** | PostgreSQL |
| **Real-time** | Django Channels + Redis |
| **Frontend** | Bootstrap 5, CKEditor, FullCalendar.js |
| **Forms** | Crispy Forms with Bootstrap 5 |
| **Authentication** | Django AllAuth |
| **File Storage** | Django File System (Media) |
| **Payment Gateway** | Stripe |
| **PDF Generation** | ReportLab, WeasyPrint, xhtml2pdf |
| **Task Queue** | (Not implemented - ready for Celery) |

---

## 📋 Prerequisites

Before you begin, ensure you have the following installed:

- **Python 3.8+** (Recommended: Python 3.10+)
- **PostgreSQL 12+** (Recommended: PostgreSQL 14+)
- **Redis** (for Channels support)
- **pip** (Python package manager)
- **virtualenv** or **venv** (for virtual environment)
- **Git** (for version control)

### System Dependencies

#### Windows
```powershell
# Install PostgreSQL from: https://www.postgresql.org/download/windows/
# Install Redis from: https://github.com/microsoftarchive/redis/releases
# Or use Memurai (Redis alternative for Windows): https://www.memurai.com/
```

#### Linux (Ubuntu/Debian)
```bash
sudo apt update
sudo apt install python3 python3-pip python3-venv postgresql postgresql-contrib redis-server
```

#### macOS
```bash
brew install python postgresql redis
```

---

## 🚀 Installation

### Step 1: Clone the Repository

```bash
git clone <repository-url>
cd HR_3
```

### Step 2: Create Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/macOS
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

---

## ⚙️ Configuration

### Step 1: Environment Variables

Create a `.env` file in the project root:

```env
# Database Configuration
DB_NAME=hr_portal
DB_USER=postgres
DB_PASSWORD=your_postgres_password
DB_HOST=localhost
DB_PORT=5432

# Django Secret Key (Generate a new one for production)
SECRET_KEY=django-insecure-l@2zak=q4a7_7%xg6l)bxcot)@#(t%_f!18f4)9&*!#i1d*4)b

# Debug Mode (Set to False in production)
DEBUG=True

# Allowed Hosts (Add your domain in production)
ALLOWED_HOSTS=localhost,127.0.0.1

# Redis Configuration (for Channels)
REDIS_HOST=localhost
REDIS_PORT=6379

# Email Configuration (Optional - for notifications)
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your_email@gmail.com
EMAIL_HOST_PASSWORD=your_app_password

# Stripe Configuration (for payments)
STRIPE_PUBLIC_KEY=your_stripe_public_key
STRIPE_SECRET_KEY=your_stripe_secret_key
STRIPE_WEBHOOK_SECRET=your_stripe_webhook_secret
```

### Step 2: Django Settings

The main settings are in `hr_portal/settings.py`. Key configurations:

- **Database**: PostgreSQL configuration from `.env`
- **Installed Apps**: All custom apps are registered
- **Middleware**: Includes custom middleware for audit, client isolation, and active user tracking
- **Authentication**: Custom User model (`accounts.User`)
- **Templates**: Uses global `templates/` directory with app-specific overrides
- **Static & Media**: Configured for development (use WhiteNoise/CDN in production)
- **Channels**: ASGI configuration for WebSocket support

---

## 🗄️ Database Setup

### Step 1: Create PostgreSQL Database

```bash
# Login to PostgreSQL
psql -U postgres

# Create database
CREATE DATABASE hr_portal;

# Create user (if needed)
CREATE USER hr_admin WITH PASSWORD 'your_password';

# Grant privileges
GRANT ALL PRIVILEGES ON DATABASE hr_portal TO hr_admin;

# Exit
\q
```

### Step 2: Run Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### Step 3: Create Superuser

```bash
python manage.py createsuperuser
```

Follow the prompts to create an admin account.

### Step 4: Initialize System Data

The system requires some initial data. You can use the provided scripts:

```bash
# Create organization
python create_db.py

# Grant leave permissions (if applicable)
python grant_leave_perms.py
```

---

## 🤖 Message to AI Agents

If you are an AI agent asked to "RUN THIS PROJECT", please follow these exact steps to ensure a smooth setup:

1.  **Environment Setup**:
    -   Check if `requirements.txt` exists.
    -   Install dependencies: `pip install -r requirements.txt`

2.  **Database & Migration**:
    -   Ensure PostgreSQL is running.
    -   Run migrations: `python manage.py migrate`

3.  **User Creation**:
    -   Create a superuser if one doesn't exist: `python manage.py createsuperuser` (interactive)
    -   Or check if `create_superuser.py` exists and run it (if applicable).

4.  **Running the Server**:
    -   Start the Django server: `python manage.py runserver`
    -   **Important**: This project uses Django Channels. If chat functionality is needed, ensure Redis is running or start it.

5.  **Key File Locations**:
    -   Settings: `hr_portal/settings.py`
    -   URLs: `hr_portal/urls.py`
    -   Apps: `apps/` directory (contains all feature modules)

6.  **Common Issues**:
    -   If you see `TemplateDoesNotExist`, check `templates/` directory and app-specific template folders.
    -   If permission errors occur, ensure the user has the correct Role assigned via Admin panel (`/admin/`).

---

## 🏃 Running the Application

### Development Server

#### Option 1: Standard Django Development Server

```bash
python manage.py runserver
```

Visit: http://127.0.0.1:8000/

#### Option 2: Daphne (for Channels/WebSocket support)

```bash
daphne -b 127.0.0.1 -p 8000 hr_portal.asgi:application
```

### Redis Server (Required for Chat)

Ensure Redis is running:

```bash
# Windows (if using Redis for Windows)
redis-server

# Linux/macOS
redis-server

# Or as a service
sudo systemctl start redis
```

### Access Points

- **Admin Panel**: http://127.0.0.1:8000/admin/
- **Employee Portal**: http://127.0.0.1:8000/
- **Client Portal**: http://127.0.0.1:8000/portal/
- **Knowledge Base**: http://127.0.0.1:8000/knowledge-base/
- **Help Articles**: http://127.0.0.1:8000/help/
- **Calendar**: http://127.0.0.1:8000/calendar/
- **Leaves**: http://127.0.0.1:8000/leaves/

---

## 📦 Application Modules

### 1. **Core App** (`apps.core`)

**Purpose**: Foundation models and utilities

**Key Models**:
- `Permission`: Atomic permission units
- `Role`: Permission aggregation
- `Organization`: Global configuration

**Key Features**:
- RBAC system
- TimeStampedModel base class
- Client isolation middleware
- Active user tracking middleware
- Custom context processors

### 2. **Accounts App** (`apps.accounts`)

**Purpose**: User authentication and management

**Key Models**:
- `User`: Custom user model with email authentication
- `RoleHistory`: Tracks role changes over time

**Key Features**:
- Email-based login
- Custom permission checking (`has_app_permission`)
- Integration with RBAC system
- User profile management

**URLs**:
- `/auth/login/` - User login
- `/auth/logout/` - User logout
- `/auth/register/` - User registration (if enabled)

### 3. **Clients App** (`apps.clients`)

**Purpose**: Client organization management

**Key Models**:
- `Client`: Client organizations with status tracking

**Key Features**:
- Client profiles with contact information
- Status management (Active, Inactive, Archived)
- Client isolation for data security
- Related projects tracking

**URLs**:
- `/clients/` - Client list
- `/clients/<id>/` - Client detail

### 4. **Projects App** (`apps.projects`)

**Purpose**: Project and task management

**Key Models**:
- `Project`: Projects with client relationships
- `Task`: Tasks with assignment and tracking
- `ProjectMember`: Project team members
- `Label`: Task labels/tags
- `TaskComment`: Task discussion threads
- `TaskAttachment`: File attachments to comments
- `ProjectProposal`: Proposal documents
- `RecurringTaskTemplate`: Templates for recurring tasks

**Key Features**:
- Complete project lifecycle management
- Task assignment with role-based filtering
- Progress tracking
- Team assignment
- Comments and attachments
- Proposal workflow

**URLs**:
- `/projects/` - Project list
- `/projects/<id>/` - Project detail
- `/projects/<id>/tasks/` - Task list
- `/projects/<id>/tasks/create/` - Create task

### 5. **Teams App** (`apps.teams`)

**Purpose**: Internal team management

**Key Models**:
- `Team`: Team definitions
- `TeamMember`: Team membership with roles
- `TeamProject`: Team-project allocations

**Key Features**:
- Team creation and management
- Member roles (Lead, Member)
- Team-project allocation
- Team chat integration

**URLs**:
- `/teams/` - Team list
- `/teams/<id>/` - Team detail
- `/teams/<id>/members/` - Team members

### 6. **Leaves App** (`apps.leaves`)

**Purpose**: Leave management system

**Key Models**:
- `LeaveType`: Types of leave (Sick, Vacation, etc.)
- `LeavePolicy`: Annual quotas per role
- `UserLeaveAllocation`: Per-user, per-year allocations
- `LeaveRequest`: Leave request submissions

**Key Features**:
- Leave policy management
- Automatic allocation calculation
- Carry-forward support
- Approval workflow
- Balance tracking
- HR admin overview

**URLs**:
- `/leaves/` - My leaves
- `/leaves/request/` - Submit leave request
- `/leaves/admin/` - HR admin view (requires permissions)
- `/leaves/admin/overview/` - HR leave overview with pagination

### 7. **Calendar App** (`apps.calendar`)

**Purpose**: Calendar view integration

**Key Features**:
- FullCalendar.js integration
- Task deadline visualization
- Leave request viewing
- Event creation
- API endpoints for calendar data

**URLs**:
- `/calendar/` - Calendar view
- `/calendar/api/events/` - API: Get calendar events
- `/calendar/api/create-event/` - API: Create event

### 8. **Notifications App** (`apps.notifications`)

**Purpose**: In-app notification system

**Key Models**:
- `Notification`: User notifications with read status

**Key Features**:
- Broadcast notifications (to all users)
- User-specific notifications
- Notification linking to resources
- Mark as read functionality
- Automatic cleanup

**Helper Functions**:
- `create_notification(user, message, link)`: Create user notification
- `create_broadcast_notification(message, link)`: Broadcast to all active users

**URLs**:
- `/notifications/` - Notification list
- `/notifications/mark-read/<id>/` - Mark notification as read

### 9. **Knowledge Base App** (`apps.knowledge_base`)

**Purpose**: Knowledge article management

**Key Models**:
- `Article`: Knowledge base articles with publishing workflow

**Key Features**:
- Article creation (admin only)
- CKEditor for rich content
- Publishing workflow (Draft → Published)
- Notification on publish
- Public article viewing

**URLs**:
- `/knowledge-base/` - Article list (published articles)
- `/knowledge-base/article/<id>/` - Article detail
- `/knowledge-base/create/` - Create article (admin only)

### 10. **Help Articles App** (`apps.help_articles`)

**Purpose**: Help documentation system

**Key Models**:
- `HelpArticle`: Help articles with publishing workflow

**Key Features**:
- Similar to knowledge base
- Admin-only creation
- Publishing workflow
- Notification on publish

**URLs**:
- `/help/` - Help article list
- `/help/article/<id>/` - Article detail
- `/help/create/` - Create help article (admin only)

### 11. **Portal App** (`apps.portal`)

**Purpose**: Client portal and dashboards

**Key Features**:
- Client dashboard
- Employee dashboard
- Project detail views
- Portal-specific navigation

**URLs**:
- `/portal/` - Portal home (redirects based on user type)
- `/portal/dashboard/` - Employee dashboard
- `/portal/requests/` - Client project requests

### 12. **Project Requests App** (`apps.project_requests`)

**Purpose**: Client project request submission

**Key Models**:
- `ProjectRequest`: Client submissions with status tracking

**Key Features**:
- Client request submission
- Admin review interface
- Attachment support
- Status tracking (Pending, Approved, Declined)
- Separate templates for clients and admins
- Automatic notifications

**URLs**:
- `/portal/requests/` - Client: Submit and view requests
- `/portal/requests/<id>/` - Client: View request detail
- `/admin/requests/` - Admin: Review requests
- `/admin/requests/<id>/` - Admin: Request detail with actions

### 13. **Team Chat App** (`apps.team_chat`)

**Purpose**: Team-based real-time chat

**Key Features**:
- WebSocket-based chat
- Team room validation
- Chat history
- Redis backend

**URLs**:
- `/team-chat/<team_id>/` - Team chat room

### 14. **Estimates, Invoices, Payments Apps**

**Purpose**: Financial document management

**Key Features**:
- Estimate generation
- Invoice creation
- Payment processing (Stripe)
- PDF generation

### 15. **Audit App** (`apps.audit`)
**Purpose**: Audit logging and compliance

**Key Models**:
- `AuditLog`: Complete action audit trail

**Key Features**:
- Automatic logging via middleware
- Action types (Create, Update, Delete, View, Auth)
- IP and timestamp tracking
- User activity monitoring

### 16. **Announcements App** (`apps.announcements`)

**Purpose**: System-wide announcements

**Key Features**:
- Role-targeted announcements
- Rich text content
- Expiration management
- Dashboard integration

**URLs**:
- `/announcements/` - List view
- `/announcements/<id>/` - Detail view

### 17. **Timecards App** (`apps.timecards`)

**Purpose**: Employee time tracking

**Key Features**:
- Clock-in/Clock-out
- Daily status tracking
- Supervisor review

**URLs**:
- `/timecards/` - Timecard processing

### 18. **Personal Apps** (`apps.personal_todos`, `apps.personal_notes`)

**Purpose**: Individual productivity tools

**Key Features**:
- Private todo list
- Private notes
- Dashboard widgets

**URLs**:
- `/personal-todos/`
- `/personal-notes/`

### 19. **Verification Scripts**

Extensive suite of verification scripts available in the root directory to test various subsystems (e.g., `verify_announcements.py`, `verify_timecards.py`).

---

## 🔐 User Roles & Permissions

### Default System Roles

1. **Admin (System Role)**
   - Full system access
   - User management
   - Role and permission management
   - All CRUD operations

2. **Employee (System Role)**
   - Internal employee access
   - Leave request submission
   - Task viewing and updating
   - Team membership

3. **Client (System Role)**
   - Client portal access
   - Project request submission
   - View assigned projects
   - Limited task viewing

### Permission System

Permissions follow the format: `module.action`

Examples:
- `user.create`
- `user.view`
- `user.update`
- `user.delete`
- `project.view`
- `project.create`
- `project.view_budget`
- `leave.request`
- `leave.approve`
- `task.create`
- `task.update`

### Checking Permissions

In views:
```python
if request.user.has_app_permission('project.view_budget'):
    # Show budget information
```

In templates:
```django
{% if user.has_app_permission('leave.approve' %}
    <!-- Show approval buttons -->
{% endif %}
```

### Role Assignment

Roles are assigned via the admin panel or programmatically:

```python
from apps.core.models import Role
from apps.accounts.models import User

user = User.objects.get(email='user@example.com')
employee_role = Role.objects.get(name='Employee')
user.roles.add(employee_role)
```

---

## 🔄 Workflows

### 1. Leave Request Workflow

```mermaid
graph TD
    A[Employee Submits Leave Request] --> B{Leave Balance Check}
    B -->|Sufficient Balance| C[Request Created - Status: PENDING]
    B -->|Insufficient Balance| D[Error: Insufficient Leave Balance]
    C --> E[Notification Sent to Admin/Supervisor]
    E --> F{Admin Reviews}
    F -->|Approve| G[Status: APPROVED]
    F -->|Reject| H[Status: REJECTED]
    G --> I[Notification Sent to Employee]
    H --> I
    I --> J[Employee Notified of Decision]
```

**Steps**:
1. Employee navigates to `/leaves/request/`
2. Fills out the form (leave type, dates, reason)
3. System validates balance using `LeaveBalanceService`
4. Request is created with `PENDING` status
5. Admin/Supervisor receives notification
6. Admin reviews at `/leaves/admin/`
7. Admin approves or rejects
8. Employee receives notification
9. Leave balance is updated (if approved)

### 2. Project Request Workflow (Client)

```mermaid
graph TD
    A[Client Submits Project Request] --> B[Request Created - Status: PENDING]
    B --> C[Admin Receives Notification]
    C --> D{Admin Reviews Request}
    D -->|Approve| E[Status: APPROVED]
    D -->|Decline| F[Status: DECLINED]
    E --> G[Create Project from Request]
    F --> H[Add Decline Reason]
    G --> I[Client Receives Notification]
    H --> I
```

**Steps**:
1. Client logs in to portal
2. Navigates to `/portal/requests/`
3. Submits project request with details and attachments
4. Request created with `PENDING` status
5. Admin receives in-app notification
6. Admin reviews at `/admin/requests/<id>/`
7. Admin approves or declines with reason
8. Client receives notification
9. If approved, admin can create project from the request

### 3. Knowledge Article Publishing Workflow

```mermaid
graph TD
    A[Admin Creates Article] --> B[Article Saved as DRAFT]
    B --> C{Admin Previews}
    C -->|Needs Changes| B
    C -->|Ready to Publish| D[Admin Clicks Publish]
    D --> E[Status Changed to PUBLISHED]
    E --> F[Broadcast Notification Sent]
    F --> G[Article Visible to All Users]
```

**Steps**:
1. Admin navigates to `/knowledge-base/create/`
2. Fills out article form (title, content using CKEditor)
3. Saves article as `DRAFT`
4. Reviews article at `/knowledge-base/article/<id>/`
5. When ready, clicks "Publish"
6. System changes status to `PUBLISHED`
7. Broadcast notification sent to all users via signals
8. Article appears in public knowledge base

### 4. Task Assignment Workflow

```mermaid
graph TD
    A[Admin/Team Lead Creates Task] --> B{Select Assignee}
    B --> C[Filter Assignees Based on Project Context]
    C --> D[Assignee Selected from Filtered List]
    D --> E[Task Created]
    E --> F[Assignee Receives Notification]
    F --> G[Task Appears in Assignee's Task List]
    G --> H{Assignee Works on Task}
    H --> I[Update Status & Add Comments]
    I --> J{Task Complete?}
    J -->|No| H
    J -->|Yes| K[Mark as DONE]
    K --> L[Project Progress Updated]
```

**Steps**:
1. Admin or Team Lead navigates to project detail
2. Clicks "Create Task"
3. Fills out task form (title, description, priority, assignee)
4. Assignee dropdown is filtered based on:
   - Client members (if project client is set)
   - Team members (if project has assigned team)
5. Task created with status `TODO`
6. Assignee receives notification (optional)
7. Assignee updates task status and adds comments
8. When complete, marks task as `DONE`
9. Project progress percentage updates automatically

### 5. Role & Permission Assignment Workflow

**Initial Setup**:
```bash
# 1. Run permission setup script
python setup_permissions.py

# 2. Create roles in admin panel or via script
# 3. Assign permissions to roles
# 4. Assign roles to users
```

**Granting Permissions**:
1. Admin accesses Django admin at `/admin/`
2. Navigates to `Core > Roles`
3. Selects a role (e.g., "Project Manager")
4. Adds required permissions from available list
5. Saves role
6. Assigns role to users via `Core > Users > <user> > Roles`

---

## 📡 API Documentation

### Calendar API

#### Get Events
```http
GET /calendar/api/events/
```

**Query Parameters**:
- `start` (ISO date): Start date for event range
- `end` (ISO date): End date for event range

**Response**:
```json
[
  {
    "id": "task-123",
    "title": "Complete Project Proposal",
    "start": "2024-01-15T10:00:00",
    "end": "2024-01-15T12:00:00",
    "url": "/projects/5/tasks/123/",
    "color": "#ff5722"
  },
  {
    "id": "leave-45",
    "title": "John Doe - Vacation Leave",
    "start": "2024-01-20",
    "end": "2024-01-25",
    "color": "#4caf50"
  }
]
```

#### Create Event
```http
POST /calendar/api/create-event/
Content-Type: application/json
```

**Request Body**:
```json
{
  "title": "Team Meeting",
  "start": "2024-01-16T14:00:00",
  "end": "2024-01-16T15:00:00",
  "description": "Weekly sync meeting"
}
```

**Response**:
```json
{
  "success": true,
  "event_id": 456
}
```

### Notifications API

(Currently uses Django views, API endpoints can be added for mobile/SPA)

---

## 🧪 Testing

### Running Tests

```bash
# Run all tests
python manage.py test

# Run tests for specific app
python manage.py test apps.leaves

# Run with coverage
pip install coverage
coverage run --source='.' manage.py test
coverage report
coverage html  # Generates HTML report in htmlcov/
```

### Verification Scripts

The project includes several verification scripts for testing functionality:

```bash
# Verify leave request functionality
python verify_leave_requests.py

# Verify project team allocation
python verify_project_team_allocation.py

# Verify calendar integration
python verify_calendar.py

# Verify knowledge base
python verify_knowledge_base.py

# Check role and permissions
python check_role_perms.py

# Debug specific features
python debug_permissions.py
python debug_task_assignee.py
```

---

## 🚢 Deployment

### Production Checklist

- [ ] Set `DEBUG = False` in settings
- [ ] Update `SECRET_KEY` to a secure, unique value
- [ ] Configure `ALLOWED_HOSTS` with your domain
- [ ] Set up proper database backups
- [ ] Configure email backend for notifications
- [ ] Set up SSL/TLS certificates (HTTPS)
- [ ] Configure static file serving (WhiteNoise, CDN, or web server)
- [ ] Set up proper logging
- [ ] Configure Celery for background tasks (optional)
- [ ] Set up monitoring (Sentry, New Relic, etc.)
- [ ] Configure firewall and security groups
- [ ] Set environment variables securely (not in code)

### Deployment Options

#### Option 1: Traditional Server (Gunicorn + Nginx)

**Install Gunicorn**:
```bash
pip install gunicorn
```

**Run Gunicorn**:
```bash
gunicorn hr_portal.wsgi:application --bind 0.0.0.0:8000 --workers 4
```

**Nginx Configuration** (`/etc/nginx/sites-available/hr_portal`):
```nginx
server {
    listen 80;
    server_name your-domain.com;

    location /static/ {
        alias /path/to/HR_3/staticfiles/;
    }

    location /media/ {
        alias /path/to/HR_3/media/;
    }

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

**For WebSocket support (Daphne)**:
```nginx
server {
    # ... other config ...

    location /ws/ {
        proxy_pass http://127.0.0.1:8001;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
}
```

Run Daphne separately:
```bash
daphne -b 127.0.0.1 -p 8001 hr_portal.asgi:application
```

#### Option 2: Docker

Create `Dockerfile`:
```dockerfile
FROM python:3.10
ENV PYTHONUNBUFFERED=1
WORKDIR /code
COPY requirements.txt /code/
RUN pip install -r requirements.txt
COPY . /code/
CMD ["gunicorn", "hr_portal.wsgi:application", "--bind", "0.0.0.0:8000"]
```

Create `docker-compose.yml`:
```yaml
version: '3.8'
services:
  db:
    image: postgres:14
    environment:
      POSTGRES_DB: hr_portal
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: ${DB_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data

  redis:
    image: redis:7-alpine

  web:
    build: .
    command: gunicorn hr_portal.wsgi:application --bind 0.0.0.0:8000
    volumes:
      - .:/code
    ports:
      - "8000:8000"
    depends_on:
      - db
      - redis
    env_file:
      - .env

volumes:
  postgres_data:
```

Run:
```bash
docker-compose up -d
```

#### Option 3: Platform as a Service (Heroku, Railway, etc.)

Follow platform-specific documentation for Django deployment.

### Database Migrations in Production

```bash
# Always backup database before migrations
pg_dump hr_portal > backup_$(date +%Y%m%d).sql

# Run migrations
python manage.py migrate

# Collect static files
python manage.py collectstatic --noinput
```

---

## 🔧 Troubleshooting

### Common Issues

#### 1. Database Connection Error

**Error**: `django.db.utils.OperationalError: could not connect to server`

**Solution**:
- Verify PostgreSQL is running: `pg_ctl status` or `sudo systemctl status postgresql`
- Check database credentials in `.env`
- Ensure database exists: `psql -U postgres -l`
- Check `DB_HOST` and `DB_PORT` in `.env`

#### 2. Redis Connection Error (Chat not working)

**Error**: `redis.exceptions.ConnectionError`

**Solution**:
- Verify Redis is running: `redis-cli ping` (should return `PONG`)
- Windows: Start Redis service or run `redis-server.exe`
- Linux: `sudo systemctl start redis`
- Check Redis host/port in settings

#### 3. Template Does Not Exist

**Error**: `TemplateDoesNotExist at /some/url/`

**Solution**:
- Verify template exists in correct location
- Check `DIRS` in `TEMPLATES` setting
- Ensure `APP_DIRS = True` in settings
- Clear template cache: Delete `__pycache__` folders

#### 4. Permission Denied Errors

**Error**: User cannot access certain pages

**Solution**:
- Run permission setup: `python setup_permissions.py`
- Verify user has correct role: Check Django admin `Core > Users > <user> > Roles`
- Check permission requirements in view code
- Grant specific permission via admin panel

#### 5. Static Files Not Loading

**Error**: 404 errors for CSS/JS files

**Solution**:
- Development: Ensure `DEBUG = True`
- Production:
  ```bash
  python manage.py collectstatic
  ```
- Check `STATIC_URL` and `STATIC_ROOT` in settings
- Configure web server to serve static files

#### 6. Migration Conflicts

**Error**: `Conflicting migrations detected`

**Solution**:
```bash
# Identify conflicts
python manage.py makemigrations --check

# Merge migrations
python manage.py makemigrations --merge

# Apply
python manage.py migrate
```

#### 7. Leave Allocation Not Showing

**Error**: User has no leave allocation

**Solution**:
```bash
# Run leave allocation command (create this if needed)
python manage.py allocate_leaves --year 2024

# Or create manually via admin panel:
# Core > User Leave Allocations > Add
```

#### 8. Task Assignee Dropdown Shows All Users

**Issue**: Not filtering based on project context

**Solution**:
- Verify `TaskForm.__init__` method receives `instance`
- Check project has associated client or team
- Debug with: `python debug_task_assignee.py`

---

## 🔍 Debugging Tips

### Enable Debug Toolbar (Optional)

```bash
pip install django-debug-toolbar
```

Add to `INSTALLED_APPS`:
```python
INSTALLED_APPS = [
    # ...
    'debug_toolbar',
]
```

Add to `MIDDLEWARE`:
```python
MIDDLEWARE = [
    'debug_toolbar.middleware.DebugToolbarMiddleware',
    # ...
]
```

Configure:
```python
INTERNAL_IPS = ['127.0.0.1']
```

### Logging Configuration

Add to `settings.py`:
```python
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'file': {
            'level': 'DEBUG',
            'class': 'logging.FileHandler',
            'filename': BASE_DIR / 'debug.log',
        },
        'console': {
            'class': 'logging.StreamHandler',
        },
    },
    'loggers': {
        'django': {
            'handlers': ['file', 'console'],
            'level': 'INFO',
        },
        'apps': {
            'handlers': ['file', 'console'],
            'level': 'DEBUG',
        },
    },
}
```

### Database Query Debugging

In views:
```python
from django.db import connection

# After queries
print(connection.queries)
```

### Check Permissions Programmatically

```python
from apps.accounts.models import User

user = User.objects.get(email='user@example.com')
print("Roles:", user.roles.all())
print("Has 'leave.approve':", user.has_app_permission('leave.approve'))
```

---

## 📚 Additional Resources

### Documentation
- [Django Documentation](https://docs.djangoproject.com/en/5.1/)
- [Django Channels](https://channels.readthedocs.io/)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [Bootstrap 5 Documentation](https://getbootstrap.com/docs/5.0/)
- [FullCalendar Documentation](https://fullcalendar.io/docs)

### Useful Commands

```bash
# Create new Django app
python manage.py startapp app_name

# Make migrations
python manage.py makemigrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Shell (interactive Python with Django)
python manage.py shell

# Database shell
python manage.py dbshell

# Check for issues
python manage.py check

# Show all available commands
python manage.py help
```

---

## 🤝 Contributing

### Development Workflow

1. **Fork the repository**
2. **Create a feature branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```
3. **Make your changes**
4. **Write tests**
5. **Run tests**
   ```bash
   python manage.py test
   ```
6. **Commit your changes**
   ```bash
   git commit -m "Add: Description of your feature"
   ```
7. **Push to your fork**
   ```bash
   git push origin feature/your-feature-name
   ```
8. **Create a Pull Request**

### Code Style

- Follow [PEP 8](https://www.python.org/dev/peps/pep-0008/) for Python code
- Use meaningful variable and function names
- Add docstrings to classes and functions
- Keep functions small and focused
- Write tests for new features

### Commit Message Format

```
Type: Brief description

Detailed explanation (if needed)

Fixes #issue_number
```

**Types**: `Add`, `Update`, `Fix`, `Remove`, `Refactor`, `Docs`, `Test`

---

## 📄 License

This project is licensed under the MIT License.

---

## 📞 Support

For issues, questions, or contributions:

- **Issue Tracker**: GitHub Issues
- **Email**: support@yourcompany.com
- **Documentation**: See `/docs` folder (if available)

---

## 🙏 Acknowledgments

- Django team for the excellent framework
- Bootstrap team for the UI framework
- FullCalendar for the calendar integration
- All open-source contributors

---

**Last Updated**: December 31, 2025  
**Version**: 1.0.0  
**Maintained By**: Your Organization
