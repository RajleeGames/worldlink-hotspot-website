from django.contrib.sitemaps import Sitemap
from django.urls import reverse
from .models import Article
class PagesSitemap(Sitemap):
    changefreq='weekly'
    def items(self): return ['home','platform','features','how','solutions','hardware','payments','pricing','demo','about','blog','help','contact','privacy','terms']
    def location(self,item): return reverse(item)
class ArticlesSitemap(Sitemap):
    def items(self): return Article.objects.filter(is_published=True)
    def location(self,item): return reverse('article',args=[item.slug])
    def lastmod(self,item): return item.updated_at

class HardwareSitemap(Sitemap):
    def items(self):
        from .models import Hardware
        return Hardware.objects.filter(is_published=True)
    def location(self,item): return reverse('hardware_detail',args=[item.pk])

class DetailsSitemap(Sitemap):
    def items(self):
        from .details import DETAILS
        return [(group, item[0]) for group, items in DETAILS.items() for item in items]
    def location(self,item): return reverse('feature_detail' if item[0]=='features' else 'solution_detail',args=[item[1]])
