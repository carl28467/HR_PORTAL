from django.views.generic import ListView, DetailView, CreateView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.urls import reverse_lazy
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.shortcuts import get_object_or_404
from django.views.decorators.csrf import csrf_exempt
import json
from .services import KnowledgeBaseService
from .models import KnowledgeCategory, KnowledgeArticle
from .forms import KnowledgeArticleForm

@require_POST
def article_feedback(request, pk):
    try:
        data = json.loads(request.body)
        vote = data.get('vote')
        article = get_object_or_404(KnowledgeArticle, pk=pk)
        
        if vote == 'yes':
            article.helpful_votes += 1
            article.save()
            return JsonResponse({'status': 'success', 'message': 'Thank you for your feedback!'})
        elif vote == 'no':
            article.unhelpful_votes += 1
            article.save()
            return JsonResponse({'status': 'success', 'message': 'Thank you for your feedback!'})
        else:
            return JsonResponse({'status': 'error', 'message': 'Invalid vote'}, status=400)
    except json.JSONDecodeError:
        return JsonResponse({'status': 'error', 'message': 'Invalid JSON'}, status=400)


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
         user = self.request.user
         if user.is_superuser or user.is_staff or getattr(user, 'employee_id', None):
             return KnowledgeBaseService.get_public_articles()
         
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
