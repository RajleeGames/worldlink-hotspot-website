import time
from django.core.management.base import BaseCommand, CommandError
from django.conf import settings
from website.notifications import deliver_pending, deliver_website_notices

class Command(BaseCommand):
    help='Process the website email and SMS outboxes. --watch runs a local continuous worker.'
    def add_arguments(self,parser):
        parser.add_argument('--limit',type=int,default=20)
        parser.add_argument('--watch',action='store_true')
        parser.add_argument('--interval',type=int,default=5)
    def handle(self,*args,**opts):
        if not (settings.INQUIRY_EMAIL_ENABLED or settings.INQUIRY_SMS_ENABLED):
            self.stdout.write('Notifications disabled. Configure .env before enabling.'); return
        limit=max(1,min(opts['limit'],100))
        try:
            while True:
                sent,failed=deliver_pending(limit)
                extra_sent,extra_failed=deliver_website_notices(limit)
                if sent or failed or extra_sent or extra_failed or not opts['watch']:
                    self.stdout.write(f'Inquiry emails accepted: {sent}; Other notifications accepted: {extra_sent}; Failed or review: {failed+extra_failed}')
                if not opts['watch']:
                    if failed or extra_failed:
                        raise CommandError('Some notifications require attention in admin.')
                    return
                time.sleep(max(2,min(opts['interval'],60)))
        except KeyboardInterrupt:
            self.stdout.write('Notification worker stopped.')
