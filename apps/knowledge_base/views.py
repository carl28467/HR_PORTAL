from django.views.generic import ListView, DetailView, CreateView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.urls import reverse_lazy
from .services import KnowledgeBaseService
from .models import KnowledgeCategory, KnowledgeArticle
from .forms import KnowledgeArticleForm

class KnowledgeBaseHome(LoginRequiredMixin, ListView):
    template_name = 'knowledge_base/home.html'
    context_object_name = 'categories'

    def get_queryset(self):
        return KnowledgeCategory.objects.filter(is_public=True).prefetch_related('articles')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        if user.is_superuser or user.is_staff or getattr(user, 'employee_id', None):
            context['base_template'] = 'base/base_custom.html'
        else:
            context['base_template'] = 'base/base_portal.html'
        return context

class ArticleDetail(LoginRequiredMixin, DetailView):
    model = KnowledgeArticle
    template_name = 'knowledge_base/article_detail.html'
    context_object_name = 'article'

    def get_queryset(self):
         # Internal users should be able to see it too if they click it
         # But the service restricts to 'visible_to_clients'. 
         # We might relax this for internal users later, but for now kept same.
         return KnowledgeBaseService.get_articles_for_client(self.request.user)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        if user.is_superuser or user.is_staff or getattr(user, 'employee_id', None):
            context['base_template'] = 'base/base_custom.html'
        else:
            context['base_template'] = 'base/base_portal.html'
        return context

class ArticleCreate(UserPassesTestMixin, CreateView):
    model = KnowledgeArticle
    form_class = KnowledgeArticleForm
    template_name = 'knowledge_base/article_form.html'
    success_url = reverse_lazy('knowledge_base:home')

    def test_func(self):
        return self.request.user.is_superuser or self.request.user.is_staff
