from .content import PAGES

# Order matches the existing bilingual feature and solution collections.
DETAILS = {
 'features': [
 ('vouchers', 'ticket', 'Define package duration and price|Issue a voucher for a customer|Monitor expiry on supported equipment', 'Weka muda na bei ya kifurushi|Toa vocha kwa mteja|Fuatilia muda wa vocha kwenye vifaa vinavyofaa'),
 ('mobile-money', 'payment', 'Choose available payment channels|Wait for verified transaction confirmation|Activate access and retain a transaction record', 'Chagua njia za malipo zinazopatikana|Subiri uthibitisho wa malipo|Ruhusu matumizi na hifadhi rekodi ya malipo'),
 ('customer-sessions', 'wifi', 'Review active sessions|Check remaining access time|Investigate connection issues with the network team', 'Angalia miunganisho hai|Kagua muda uliobaki|Chunguza matatizo ya muunganisho na timu ya mtandao'),
 ('sales-expenses', 'chart', 'Review recorded sales|Record operating expenses|Compare earnings and costs before requesting a withdrawal', 'Angalia mauzo yaliyorekodiwa|Rekodi gharama za uendeshaji|Linganisha mapato na gharama kabla ya kuomba kutoa fedha'),
 ('cloud-access', 'cloud', 'Sign in to your business workspace|Review business activity remotely|Keep account access secure', 'Ingia kwenye akaunti ya biashara|Fuatilia shughuli za biashara kwa mbali|Linda akaunti yako'),
 ('multi-location', 'network', 'List the sites and equipment you plan to manage|Confirm compatible controller configurations|Plan your expansion with our team', 'Orodhesha maeneo na vifaa|Thibitisha usanidi wa controller|Panga upanuzi na timu yetu'),
 ],
 'solutions': [
 ('wifi-entrepreneurs', 'wifi', 'Plan coverage and internet capacity|Set affordable time-based packages|Review daily sales and customer sessions', 'Panga eneo na uwezo wa intaneti|Weka vifurushi vya muda kwa bei nafuu|Angalia mauzo na matumizi ya kila siku'),
 ('hotels-guesthouses', 'network', 'Separate guest access from internal networks|Choose packages for different stay durations|Confirm equipment and coverage', 'Tenganisha mtandao wa wageni na wa ndani|Chagua vifurushi kulingana na muda wa kukaa|Thibitisha vifaa na eneo la mtandao'),
 ('cafes-restaurants', 'ticket', 'Plan Wi-Fi coverage for seating areas|Choose clear package durations|Help visitors connect through the portal', 'Panga mtandao katika maeneo ya kukaa|Chagua muda wa vifurushi|Wasaidie wageni kuunganisha kupitia ukurasa wa Wi-Fi'),
 ('student-residences', 'cloud', 'Estimate simultaneous users|Offer suitable access durations|Monitor demand and plan capacity', 'Kadiria watumiaji kwa wakati mmoja|Toa vifurushi vya muda unaofaa|Fuatilia mahitaji na panga uwezo wa mtandao'),
 ('commercial-spaces', 'network', 'Identify visitor and staff requirements|Plan network separation with your installer|Confirm access policies and hardware', 'Tambua mahitaji ya wageni na wafanyakazi|Panga utenganishaji wa mtandao na fundi|Thibitisha sera za matumizi na vifaa'),
 ]
}

def entries(group, language, overrides=None):
    if group not in DETAILS:
        return []
    from .cms import localized_page, translate
    overrides = overrides or {}
    sections = localized_page(group,language,overrides)['sections']
    return [{'slug':slug,'icon':icon,'title':title,'description':desc,
             'steps':[translate(a,b,language,overrides) for a,b in zip(en.split('|'),sw.split('|'))]}
            for (slug,icon,en,sw),(title,desc) in zip(DETAILS[group],sections)]
