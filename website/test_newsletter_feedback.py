from django.test import TestCase, override_settings
from django.urls import reverse


@override_settings(INQUIRY_EMAIL_ENABLED=False, NEWSLETTER_EMAIL_ENABLED=False, INQUIRY_SMS_ENABLED=False)
class NewsletterFeedbackTests(TestCase):
    def test_success_is_inline_in_footer(self):
        response = self.client.post(reverse('subscribe'), {'email': 'test@example.com', 'consent': 'on'}, follow=True)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.redirect_chain[0][0].endswith('#newsletter-confirmation'))
        self.assertContains(response, 'Thank you! Your request was received.', count=1)
        self.assertContains(response, 'wl-newsletter-message is-success')
        self.assertNotContains(response, 'class="notice wl-form-notice')
        html = response.content.decode()
        self.assertGreater(html.index('Thank you! Your request was received.'), html.index('id="footer"'))

    def test_invalid_email_stays_in_footer_in_swahili(self):
        response = self.client.post(reverse('subscribe')+'?lang=sw', {'email': 'invalid', 'consent': 'on'}, follow=True)
        self.assertContains(response, 'wl-newsletter-message is-error')
        self.assertContains(response, 'Weka barua pepe sahihi')
        self.assertNotContains(response, 'class="notice wl-form-notice')

    def test_contact_confirmation_is_inline(self):
        response = self.client.post(reverse('contact'), {'name':'Test Customer','email':'test@example.com','phone':'','topic':'demo','message':'Please tell me about the platform.','consent':'on'}, follow=True)
        self.assertContains(response, 'Your inquiry has been received')
        self.assertNotContains(response, 'class="notice wl-form-notice')
        self.assertContains(response, 'wl-contact-message is-success')
        self.assertTrue(response.redirect_chain[0][0].endswith('#contact-confirmation'))
        html = response.content.decode()
        self.assertLess(html.index('Send inquiry', html.index('class="contact-form')), html.index('Your inquiry has been received'))
        self.assertLess(html.index('Your inquiry has been received'), html.index('</form>', html.index('class="contact-form')))
        self.assertContains(response, 'Your inquiry has been received', count=1)
        self.assertNotContains(response, 'wl-newsletter-message is-success')

    def test_contact_swahili_and_one_time_feedback(self):
        response = self.client.post(reverse('contact')+'?lang=sw', {'name':'Test Customer','email':'test@example.com','phone':'','topic':'demo','message':'Please tell me about the platform.','consent':'on'}, follow=True)
        self.assertContains(response, 'Asante! Tumepokea ombi lako.', count=1)
        self.assertContains(response, 'wl-contact-message is-success')
        self.assertNotContains(self.client.get(reverse('contact')), 'wl-contact-message is-success')
