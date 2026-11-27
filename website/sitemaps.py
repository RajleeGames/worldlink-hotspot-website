from django.contrib.sitemaps import Sitemap
from django.urls import reverse
from .models import Article, Hardware
from .seo import PUBLIC_PAGES, language_path


def bilingual(items):
    return [(item, language) for item in items for language in ('en', 'sw')]


class PagesSitemap(Sitemap):
    changefreq = 'weekly'
    def items(self):
        return bilingual(PUBLIC_PAGES)
    def location(self, item):
        return language_path(reverse(item[0]), item[1])


class ArticlesSitemap(Sitemap):
    def items(self):
        return bilingual(Article.objects.filter(is_published=True))
    def location(self, item):
        return language_path(reverse('article', args=[item[0].slug]), item[1])
    def lastmod(self, item):
        return item[0].updated_at


class HardwareSitemap(Sitemap):
    def items(self):
        return bilingual(Hardware.objects.filter(is_published=True))
    def location(self, item):
        return language_path(reverse('hardware_detail', args=[item[0].pk]), item[1])


class DetailsSitemap(Sitemap):
    def items(self):
        from .details import DETAILS
        return bilingual([(group, item[0]) for group, items in DETAILS.items() for item in items])
    def location(self, item):
        (group, slug), language = item
        return language_path(reverse('feature_detail' if group == 'features' else 'solution_detail',
                                     args=[slug]), language)
