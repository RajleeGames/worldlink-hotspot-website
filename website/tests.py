from django.test import TestCase, Client
from django.urls import reverse
from .models import Inquiry, Article, Plan, FAQ, SiteSettings

class WebsiteTests(TestCase):
    def test_public_pages(self):
        for name in ['home','platform','features','how','solutions','hardware','payments','pricing','demo','about','blog','help','contact','register','privacy','terms']:
            with self.subTest(name=name):
                self.assertEqual(self.client.get(reverse(name)).status_code,200)
                self.assertEqual(self.client.get(reverse(name)+'?lang=sw').status_code,200)
    def test_language_persists(self):
        self.assertContains(self.client.get('/?lang=sw'),'Geuza Wi-Fi yako')
        self.assertContains(self.client.get('/'),'lang="sw"')
        self.assertContains(self.client.get('/?lang=en'),'Turn your Wi-Fi')
    def test_registration_external(self):
        self.assertContains(self.client.get('/register/'),'https://wifi.worldlinksecurity.co.tz/')
    def test_contact(self):
        payload={'name':'Test Customer','email':'example@example.com','phone':'','topic':'demo','message':'Please tell me about the platform.','consent':'on'}
        r=self.client.post('/contact/',payload,follow=True)
        self.assertContains(r,'Your inquiry has been received')
        self.assertEqual(Inquiry.objects.count(),1)
        self.client.post('/contact/',payload)
        self.assertEqual(Inquiry.objects.count(),1)
    def test_invalid_contact(self):
        self.client.post('/contact/',{'name':'Bad','email':'invalid'})
        self.assertEqual(Inquiry.objects.count(),0)
    def test_contact_honeypot(self):
        self.client.post('/contact/',{'name':'Bot','email':'bot@example.com','topic':'demo','message':'This is a bot submission','consent':'on','company_website':'https://example.com'})
        self.assertEqual(Inquiry.objects.count(),0)
    def test_csrf(self):
        self.assertEqual(Client(enforce_csrf_checks=True).post('/contact/',{}).status_code,403)
    def test_article_draft(self):
        Article.objects.create(title_en='Hidden',slug='hidden',summary_en='Hidden',body_en='Hidden',is_published=False)
        self.assertEqual(self.client.get('/blog/hidden/').status_code,404)
        self.assertNotContains(self.client.get('/blog/'),'Hidden')
    def test_search(self):
        self.assertContains(self.client.get('/help/?q=MikroTik'),'MikroTik')
        self.assertContains(self.client.get('/help/?q=unfindable123'),'No matching questions')
    def test_configurable_hero(self):
        SiteSettings.objects.create(title_en='Custom hero',register_url='https://example.com/signup')
        self.assertContains(self.client.get('/'),'Custom hero')
        self.assertContains(self.client.get('/register/'),'https://example.com/signup')
    def test_pricing_published_only(self):
        Plan.objects.create(name='Draft plan',description_en='Draft',features_en='One',is_published=False)
        self.assertNotContains(self.client.get('/pricing/'),'Draft plan')
        Plan.objects.create(name='Live plan',description_en='Public',features_en='One',price_tzs=20000,is_published=True)
        self.assertContains(self.client.get('/pricing/'),'20,000')
    def test_robots_and_sitemap(self):
        self.assertContains(self.client.get('/robots.txt'),'Disallow: /admin/')
        self.assertContains(self.client.get('/sitemap.xml'),'/pricing/')

    def test_detail_pages(self):
        from .details import DETAILS
        for group, items in DETAILS.items():
            name='feature_detail' if group=='features' else 'solution_detail'
            for slug, *_ in items:
                url=reverse(name,args=[slug])
                for language in ('en','sw'):
                    self.assertEqual(self.client.get(url+'?lang='+language).status_code,200)
        self.assertEqual(self.client.get('/features/unknown/').status_code,404)
    def test_hardware_details(self):
        from .models import Hardware
        device=Hardware.objects.create(name='Test AP',description_en='Device description',is_published=True)
        url=reverse('hardware_detail',args=[device.pk])
        self.assertContains(self.client.get(url),'Test AP')
        device.is_published=False
        device.save()
        self.assertEqual(self.client.get(url).status_code,404)


    def test_newsletter(self):
        from .models import NewsletterSubscriber
        self.client.post(reverse('subscribe'),{'email':'bad','consent':'on'})
        self.client.post(reverse('subscribe'),{'email':'person@example.com'})
        self.assertEqual(NewsletterSubscriber.objects.count(),0)
        self.client.post(reverse('subscribe'),{'email':'Person@example.com','consent':'on'})
        self.assertEqual(NewsletterSubscriber.objects.get().email,'person@example.com')
        self.client.post(reverse('subscribe'),{'email':'person@example.com','consent':'on'})
        self.assertEqual(NewsletterSubscriber.objects.count(),1)
        self.assertEqual(Client(enforce_csrf_checks=True).post(reverse('subscribe'),{}).status_code,403)
        self.assertEqual(self.client.get(reverse('subscribe')).status_code,405)

    def test_hero_video_configuration(self):
        from django.core.files.uploadedfile import SimpleUploadedFile
        from django.test import override_settings
        from tempfile import TemporaryDirectory
        self.assertContains(self.client.get('/'), 'video/hero-banner.mp4')
        with TemporaryDirectory() as folder, override_settings(MEDIA_ROOT=folder):
            obj = SiteSettings.objects.create(hero_video_enabled=True, hero_video=SimpleUploadedFile('custom.mp4', b'sample', content_type='video/mp4'))
            self.assertContains(self.client.get('/'), '/media/hero_banners/custom.mp4')
            obj.hero_video_enabled = False
            obj.save()
            self.assertNotContains(self.client.get('/'), 'hero-banner-video')

    def test_legal_navigation(self):
        for name in ('privacy', 'terms'):
            response = self.client.get(reverse(name))
            self.assertContains(response, 'legal-toc')
            self.assertContains(response, 'id="section-1"')

    def test_catalogue_candidates_and_details(self):
        from .models import Hardware
        response = self.client.get(reverse('hardware'))
        for name in ('EAP225-Outdoor', 'EAP110-Outdoor', 'MikroTik hEX'):
            self.assertContains(response, name)
        for device in Hardware.objects.filter(is_published=True):
            self.assertContains(response, reverse('hardware_detail', args=[device.pk]))
            self.assertEqual(self.client.get(reverse('hardware_detail', args=[device.pk])).status_code, 200)
        for name in ('EAP110', 'MikroTik'):
            self.assertEqual(Hardware.objects.get(name__icontains=name).status, 'check')
        self.assertContains(response, 'category=networking-wifi&amp;section=hardware')

    def test_custom_shop_and_about_image(self):
        from django.core.files.uploadedfile import SimpleUploadedFile
        from django.test import override_settings
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as folder, override_settings(MEDIA_ROOT=folder):
            SiteSettings.objects.create(shop_url='https://example.com/store/', about_image=SimpleUploadedFile('about.jpg', b'example'))
            response = self.client.get(reverse('about'))
            self.assertContains(response, 'https://example.com/store/')
            self.assertContains(response, '/media/about_media/about.jpg')

    def test_device_image_and_unpublished_catalogue(self):
        from .models import Hardware
        from django.core.files.uploadedfile import SimpleUploadedFile
        from django.test import override_settings
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as folder, override_settings(MEDIA_ROOT=folder):
            device = Hardware.objects.create(name='Custom test router', description_en='Custom model', is_published=True, image=SimpleUploadedFile('router.jpg', b'example'))
            self.assertContains(self.client.get(reverse('hardware')), '/media/hardware_media/router.jpg')
            self.assertContains(self.client.get(reverse('hardware_detail', args=[device.pk])), '/media/hardware_media/router.jpg')
            device.is_published = False
            device.save()
            self.assertNotContains(self.client.get(reverse('hardware')), 'Custom test router')

    def test_new_product_brand(self):
        for name in ('home', 'about', 'how'):
            response = self.client.get(reverse(name))
            self.assertContains(response, 'images/hotspot-logo.png')
            self.assertContains(response, 'wl-hotspot-brand-image', count=2)
            self.assertContains(response, 'images/hotspot-favicon.png')

    def test_editorial_page_image_overrides(self):
        from django.core.files.uploadedfile import SimpleUploadedFile
        from django.test import override_settings
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as folder, override_settings(MEDIA_ROOT=folder):
            SiteSettings.objects.create(
                about_building_image=SimpleUploadedFile('building.jpg', b'example'),
                about_space_image=SimpleUploadedFile('space.jpg', b'example'),
                how_site_image=SimpleUploadedFile('site.jpg', b'example'),
                how_customer_image=SimpleUploadedFile('guest.jpg', b'example'),
            )
            for language in ('en', 'sw'):
                about = self.client.get(reverse('about') + '?lang=' + language)
                how = self.client.get(reverse('how') + '?lang=' + language)
                self.assertContains(about, '/media/about_media/building.jpg')
                self.assertContains(about, '/media/about_media/space.jpg')
                self.assertContains(how, '/media/how_media/site.jpg')
                self.assertContains(how, '/media/how_media/guest.jpg')

    def test_update11_editorial_pages(self):
        for language in ('en', 'sw'):
            for page, marker in [('about', 'parent-company-logo.png'), ('payments', 'wl-editorial-steps'), ('platform', 'wl-platform-preview'), ('contact', 'wl-contact-form'), ('demo', 'hotspot-symbol.png')]:
                response = self.client.get(reverse(page) + '?lang=' + language)
                self.assertContains(response, marker)
            self.assertContains(self.client.get(reverse('home') + '?lang=' + language), 'hotspot-symbol.png')

    def test_update11_editorial_uploads(self):
        from django.core.files.uploadedfile import SimpleUploadedFile
        from django.test import override_settings
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as folder, override_settings(MEDIA_ROOT=folder):
            SiteSettings.objects.create(**{
                field: SimpleUploadedFile(field + '.png', b'example') for field in (
                    'company_background_image', 'payment_hero_image', 'payment_business_image',
                    'platform_image', 'platform_screenshot', 'contact_image')})
            for page, fields in [('about', ['company_background_image']), ('payments', ['payment_hero_image', 'payment_business_image']), ('platform', ['platform_image', 'platform_screenshot']), ('contact', ['contact_image'])]:
                response = self.client.get(reverse(page))
                for field in fields:
                    self.assertContains(response, '/media/editorial_media/' + field + '.png')

    def test_launch_text_and_media(self):
        from .models import ContentText, DetailMedia, PageSEO
        from .cms import text_key
        from django.core.files.uploadedfile import SimpleUploadedFile
        from django.test import override_settings
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as folder, override_settings(MEDIA_ROOT=folder):
            ContentText.objects.filter(key=text_key('Turn your Wi-Fi')).update(text_en='Custom launch heading',text_sw='Kichwa cha majaribio')
            self.assertContains(self.client.get('/?lang=en'),'Custom launch heading')
            self.assertContains(self.client.get('/?lang=sw'),'Kichwa cha majaribio')
            SiteSettings.objects.create(brand_logo=SimpleUploadedFile('new.png',b'example'),brand_favicon=SimpleUploadedFile('new-favicon.png',b'example'))
            self.assertContains(self.client.get('/'),'/media/branding/new.png')
            self.assertContains(self.client.get('/'),'/media/branding/new-favicon.png')
            detail=DetailMedia.objects.get(slug='vouchers')
            detail.image=SimpleUploadedFile('voucher.jpg',b'example'); detail.save()
            self.assertContains(self.client.get('/features/vouchers/'),'/media/detail_media/voucher.jpg')
            PageSEO.objects.filter(path='/payments/').update(title_en='Custom payments SEO',description_en='Custom description')
            self.assertContains(self.client.get('/payments/?lang=en'),'<title>Custom payments SEO</title>',html=True)
            self.assertContains(self.client.get('/payments/?lang=en'),'Custom description')

    def test_launch_email_queue(self):
        from django.test import override_settings
        from django.core import mail
        from .models import InquiryEmail
        from .notifications import deliver_pending
        with override_settings(INQUIRY_EMAIL_ENABLED=True,INQUIRY_NOTIFY_EMAIL='team@example.com',WORLDLINK_INQUIRY_EMAILS=[],INQUIRY_SMS_ENABLED=False,EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend'):
            self.client.post('/contact/',{'name':'Test','email':'customer@example.com','topic':'demo','message':'A test product inquiry.','consent':'on'})
            self.assertEqual(InquiryEmail.objects.filter(status='pending').count(),2)
            self.assertEqual(deliver_pending(),(2,0))
            self.assertEqual(len(mail.outbox),2)
            self.assertEqual(deliver_pending(),(0,0))

    def test_launch_metrics(self):
        from .models import DailyMetric
        self.client.get('/')
        self.assertEqual(DailyMetric.objects.count(),0)
        SiteSettings.objects.create(analytics_enabled=True)
        self.client.get('/')
        self.assertEqual(DailyMetric.objects.get(event='view',page='home').count,1)
        self.assertEqual(self.client.post('/metrics/event/',{'page':'home','event':'store'}).status_code,204)
        self.assertEqual(DailyMetric.objects.get(event='store',page='home').count,1)
        self.assertEqual(self.client.post('/metrics/event/',{'page':'arbitrary','event':'store'}).status_code,400)
        self.assertEqual(Client(enforce_csrf_checks=True).post('/metrics/event/',{'page':'home','event':'store'}).status_code,403)

    def test_launch_image_processing(self):
        from .media_tools import optimize_image
        from PIL import Image
        from io import BytesIO
        from django.core.files.uploadedfile import SimpleUploadedFile
        from django.core.exceptions import ValidationError
        b=BytesIO(); Image.new('RGBA',(500,250),(0,100,150,128)).save(b,format='PNG')
        result=optimize_image(SimpleUploadedFile('test.png',b.getvalue()),'brand_logo')
        self.assertEqual(Image.open(result).mode,'RGBA')
        with self.assertRaises(ValidationError): optimize_image(SimpleUploadedFile('fake.png',b'not an image'),'brand_logo')


class NotificationPhase13Tests(TestCase):
    def payload(self, **overrides):
        data={'name':'Test Customer','email':'customer@example.com','phone':'0780 850 748','topic':'pricing','message':'Please send details of the monthly plan.','consent':'on'}
        data.update(overrides)
        return data

    def test_phone_normalization(self):
        from .beem import normalize_phone
        for phone in ('0780 850 748','+255780850748','780850748','00255780850748'):
            self.assertEqual(normalize_phone(phone),'255780850748')
        self.assertEqual(normalize_phone('0612345678'),'255612345678')
        for bad in ('abc0780850748','+12345678901','123','25578085074'):
            with self.assertRaises(ValueError): normalize_phone(bad)

    def test_both_channels_queue_without_sending(self):
        from django.test import override_settings
        from django.core import mail
        from .models import InquiryEmail, WebsiteNotification
        from unittest.mock import patch
        with override_settings(INQUIRY_EMAIL_ENABLED=True,INQUIRY_SMS_ENABLED=True,WORLDLINK_SEND_CUSTOMER_SMS=True,WORLDLINK_INQUIRY_EMAILS=['team@example.com','boss@example.com'],WORLDLINK_ALERT_PHONES=['0712345678'],EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend'):
            with patch('website.notifications.send_sms') as send:
                r=self.client.post('/contact/?lang=sw',self.payload(),follow=True)
                self.assertContains(r,'WL-HC-')
                self.assertEqual(InquiryEmail.objects.count(),3)
                self.assertEqual(WebsiteNotification.objects.count(),2)
                self.assertEqual(WebsiteNotification.objects.get(kind='customer_sms').recipient,'255780850748')
                self.assertIn('Asante',WebsiteNotification.objects.get(kind='customer_sms').body)
                send.assert_not_called()
                self.assertFalse(getattr(mail,'outbox',[]))

    def test_phone_only_and_missing_contact(self):
        from django.test import override_settings
        from .models import InquiryEmail, WebsiteNotification
        with override_settings(INQUIRY_SMS_ENABLED=True,INQUIRY_EMAIL_ENABLED=True,WORLDLINK_INQUIRY_EMAILS=['team@example.com'],WORLDLINK_ALERT_PHONES=[],WORLDLINK_SEND_CUSTOMER_SMS=True):
            self.client.post('/contact/',self.payload(email='',phone=''))
            self.assertEqual(Inquiry.objects.count(),0)
            self.client.post('/contact/',self.payload(email=''))
            self.assertEqual(Inquiry.objects.count(),1)
            self.assertFalse(InquiryEmail.objects.filter(kind='customer').exists())
            self.assertEqual(WebsiteNotification.objects.filter(kind='customer_sms').count(),1)

    def test_sms_worker_daily_limit_and_no_duplicate(self):
        from django.test import override_settings
        from .models import WebsiteNotification,SmsDailyBudget
        from .notifications import deliver_website_notices
        from unittest.mock import patch
        with override_settings(INQUIRY_SMS_ENABLED=True,INQUIRY_EMAIL_ENABLED=False,WORLDLINK_SEND_CUSTOMER_SMS=True,WORLDLINK_ALERT_PHONES=['0712345678'],WEBSITE_SMS_DAILY_LIMIT=1):
            self.client.post('/contact/',self.payload())
            with patch('website.notifications.send_sms',return_value='mock-ref') as send:
                self.assertEqual(deliver_website_notices(),(1,1))
                self.assertEqual(deliver_website_notices(),(0,0))
                self.assertEqual(send.call_count,1)
                self.assertEqual(SmsDailyBudget.objects.get().attempts,1)
                self.assertEqual(WebsiteNotification.objects.filter(status='sent').count(),1)
                self.assertEqual(WebsiteNotification.objects.filter(status='failed').count(),1)

    def test_newsletter_one_confirmation_and_unsubscribe(self):
        from django.test import override_settings
        from .models import NewsletterSubscriber,WebsiteNotification
        from .notifications import deliver_website_notices
        from django.core import mail
        with override_settings(INQUIRY_EMAIL_ENABLED=True,NEWSLETTER_EMAIL_ENABLED=True,INQUIRY_SMS_ENABLED=False,EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend'):
            self.client.post('/subscribe/',{'email':'Person@example.com','consent':'on'})
            Client().post('/subscribe/',{'email':'person@example.com','consent':'on'})
            self.assertEqual(WebsiteNotification.objects.filter(kind='newsletter').count(),1)
            self.assertEqual(deliver_website_notices(),(1,0))
            self.assertEqual(len(mail.outbox),1)
            self.assertTrue(mail.outbox[0].alternatives)
            Client().post('/subscribe/',{'email':'second@example.com','consent':'on'})
            NewsletterSubscriber.objects.filter(email='second@example.com').update(is_active=False)
            self.assertEqual(deliver_website_notices(),(0,0))
            self.assertEqual(WebsiteNotification.objects.filter(status='cancelled').count(),1)

    def test_sms_uncertain_not_retried(self):
        from django.test import override_settings
        from .models import WebsiteNotification
        from .notifications import deliver_website_notices
        from .beem import BeemUncertain
        from unittest.mock import patch
        with override_settings(INQUIRY_SMS_ENABLED=True,INQUIRY_EMAIL_ENABLED=False,WORLDLINK_SEND_CUSTOMER_SMS=True,WORLDLINK_ALERT_PHONES=[],WEBSITE_SMS_DAILY_LIMIT=50):
            self.client.post('/contact/',self.payload())
            with patch('website.notifications.send_sms',side_effect=BeemUncertain('timeout')) as send:
                self.assertEqual(deliver_website_notices(),(0,1))
                self.assertEqual(deliver_website_notices(),(0,0))
                self.assertEqual(send.call_count,1)
                self.assertEqual(WebsiteNotification.objects.get().status,'review')

    def test_beem_payload_mocked(self):
        from django.test import override_settings
        from .beem import send_sms,BeemError,BeemUncertain
        from unittest.mock import patch,MagicMock
        import json,base64
        with override_settings(INQUIRY_SMS_ENABLED=True,BEEM_API_KEY='testkey',BEEM_SECRET_KEY='testsecret',BEEM_SENDER_ID='WORLDLINK',BEEM_API_URL_SEND='https://apisms.beem.africa/v1/send'):
            response=MagicMock(); response.status=200; response.read.return_value=b'{"successful":true,"request_id":"ABC123"}'
            with patch('website.beem.build_opener') as factory:
                factory.return_value.open.return_value.__enter__.return_value=response
                self.assertEqual(send_sms('0780850748','Test receipt'), 'ABC123')
                req=factory.return_value.open.call_args.args[0]
                self.assertEqual(json.loads(req.data)['recipients'][0]['dest_addr'],'255780850748')
                self.assertEqual(req.get_header('Authorization'),'Basic '+base64.b64encode(b'testkey:testsecret').decode())
                response.read.return_value=b'{"successful":false}'
                with self.assertRaises(BeemError):send_sms('0780850748','Test receipt')
                response.read.return_value=b'{}'
                with self.assertRaises(BeemUncertain):send_sms('0780850748','Test receipt')
