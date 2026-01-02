from django.urls import path
from . import views

app_name = 'knowledge_base'

urlpatterns = [
    path('', views.KnowledgeBaseHome.as_view(), name='home'),
    path('article/<int:pk>/', views.ArticleDetail.as_view(), name='article_detail'),
    path('article/<int:pk>/feedback/', views.article_feedback, name='article_feedback'),
    path('create/', views.ArticleCreate.as_view(), name='article_create'),
]
