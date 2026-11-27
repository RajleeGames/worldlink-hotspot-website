from django.urls import path
from . import views
urlpatterns=[path('',views.home,name='home'),path('platform/',views.content_page,{'slug':'platform'},name='platform'),path('features/',views.content_page,{'slug':'features'},name='features'),path('how-it-works/',views.content_page,{'slug':'how-it-works'},name='how'),path('solutions/',views.content_page,{'slug':'solutions'},name='solutions'),path('hardware/',views.hardware,name='hardware'),path('payments/',views.content_page,{'slug':'payments'},name='payments'),path('pricing/',views.pricing,name='pricing'),path('demo/',views.demo,name='demo'),path('about/',views.content_page,{'slug':'about'},name='about'),path('blog/',views.blog,name='blog'),path('blog/<slug:slug>/',views.article,name='article'),path('help/',views.help_center,name='help'),path('contact/',views.contact,name='contact'),path('register/',views.register,name='register'),path('privacy/',views.content_page,{'slug':'privacy'},name='privacy'),path('terms/',views.content_page,{'slug':'terms'},name='terms')]

urlpatterns += [path("features/<slug:slug>/",views.detail,{"group":"features"},name="feature_detail"),path("solutions/<slug:slug>/",views.detail,{"group":"solutions"},name="solution_detail"),path("hardware/<int:pk>/",views.hardware_detail,name="hardware_detail")]

urlpatterns += [path('subscribe/',views.subscribe,name='subscribe')]

from .metrics import metric_event
urlpatterns += [path('metrics/event/',metric_event,name='metric_event')]
