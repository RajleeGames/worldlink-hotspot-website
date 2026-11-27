"""Persistent email/SMS outboxes. HTTP form handlers never call live providers."""
import logging
from datetime import timedelta
from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.db.models import F
from django.template.loader import render_to_string
from django.urls import reverse
from django.utils import timezone
from .beem import send_sms, normalize_phone, BeemUncertain
from .models import InquiryEmail, WebsiteNotification, SmsDailyBudget

logger = logging.getLogger(__name__)


def reference(inquiry):
    return f'WL-HC-{inquiry.pk:06d}'


def staff_emails():
    values = settings.WORLDLINK_INQUIRY_EMAILS or [settings.INQUIRY_NOTIFY_EMAIL or settings.EMAIL_HOST_USER]
    clean = []
    for value in values:
        value = value.strip().lower()
        try:
            validate_email(value)
        except ValidationError:
            continue
        if value not in clean:
            clean.append(value)
    return clean


def queue_inquiry(inquiry, language):
    if settings.INQUIRY_EMAIL_ENABLED:
        for address in staff_emails():
            InquiryEmail.objects.get_or_create(inquiry=inquiry,kind='staff',recipient=address,defaults={'language':language})
        if inquiry.email:
            InquiryEmail.objects.get_or_create(inquiry=inquiry,kind='customer',recipient=inquiry.email,defaults={'language':language})
    if not settings.INQUIRY_SMS_ENABLED:
        return
    ref = reference(inquiry)
    # Fixed text (no user-provided message or links) prevents arbitrary SMS relay.
    customer_body = (f'Asante kwa kuwasiliana na WorldLink Hotspot Cloud. Tumepokea ombi lako. Ref: {ref}. Tutawasiliana nawe.' if language=='sw' else f'Thank you for contacting WorldLink Hotspot Cloud. Your inquiry was received. Ref: {ref}. Our team will contact you.')
    recipients = {}
    if settings.WORLDLINK_SEND_CUSTOMER_SMS and inquiry.phone:
        try:
            phone=normalize_phone(inquiry.phone)
        except ValueError:
            phone=''
        if phone:
            recipients[phone]=('customer_sms',customer_body)
    for value in settings.WORLDLINK_ALERT_PHONES:
        try:
            phone=normalize_phone(value)
        except ValueError:
            continue
        if phone and phone not in recipients:
            recipients[phone]=('staff_sms',f'WorldLink Hotspot Cloud: New {inquiry.get_topic_display()} inquiry. Ref: {ref}. Check website admin.')
    for phone,(kind,body) in recipients.items():
        WebsiteNotification.objects.get_or_create(event_key=ref,channel='sms',recipient=phone,defaults=dict(inquiry=inquiry,kind=kind,language=language,body=body))


def queue_newsletter(subscriber):
    if not settings.INQUIRY_EMAIL_ENABLED or not settings.NEWSLETTER_EMAIL_ENABLED or not subscriber.is_active:
        return
    sw = subscriber.language=='sw'
    subject = 'WorldLink Hotspot Cloud | Asante kwa kujiandikisha' if sw else 'WorldLink Hotspot Cloud | Thank you for subscribing'
    body = ('Tumepokea ombi lako la kupokea taarifa za WorldLink Hotspot Cloud. Unaweza kuomba kujiondoa kupitia ukurasa wetu wa mawasiliano. Kama hukujiandikisha, puuza ujumbe huu na uwasiliane nasi.' if sw else 'We received your request for WorldLink Hotspot Cloud updates. You can request removal through our contact page. If you did not subscribe, please ignore this email and contact us.')
    WebsiteNotification.objects.get_or_create(event_key=f'newsletter-{subscriber.pk}',channel='email',recipient=subscriber.email,defaults=dict(subscriber=subscriber,kind='newsletter',language=subscriber.language,subject=subject,body=body))


def send_email(subject,body,recipient,language='en',ref='',review_url='',reply_to=None):
    if not settings.INQUIRY_EMAIL_ENABLED:
        raise RuntimeError('Email disabled')
    html = render_to_string('website/emails/confirmation.html', {'subject':subject,'body':body,'language':language,'reference':ref,'review_url':review_url,'site_url':settings.SITE_URL,'contact_email':settings.WORLDLINK_PUBLIC_EMAIL})
    mail=EmailMultiAlternatives(subject,body,settings.DEFAULT_FROM_EMAIL,[recipient],reply_to=reply_to or [])
    mail.attach_alternative(html,'text/html')
    if mail.send(fail_silently=False)!=1:
        raise RuntimeError('Email backend did not accept message')


