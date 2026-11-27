from django.contrib import admin
from django.urls import include, path
from django.contrib.sitemaps.views import sitemap
from website.sitemaps import PagesSitemap, ArticlesSitemap, HardwareSitemap, DetailsSitemap
from website import views
admin.site.site_header = 'WorldLink Hotspot Cloud | Website CMS'
admin.site.site_title = 'WorldLink CMS'
admin.site.index_title = 'Website administration'
urlpatterns = [path('admin/', admin.site.urls),path('robots.txt', views.robots),path('sitemap.xml', sitemap, {'sitemaps':{'pages':PagesSitemap,'articles':ArticlesSitemap,'hardware':HardwareSitemap,'details':DetailsSitemap}}),path('', include('website.urls'))]

from django.conf import settings
from django.conf.urls.static import static
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
