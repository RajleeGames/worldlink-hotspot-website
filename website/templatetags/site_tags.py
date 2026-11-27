from django import template
register=template.Library()
@register.simple_tag(takes_context=True)
def tr(context,en,sw):
    from website.cms import translate
    return translate(en,sw,context.get('lang','en'),context.get('cms_texts') or {})
@register.simple_tag(takes_context=True)
def local(context,obj,field):
    return getattr(obj,field+'_'+context.get('lang','en'),'') or getattr(obj,field+'_en','')
@register.filter
def lines(value): return [s.strip() for s in (value or '').splitlines() if s.strip()]
@register.filter
def comma(value): return format(value,',') if value is not None else ''


from django.conf import settings
from django.templatetags.static import static
@register.simple_tag(takes_context=True)
def eap_photo(context, kind='front'):
    media = context.get('site_media') or {}
    upload = media.get('hardware_showcase_image') if kind in ('front','pole') else None
    if upload:
        return upload
    names = {'front':'eap225-front.jpg', 'angle':'eap225-angle.jpg', 'pole':'eap225-front.jpg', 'wall':'eap225-angle.jpg'}
    relative = 'images/photos/' + names.get(kind, names['front'])
    return static(relative) if (settings.BASE_DIR/'static'/relative).is_file() else static('images/eap225-illustration.svg')
@register.simple_tag(takes_context=True)
def hardware_photo(context, device):
    if device.image:
        return device.image.url
    name = device.name.casefold()
    if 'eap225' in name and 'outdoor' in name:
        upload = (context.get('site_media') or {}).get('hardware_showcase_image')
        if upload:
            return upload
        filename = 'eap225-front.jpg'
    elif 'eap110' in name and 'outdoor' in name:
        filename = 'eap110-outdoor.jpg'
    elif 'rb750gr3' in name or name.strip() == 'mikrotik hex':
        filename = 'mikrotik-hex.webp'
    else:
        return ''
    path = 'images/photos/' + filename
    return static(path) if (settings.BASE_DIR/'static'/path).is_file() else ''

@register.simple_tag
def hardware_specs(device):
    name = device.name.casefold()
    if 'eap225' in name and 'outdoor' in name:
        return 'https://www.omadanetworks.com/en/business-networking/omada-wifi-outdoor/eap225-outdoor/'
    if 'eap110' in name and 'outdoor' in name:
        return 'https://www.tp-link.com/my/business-networking/omada-sdn-access-point/eap110-outdoor/v1/'
    if 'rb750gr3' in name or name.strip() == 'mikrotik hex':
        return 'https://mikrotik.com/product/RB750Gr3'
    return ''

@register.filter
def is_eap225(name):
    return 'eap225-outdoor' in name.lower().replace(' ','-')
@register.simple_tag(takes_context=True)
def story_alt(context,slug):
    record=(context.get('detail_media_map') or {}).get(slug)
    if record:
        alt=getattr(record,'alt_'+context.get('lang','en')) or record.alt_en
        if alt: return alt
    return tr(context,'Illustrative business environment','Mfano wa mazingira ya biashara')

@register.simple_tag(takes_context=True)
def story_photo(context,slug):
    record=(context.get('detail_media_map') or {}).get(slug)
    if record and record.image: return record.image.url
    if slug == 'wifi-entrepreneurs' and (settings.BASE_DIR/'static/images/photos/cafe-work.jpg').is_file():
        return static('images/photos/cafe-work.jpg')
    photos={'wifi-entrepreneurs':'outdoor-hospitality','hotels-guesthouses':'guesthouse','cafes-restaurants':'cafe','student-residences':'study','commercial-spaces':'workspace','vouchers':'desk','mobile-money':'desk','customer-sessions':'study','sales-expenses':'workspace','cloud-access':'workspace','multi-location':'guesthouse'}
    return static('images/photos/'+photos.get(slug,'workspace')+'.webp')


@register.simple_tag(takes_context=True)
def seo_structured_data(context):
    from website.seo import structured_data
    return structured_data(context)
