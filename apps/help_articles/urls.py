from django.urls import path
from . import views

app_name = 'help_articles'

urlpatterns = [
    path('', views.HelpHome.as_view(), name='home'),
    path('article/<int:pk>/', views.HelpArticleDetail.as_view(), name='article_detail'),
    path('create/', views.HelpArticleCreate.as_view(), name='article_create'),
]