def deliver_pending(limit=20):
    """Preserve Phase 12 email queue and its return contract."""
    if not settings.INQUIRY_EMAIL_ENABLED:
        return 0,0
    sent=failed=0
    ids=list(InquiryEmail.objects.filter(status='pending').order_by('pk').values_list('pk',flat=True)[:limit])
    for pk in ids:
        if not InquiryEmail.objects.filter(pk=pk,status='pending').update(status='sending',attempts=F('attempts')+1,updated_at=timezone.now()):
            continue
        row=InquiryEmail.objects.select_related('inquiry').get(pk=pk)
        ref=reference(row.inquiry)
        review_url=''
        if row.kind=='staff':
            subject=f'WorldLink Hotspot Cloud | New inquiry {ref}'
            if settings.SITE_URL:
                review_url=settings.SITE_URL+reverse('admin:website_inquiry_change',args=[row.inquiry_id])
            body=f'A new {row.inquiry.get_topic_display()} inquiry has been recorded.\n\nSign in to the website admin to review and respond. Reference: {ref}.'
            if review_url:
                body+='\n\nReview: '+review_url
        elif row.language=='sw':
            subject='WorldLink Hotspot Cloud | Tumepokea ombi lako'
            body=f'Asante kwa kuwasiliana nasi. Tumepokea ombi lako ({ref}). Timu yetu italipitia na kuwasiliana nawe.'
        else:
            subject='WorldLink Hotspot Cloud | Inquiry received'
            body=f'Thank you for contacting us. We have received your inquiry ({ref}). Our team will review it and get in touch.'
        try:
            send_email(subject,body,row.recipient,'en' if row.kind=='staff' else row.language,ref,review_url,[row.inquiry.email] if row.kind=='staff' and row.inquiry.email else None)
        except Exception as exc:
            InquiryEmail.objects.filter(pk=pk).update(status='failed',last_error=type(exc).__name__,updated_at=timezone.now())
            logger.warning('Inquiry email %s failed: %s',pk,type(exc).__name__)
            failed+=1
        else:
            InquiryEmail.objects.filter(pk=pk).update(status='sent',last_error='',updated_at=timezone.now())
            sent+=1
    return sent,failed


def reserve_sms_attempt():
    """Atomic per-day cap across all workers; attempts count, including failures."""
    budget,_=SmsDailyBudget.objects.get_or_create(day=timezone.localdate())
    return bool(SmsDailyBudget.objects.filter(pk=budget.pk,attempts__lt=settings.WEBSITE_SMS_DAILY_LIMIT).update(attempts=F('attempts')+1))


def deliver_website_notices(limit=20):
    enabled=[]
    if settings.INQUIRY_SMS_ENABLED:
        enabled.append('sms')
    if settings.INQUIRY_EMAIL_ENABLED and settings.NEWSLETTER_EMAIL_ENABLED:
        enabled.append('email')
    if not enabled:
        return 0,0
    WebsiteNotification.objects.filter(status='sending',updated_at__lt=timezone.now()-timedelta(minutes=15)).update(status='review',last_error='Interrupted attempt; verify provider before retry',updated_at=timezone.now())
    sent=failed=0
    ids=list(WebsiteNotification.objects.filter(status='pending',channel__in=enabled).order_by('pk').values_list('pk',flat=True)[:limit])
    for pk in ids:
        if not WebsiteNotification.objects.filter(pk=pk,status='pending').update(status='sending',attempts=F('attempts')+1,updated_at=timezone.now()):
            continue
        row=WebsiteNotification.objects.select_related('subscriber').get(pk=pk)
        if (row.kind=='customer_sms' and not settings.WORLDLINK_SEND_CUSTOMER_SMS) or (row.kind=='newsletter' and (not row.subscriber or not row.subscriber.is_active or row.subscriber.email!=row.recipient)):
            WebsiteNotification.objects.filter(pk=pk).update(status='cancelled',updated_at=timezone.now())
            continue
        try:
            provider_ref=''
            if row.channel=='sms':
                if not reserve_sms_attempt():
                    WebsiteNotification.objects.filter(pk=pk).update(status='failed',last_error='Daily SMS attempt limit reached',updated_at=timezone.now())
                    failed+=1
                    continue
                provider_ref=send_sms(row.recipient,row.body)
            else:
                send_email(row.subject,row.body,row.recipient,row.language)
        except Exception as exc:
            state='review' if isinstance(exc,BeemUncertain) else 'failed'
            # No raw response body, API key, password or personal information in logs.
            WebsiteNotification.objects.filter(pk=pk).update(status=state,last_error=type(exc).__name__,updated_at=timezone.now())
            logger.warning('Website notification %s failed: %s',pk,type(exc).__name__)
            failed+=1
        else:
            WebsiteNotification.objects.filter(pk=pk).update(status='sent',provider_ref=provider_ref,last_error='',updated_at=timezone.now())
            sent+=1
    return sent,failed
