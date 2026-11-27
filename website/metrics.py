import logging
from django.db import DatabaseError
from django.db.models import F
from django.http import HttpResponse
from django.utils import timezone
from django.views.decorators.http import require_POST
from .models import DailyMetric, SiteSettings

logger=logging.getLogger(__name__)
PAGES=frozenset('home platform features how solutions hardware payments pricing demo about blog article help contact register privacy terms feature_detail solution_detail hardware_detail'.split())
EVENTS=frozenset(('register','whatsapp','store'))

def enabled(): return SiteSettings.objects.filter(analytics_enabled=True).exists()

def record(event,page):
    try:
        row,_=DailyMetric.objects.get_or_create(day=timezone.localdate(),event=event,page=page)
        DailyMetric.objects.filter(pk=row.pk).update(count=F('count')+1)
    except DatabaseError:
        logger.warning('Website aggregate metric could not be recorded.')

class MetricsMiddleware:
    def __init__(self,get_response): self.get_response=get_response
    def __call__(self,request):
        response=self.get_response(request)
        match=getattr(request,'resolver_match',None)
        if request.method=='GET' and response.status_code==200 and match and match.url_name in PAGES and response.get('Content-Type','').startswith('text/html'):
            try:
                if enabled(): record('view',match.url_name)
            except DatabaseError: logger.warning('Website metrics settings unavailable.')
        return response

@require_POST
def metric_event(request):
    event=request.POST.get('event',''); page=request.POST.get('page','')
    if event not in EVENTS or page not in PAGES: return HttpResponse(status=400)
    if enabled(): record(event,page)
    return HttpResponse(status=204)
