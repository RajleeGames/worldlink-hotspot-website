import json
import re
from django.test import TestCase, override_settings
from .models import Plan


@override_settings(SITE_URL='https://hotspot.worldlinksecurity.co.tz')
class LaunchSEOTests(TestCase):
    def test_language_canonical_and_alternates(self):
        for language in ('en', 'sw'):
            response = self.client.get('/platform/?lang=' + language)
            self.assertContains(response, 'rel="canonical" href="https://hotspot.worldlinksecurity.co.tz/platform/?lang=' + language + '"')
            for alternate in ('en', 'sw'):
                self.assertContains(response, 'hreflang="' + alternate + '" href="https://hotspot.worldlinksecurity.co.tz/platform/?lang=' + alternate + '"')

    def test_sitemap_both_languages(self):
        response = self.client.get('/sitemap.xml', secure=True)
        for language in ('en', 'sw'):
            self.assertContains(response, '/pricing/?lang=' + language)

    def test_search_not_indexed(self):
        self.assertContains(self.client.get('/blog/?q=wifi'), 'content="noindex,follow"')

    def test_structured_data_price_matches_visible_plan(self):
        Plan.objects.filter(name='Business Starter').update(is_published=False)
        Plan.objects.create(name='Business Starter', description_en='Monthly plan',
                            features_en='Cloud access', price_tzs=25000, is_published=True)
        response = self.client.get('/pricing/?lang=en')
        self.assertContains(response, '25,000')
        data = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>',
                                    response.content.decode(), re.S).group(1))
        app = next(n for n in data['@graph'] if n['@type'] == 'SoftwareApplication')
        self.assertEqual(app['offers']['price'], 25000)
        self.assertEqual(app['offers']['priceCurrency'], 'TZS')
        self.assertNotIn('aggregateRating', app)
