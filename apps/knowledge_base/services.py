from .models import KnowledgeArticle

class KnowledgeBaseService:
    @staticmethod
    def get_public_articles():
        # Returns published articles in public categories
        return KnowledgeArticle.objects.filter(
            status='PUBLISHED',
            category__is_public=True
        ).select_related('category')

    @staticmethod
    def get_articles_for_client(user):
        # Returns processed articles for clients (published, visible to clients, in public categories)
        # Assuming only Client users (or authorized) should call this.
        return KnowledgeArticle.objects.filter(
            status='PUBLISHED',
            visible_to_clients=True,
            category__is_public=True
        ).select_related('category')
