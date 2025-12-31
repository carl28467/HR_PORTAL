from django.urls import path
from . import views

app_name = 'announcements'

urlpatterns = [
    path('list/', views.AnnouncementListView.as_view(), name='list'),
    path('create/', views.AnnouncementCreateView.as_view(), name='create'),
    path('<int:pk>/', views.AnnouncementDetailView.as_view(), name='detail'),
    path('publish/<int:pk>/', views.AnnouncementPublishView.as_view(), name='publish'),
]
