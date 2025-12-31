from django.urls import path
from . import views

app_name = 'timecards'

urlpatterns = [
    path('clock-in/', views.ClockInView.as_view(), name='clock_in'),
    path('clock-out/', views.ClockOutView.as_view(), name='clock_out'),
    path('my-timecards/', views.MyTimeCardsListView.as_view(), name='my_list'),
    path('team-timecards/', views.TeamTimeCardsListView.as_view(), name='team_list'),
    path('submit/<int:pk>/', views.SubmitTimeCardView.as_view(), name='submit'),
    path('approve/<int:pk>/', views.ApproveTimeCardView.as_view(), name='approve'),
    path('reject/<int:pk>/', views.RejectTimeCardView.as_view(), name='reject'),
]
