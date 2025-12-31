from django.urls import path
from .views import CalendarView, CalendarEventsApiView

app_name = 'calendar'

urlpatterns = [
    path('full/', CalendarView.as_view(), name='full_calendar'),
    path('api/events/', CalendarEventsApiView.as_view(), name='events_api'),
]
