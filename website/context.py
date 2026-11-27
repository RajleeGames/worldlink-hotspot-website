from django.conf import settings
from .models import SiteSettings, PageSEO, DetailMedia
from .cms import text_overrides
from django.templatetags.static import static


def site_context(request):
    lang = 'sw' if request.GET.get('lang') == 'sw' else 'en' if request.GET.get('lang') == 'en' else request.session.get('language', 'en')
    lang = 'sw' if lang == 'sw' else 'en'
    if request.GET.get('lang') in ('en', 'sw') and request.session.get('language') != lang:
        request.session['language'] = lang
    obj = SiteSettings.objects.first()

    def get(field, default=''):
        return (getattr(obj, field, '') if obj else '') or default

    def file_url(field):
        f = getattr(obj, field, None) if obj else None
        return getattr(f, 'url', '') if f else ''

    params = request.GET.copy()
    params['lang'] = 'sw' if lang == 'en' else 'en'
    wa = ''.join(c for c in get('whatsapp', settings.CONTACT_WHATSAPP) if c in '0123456789')
    socials = [
        {'key': key, 'name': name, 'url': get(key + '_url')}
        for key, name in [('facebook', 'Facebook'), ('instagram', 'Instagram'), ('x', 'X'), ('linkedin', 'LinkedIn'), ('youtube', 'YouTube'), ('tiktok', 'TikTok')]
        if get(key + '_url').startswith(('https://', 'http://'))
    ]
    media = {
        'hero_background_image': file_url('hero_background_image'),
        'hero_card_image': file_url('hero_card_image'),
        'network_left_image': file_url('network_left_image'),
        'network_core_image': file_url('network_core_image'),
        'network_right_image': file_url('network_right_image'),
        'story_image_one': file_url('story_image_one'),
        'story_image_two': file_url('story_image_two'),
        'story_image_three': file_url('story_image_three'),
        'hardware_showcase_image': file_url('hardware_showcase_image'),
        'final_cta_image': file_url('final_cta_image'),
        'footer_background_image': file_url('footer_background_image'),
    }
    shop = get('shop_url', 'https://worldlinksecurity.co.tz/shop/')
    network_shop = ('https://worldlinksecurity.co.tz/shop/?category=networking-wifi&section=hardware'
                    if shop.rstrip('/') == 'https://worldlinksecurity.co.tz/shop' else shop)
    seo = PageSEO.objects.filter(path=request.path).first()
    def absolute_media(url):
        if not url: return ''
        return request.build_absolute_uri(url) if not settings.SITE_URL else settings.SITE_URL + url if url.startswith('/') else url
    share = (seo.share_image.url if seo and seo.share_image else file_url('social_share_image')) or static('images/hotspot-logo.png')
    return {
        'cms_texts': text_overrides(request),
        'detail_media_map': {r.slug:r for r in DetailMedia.objects.all()},
        'brand_logo_url': file_url('brand_logo') or static('images/hotspot-logo.png'),
        'brand_symbol_url': file_url('brand_symbol') or static('images/hotspot-symbol.png'),
        'brand_favicon_url': file_url('brand_favicon') or file_url('brand_symbol') or static('images/hotspot-favicon.png'),
        'company_logo_url': file_url('company_logo') or static('images/parent-company-logo.png'),
        'seo_title': (getattr(seo,'title_'+lang) or seo.title_en) if seo else '',
        'seo_description': (getattr(seo,'description_'+lang) or seo.description_en) if seo else '',
        'seo_share_image': absolute_media(share),
        'search_verification': get('search_verification'),
        'analytics_enabled': bool(obj and obj.analytics_enabled),
        'hero_video_url': obj.hero_video.url if obj and obj.hero_video else '',
        'hero_video_enabled': obj.hero_video_enabled if obj else True,
        'site_media': media,
        'site_settings_obj': obj,
        'social_links': socials,
        'lang': lang,
        'language_url': request.path + '?' + params.urlencode(),
        'site_title': get('title_' + lang, get('title_en', '')),
        'site_description': get('description_' + lang, get('description_en', '')),
        'announcement': get('announcement_' + lang, get('announcement_en', '')),
        'register_url': get('register_url', settings.HOTSPOT_REGISTER_URL),
        'login_url': get('login_url', settings.HOTSPOT_LOGIN_URL),
        'shop_url': shop,
        'network_shop_url': network_shop,
        'about_building_image_url': file_url('about_building_image'),
        'about_space_image_url': file_url('about_space_image'),
        'how_site_image_url': file_url('how_site_image'),
        'how_customer_image_url': file_url('how_customer_image'),
        'company_background_image_url': file_url('company_background_image'),
        'payment_hero_image_url': file_url('payment_hero_image'),
        'payment_business_image_url': file_url('payment_business_image'),
        'platform_image_url': file_url('platform_image'),
        'contact_image_url': file_url('contact_image'),
        'platform_screenshot_url': file_url('platform_screenshot'),
        'about_image_url': file_url('about_image'),
        'contact_email': get('email', settings.CONTACT_EMAIL),
        'whatsapp_url': ('https://wa.me/' + wa) if wa else '',
        'canonical_url': (settings.SITE_URL + request.path) if settings.SITE_URL else '',
        'site_url': settings.SITE_URL,
    }
