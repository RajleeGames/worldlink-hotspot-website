"""Public page SEO. Language-specific URLs do not depend on session cookies."""
import json
from urllib.parse import urljoin
from django.conf import settings
from django.urls import reverse
from django.utils.safestring import mark_safe

PUBLIC_PAGES = ('home', 'platform', 'features', 'how', 'solutions', 'hardware',
                'payments', 'pricing', 'demo', 'about', 'blog', 'help',
                'contact', 'privacy', 'terms')
DETAIL_PARENTS = {'feature_detail': 'features', 'solution_detail': 'solutions',
                  'hardware_detail': 'hardware', 'article': 'blog'}
LABELS = {'home': ('Home', 'Mwanzo'), 'features': ('Features', 'Vipengele'),
          'solutions': ('Solutions', 'Suluhisho'), 'hardware': ('Hardware', 'Vifaa'),
          'blog': ('Journal', 'Makala')}


def language_path(path, language):
    return path + '?lang=' + language


def absolute(request, path):
    if settings.SITE_URL:
        return urljoin(settings.SITE_URL.rstrip('/') + '/', path)
    return request.build_absolute_uri(path)


def route_name(request):
    match = getattr(request, 'resolver_match', None)
    return match.url_name if match else None


def seo_links(request, language):
    route = route_name(request)
    indexable = route in PUBLIC_PAGES or route in DETAIL_PARENTS
    filtered = route in ('blog', 'help') and bool(request.GET.get('q', '').strip())
    if not indexable or filtered:
        return {'canonical_url': '', 'seo_alternates': [], 'seo_noindex': True}
    links = {code: absolute(request, language_path(request.path, code))
             for code in ('en', 'sw')}
    return {'canonical_url': links[language], 'seo_alternates': [
        {'language': 'en', 'url': links['en']},
        {'language': 'sw', 'url': links['sw']},
        {'language': 'x-default', 'url': links['en']},
    ], 'seo_noindex': False}


def structured_data(context):
    request = context.get('request')
    if not request or context.get('seo_noindex') or not context.get('canonical_url'):
        return ''
    route = route_name(request)
    language = context.get('lang', 'en')
    home = absolute(request, '/')
    org = 'https://worldlinksecurity.co.tz/#organization'
    site = home + '#website'
    app = home + '#application'
    company = {'@type': 'Organization', '@id': org,
               'name': 'World Link Security Systems',
               'url': 'https://worldlinksecurity.co.tz/',
               'logo': absolute(request, context['company_logo_url'])}
    if context.get('contact_email'):
        company['email'] = context['contact_email']
    profiles = [item['url'] for item in context.get('social_links', [])]
    if profiles:
        company['sameAs'] = profiles
    website = {'@type': 'WebSite', '@id': site, 'name': 'WorldLink Hotspot Cloud',
               'alternateName': ['WorldLink Hotspot', 'WL Hotspot Cloud'],
               'url': home, 'inLanguage': ['en', 'sw'], 'publisher': {'@id': org}}
    graph = [company, website]
    if route in ('home', 'platform', 'pricing'):
        software = {'@type': 'SoftwareApplication', '@id': app,
                    'name': 'WorldLink Hotspot Cloud',
                    'url': absolute(request, language_path(reverse('platform'), language)),
                    'applicationCategory': 'BusinessApplication',
                    'operatingSystem': 'Web browser',
                    'image': absolute(request, context['brand_logo_url']),
                    'provider': {'@id': org}}
        # Only mark up a price that appears on the pricing page.
        if route == 'pricing':
            plans = list(context.get('plans') or [])
            price = plans[0].price_tzs if plans else 20000
            if price is not None:
                software['offers'] = {'@type': 'Offer', 'price': price,
                    'priceCurrency': 'TZS', 'url': context['canonical_url'],
                    'priceSpecification': {'@type': 'UnitPriceSpecification',
                        'price': price, 'priceCurrency': 'TZS', 'billingDuration': 'P1M'}}
        graph.append(software)
    if route != 'home':
        idx = int(language == 'sw')
        crumbs = [(LABELS['home'][idx], absolute(request, language_path('/', language)))]
        parent = DETAIL_PARENTS.get(route)
        if parent:
            crumbs.append((LABELS[parent][idx], absolute(request, language_path(reverse(parent), language))))
        title = context.get('page_title') or context.get('seo_title') or route.replace('_', ' ').title()
        crumbs.append((str(title), context['canonical_url']))
        graph.append({'@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': i, 'name': name, 'item': url}
            for i, (name, url) in enumerate(crumbs, 1)]})
    # Prevent editable CMS content from closing the script element.
    payload = json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=True)
    payload = payload.replace('<', '\\u003c').replace('>', '\\u003e').replace('&', '\\u0026')
    return mark_safe('<script type="application/ld+json">' + payload + '</script>')
