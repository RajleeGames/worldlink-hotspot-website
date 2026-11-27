import hashlib
from .models import ContentText

def text_key(en): return hashlib.sha256(en.encode('utf-8')).hexdigest()

def text_overrides(request):
    if not hasattr(request, '_wl_text_overrides'):
        request._wl_text_overrides = {r.key: r for r in ContentText.objects.exclude(text_en='', text_sw='')}
    return request._wl_text_overrides

def translate(en, sw, language, overrides):
    row = overrides.get(text_key(en))
    if row:
        override = row.text_sw if language == 'sw' else row.text_en
        if override: return override
    return sw if language == 'sw' else en

def localized_page(slug, language, overrides):
    from .content import PAGES
    en, sw = PAGES[slug]['en'], PAGES[slug]['sw']
    tr = lambda a,b: translate(a,b,language,overrides)
    return {'title':tr(en['title'],sw['title']), 'intro':tr(en['intro'],sw['intro']),
            'sections':[(tr(a,c),tr(b,d)) for (a,b),(c,d) in zip(en['sections'],sw['sections'])]}
