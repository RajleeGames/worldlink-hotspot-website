from django.conf import settings
from django.contrib import messages
from django.http import HttpResponse, Http404
from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Q
from datetime import timedelta
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_http_methods, require_safe
from .models import Article, FAQ, Plan, Hardware, Inquiry
from .forms import InquiryForm
from .content import PAGES, FAQ_DEFAULTS
from .details import entries
from .cms import localized_page, text_overrides
from .notifications import queue_inquiry, queue_newsletter, reference
from django.db import transaction

def lang(request):
    selected=request.GET.get('lang')
    return selected if selected in ('en','sw') else ('sw' if request.session.get('language')=='sw' else 'en')
def home(request): return render(request,'website/home.html',{'page':'home'})
def content_page(request,slug):
    data=localized_page(slug,lang(request),text_overrides(request))
    template_name = 'website/legal.html' if slug in ('privacy','terms') else 'website/about.html' if slug == 'about' else 'website/how.html' if slug == 'how-it-works' else 'website/payments.html' if slug == 'payments' else 'website/platform.html' if slug == 'platform' else 'website/content.html'
    return render(request,template_name,{'page':slug,'data':data,'page_title':data['title'],'detail_entries':entries(slug,lang(request),text_overrides(request))})
def hardware(request): return render(request,'website/hardware.html',{'page':'hardware','page_title':'Hardware','devices':Hardware.objects.filter(is_published=True)})
def pricing(request): return render(request,'website/pricing.html',{'page':'pricing','page_title':'Pricing','plans':Plan.objects.filter(is_published=True, name='Business Starter')[:1]})
def demo(request): return render(request,'website/demo.html',{'page':'demo','page_title':'Product demo'})
def blog(request):
    q=request.GET.get('q','').strip()[:100]
    articles=Article.objects.filter(is_published=True)
    if q: articles=articles.filter(Q(title_en__icontains=q)|Q(title_sw__icontains=q)|Q(summary_en__icontains=q)|Q(summary_sw__icontains=q))
    return render(request,'website/blog.html',{'page':'blog','page_title':'Journal','articles':articles,'q':q})
def article(request,slug):
    obj=get_object_or_404(Article,is_published=True,slug=slug)
    return render(request,'website/article.html',{'page':'blog','page_title':getattr(obj,'title_'+lang(request)) or obj.title_en,'article':obj})
def help_center(request):
    q=request.GET.get('q','').strip()[:100]
    faqs=list(FAQ.objects.filter(is_published=True))
    language=lang(request)
    entries=[(getattr(f,'question_'+language) or f.question_en,getattr(f,'answer_'+language) or f.answer_en) for f in faqs] if faqs else FAQ_DEFAULTS[language]
    if q: entries=[(a,b) for a,b in entries if q.casefold() in (a+' '+b).casefold()]
    return render(request,'website/help.html',{'page':'help','page_title':'Help center','entries':entries,'q':q})
@require_http_methods(['GET','POST'])
def contact(request):
    language=lang(request)
    form=InquiryForm(request.POST if request.method=='POST' else None,lang=language,initial={'topic':request.GET.get('topic','demo')})
    if request.method=='POST' and form.is_valid():
        # Local/session throttle. Configure a shared cache and proxy rate limit in production.
        last=request.session.get('last_inquiry',0)
        now=timezone.now().timestamp()
        contact_match=Q(pk__in=[])
        if form.cleaned_data.get('email'):
            contact_match |= Q(email__iexact=form.cleaned_data['email'])
        if form.cleaned_data.get('phone'):
            contact_match |= Q(phone=form.cleaned_data['phone'])
        recent=Inquiry.objects.filter(created_at__gte=timezone.now()-timedelta(hours=1)).filter(contact_match).count()
        if now-last<30 or recent>=2:
            form.add_error(None,'Tafadhali subiri kabla ya kutuma ombi jingine.' if language=='sw' else 'Please wait before submitting another inquiry.')
        else:
            with transaction.atomic():
                inquiry=form.save()
                queue_inquiry(inquiry,language)
            request.session['last_inquiry']=now
            messages.success(request,(f'Asante! Tumepokea ombi lako. Kumbukumbu: {reference(inquiry)}.' if language=='sw' else f'Thank you! Your inquiry has been received. Ref: {reference(inquiry)}.'), extra_tags='contact')
            return redirect(reverse('contact')+'?lang='+language+'#contact-confirmation')
    return render(request,'website/contact.html',{'page':'contact','page_title':'Contact','form':form})
def register(request): return render(request,'website/register.html',{'page':'register','page_title':'Get started'})
@require_safe
def robots(request):
    text='User-agent: *\nDisallow: /admin/\nDisallow: /metrics/\n'
    if settings.SITE_URL: text+='Sitemap: '+settings.SITE_URL+'/sitemap.xml\n'
    return HttpResponse(text,content_type='text/plain')


def detail(request, group, slug):
    items=entries(group,lang(request),text_overrides(request))
    item=next((i for i in items if i['slug']==slug),None)
    if item is None:
        raise Http404
    return render(request,'website/detail.html',{'page':group,'group':group,'item':item,'page_title':item['title'],'related':[i for i in items if i['slug']!=slug]})

def hardware_detail(request, pk):
    device=get_object_or_404(Hardware,pk=pk,is_published=True)
    return render(request,'website/hardware_detail.html',{'page':'hardware','page_title':device.name,'device':device})


from django import forms
from django.views.decorators.http import require_POST
from .models import NewsletterSubscriber

class NewsletterForm(forms.Form):
    email = forms.EmailField(max_length=254)
    consent = forms.BooleanField(required=True)
    company_website = forms.CharField(required=False, max_length=200)
    def clean_company_website(self):
        if self.cleaned_data.get('company_website'):
            raise forms.ValidationError('Unable to submit form.')
        return ''

@require_POST
def subscribe(request):
    language=lang(request)
    form=NewsletterForm(request.POST)
    if not form.is_valid():
        messages.error(request,'Weka barua pepe sahihi na ukubali kupokea taarifa.' if language=='sw' else 'Enter a valid email and agree to receive updates.', extra_tags='newsletter')
    else:
        now=timezone.now().timestamp()
        if now-request.session.get('last_newsletter',0)<10:
            messages.info(request,'Tafadhali subiri kidogo.' if language=='sw' else 'Please wait a moment before submitting again.', extra_tags='newsletter')
        else:
            email=form.cleaned_data['email'].strip().lower()
            with transaction.atomic():
                subscriber, created = NewsletterSubscriber.objects.get_or_create(email=email,defaults={'language':language})
                if created:
                    queue_newsletter(subscriber)
            request.session['last_newsletter']=now
            messages.success(request,'Asante! Tumepokea ombi lako.' if language=='sw' else 'Thank you! Your request was received.', extra_tags='newsletter')
    return redirect(reverse('home')+'?lang='+language+'#newsletter-confirmation')
