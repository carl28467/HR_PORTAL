"""
URL configuration for hr_portal project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/requests/", include("apps.project_requests.urls_admin")),
    path("admin/", admin.site.urls),
    path("auth/", include("apps.accounts.urls")),
    path("", include("apps.core.urls")),
    path("clients/", include("apps.clients.urls")),
    path("teams/", include("apps.teams.urls")),
    path("team-chat/", include("apps.team_chat.urls")),
    path("projects/", include("apps.projects.urls")),
    path("estimates/", include("apps.estimates.urls")),
    path("invoices/", include("apps.invoices.urls")),
    path("payments/", include("apps.payments.urls")),
    path("portal/", include("apps.portal.urls")),
    path("notifications/", include("apps.notifications.urls")),
    path("leaves/", include("apps.leaves.urls")),
    path("calendar/", include("apps.calendar.urls")),
    path("chat/", include("apps.chat.urls")),
    path("portal/requests/", include("apps.project_requests.urls")),
    path("knowledge-base/", include("apps.knowledge_base.urls")),
    path("help/", include("apps.help_articles.urls")),
    path("announcements/", include("apps.announcements.urls", namespace="announcements")),
    path("personal-todos/", include("apps.personal_todos.urls", namespace="personal_todos")),
    path("personal-notes/", include("apps.personal_notes.urls", namespace="personal_notes")),
    path("timecards/", include("apps.timecards.urls", namespace="timecards")),


]

from django.conf import settings
from django.conf.urls.static import static

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
 
