from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.core.validators import validate_email
from django.core.exceptions import ValidationError
from urllib.parse import urlsplit
import re
from website.notifications import staff_emails
from website.beem import normalize_phone


class Command(BaseCommand):
    help='Check email and SMS configuration without sending or revealing any secrets.'
    def handle(self,*args,**options):
        errors=[]
        self.stdout.write('=== WorldLink Hotspot Cloud notification configuration ===')
        self.stdout.write(f'Inquiry email: {settings.INQUIRY_EMAIL_ENABLED}')
        self.stdout.write(f'Newsletter email: {settings.NEWSLETTER_EMAIL_ENABLED}')
        self.stdout.write(f'SMTP backend: {settings.EMAIL_BACKEND}')
        self.stdout.write(f'SMTP host: {settings.EMAIL_HOST}; port: {settings.EMAIL_PORT}; SSL: {settings.EMAIL_USE_SSL}; TLS: {settings.EMAIL_USE_TLS}')
        self.stdout.write(f'SMTP username present: {bool(settings.EMAIL_HOST_USER)}; password present: {bool(settings.EMAIL_HOST_PASSWORD)}')
        self.stdout.write(f'Valid staff email recipients: {len(staff_emails())}')
        if settings.INQUIRY_EMAIL_ENABLED:
            if settings.EMAIL_BACKEND!='django.core.mail.backends.smtp.EmailBackend': errors.append('Set SMTP backend for live email.')
            if not settings.EMAIL_HOST_USER or not settings.EMAIL_HOST_PASSWORD: errors.append('SMTP username or password missing.')
            if not staff_emails(): errors.append('No valid staff email recipient.')
            if not (settings.EMAIL_USE_SSL or settings.EMAIL_USE_TLS): errors.append('Enable SSL or TLS for SMTP.')
        if settings.NEWSLETTER_EMAIL_ENABLED and not settings.INQUIRY_EMAIL_ENABLED:
            errors.append('Enable inquiry email to enable newsletter confirmations.')
        self.stdout.write(f'SMS: {settings.INQUIRY_SMS_ENABLED}; customer SMS: {settings.WORLDLINK_SEND_CUSTOMER_SMS}')
        self.stdout.write(f'Beem API key present: {bool(settings.BEEM_API_KEY)}; secret present: {bool(settings.BEEM_SECRET_KEY)}')
        self.stdout.write(f'Sender: {settings.BEEM_SENDER_ID}; daily SMS attempt cap: {settings.WEBSITE_SMS_DAILY_LIMIT}')
        count=0
        for value in settings.WORLDLINK_ALERT_PHONES:
            try:
                count+=bool(normalize_phone(value))
            except ValueError:
                errors.append('A staff SMS number is invalid.')
        self.stdout.write(f'Valid staff SMS recipients: {count}')
        if settings.INQUIRY_SMS_ENABLED:
            if not settings.BEEM_API_KEY or not settings.BEEM_SECRET_KEY: errors.append('Missing Beem credentials.')
            if not re.fullmatch(r'[A-Za-z0-9 ]{1,11}',settings.BEEM_SENDER_ID.strip()): errors.append('Invalid Beem sender ID.')
            endpoint=urlsplit(settings.BEEM_API_URL_SEND)
            if endpoint.scheme!='https' or endpoint.hostname!='apisms.beem.africa' or endpoint.username or endpoint.password: errors.append('Invalid Beem HTTPS endpoint.')
            if not settings.WEBSITE_SMS_DAILY_LIMIT: errors.append('Daily SMS attempt limit is zero.')
        for error in errors: self.stderr.write(error)
        if errors: raise CommandError('Review configuration. No live requests were made.')
        self.stdout.write(self.style.SUCCESS('Configuration checks passed. No live requests were made. Provider credentials and delivery still require a controlled live test.'))
