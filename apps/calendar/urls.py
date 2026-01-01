from django.urls import path
from .views import CalendarView, CalendarEventsApiView, CalendarEventDetailApiView

app_name = 'calendar'

urlpatterns = [
    path('full/', CalendarView.as_view(), name='full_calendar'),
    path('api/events/', CalendarEventsApiView.as_view(), name='events_api'),
    path('api/events/<int:event_id>/', CalendarEventDetailApiView.as_view(), name='event_detail_api'),
]
