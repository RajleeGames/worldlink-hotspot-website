"""Beem Africa transport, adapted from the parent company's public source.
No live requests are made until INQUIRY_SMS_ENABLED is true and a worker runs.
"""
import base64
import json
import re
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request, build_opener, HTTPRedirectHandler
from django.conf import settings


class BeemError(RuntimeError):
    pass


class BeemUncertain(BeemError):
    """Provider may have accepted the request; do not retry automatically."""


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def normalize_phone(raw):
    value = str(raw or '').strip()
    if not value:
        return ''
    if not re.fullmatch(r'\+?[0-9 ()-]+', value):
        raise ValueError('Invalid phone format')
    digits = re.sub(r'[^0-9]', '', value)
    if digits.startswith('00'):
        digits = digits[2:]
    if re.fullmatch(r'0[67][0-9]{8}', digits):
        digits = '255' + digits[1:]
    elif re.fullmatch(r'[67][0-9]{8}', digits):
        digits = '255' + digits
    # Limit this public SMS form to Tanzania mobile numbers.
    if not re.fullmatch(r'255[67][0-9]{8}', digits):
        raise ValueError('Invalid Tanzanian mobile number')
    return digits


def send_sms(phone, message):
    if not settings.INQUIRY_SMS_ENABLED:
        raise BeemError('SMS disabled')
    if not (settings.BEEM_API_KEY.strip() and settings.BEEM_SECRET_KEY.strip()):
        raise BeemError('Beem credentials missing')
    endpoint = urlsplit(settings.BEEM_API_URL_SEND)
    if endpoint.scheme != 'https' or endpoint.hostname != 'apisms.beem.africa' or endpoint.username or endpoint.password or endpoint.port not in (None,443):
        raise BeemError('Invalid Beem endpoint')
    sender = settings.BEEM_SENDER_ID.strip()
    if not sender or len(sender)>11 or not re.fullmatch(r'[A-Za-z0-9 ]+',sender):
        raise BeemError('Invalid Beem sender ID')
    dest = normalize_phone(phone)
    if not dest or not message or len(message)>160:
        raise BeemError('Invalid SMS payload')
    token = base64.b64encode(f'{settings.BEEM_API_KEY}:{settings.BEEM_SECRET_KEY}'.encode()).decode('ascii')
    payload = {'source_addr':sender,'encoding':0,'schedule_time':'','message':message,'recipients':[{'recipient_id':1,'dest_addr':dest}]}
    req = Request(settings.BEEM_API_URL_SEND, data=json.dumps(payload).encode(), headers={'Authorization':'Basic '+token,'Content-Type':'application/json','Accept':'application/json','User-Agent':'WorldLinkHotspotCloud/1.0'}, method='POST')
    try:
        with build_opener(NoRedirect()).open(req, timeout=settings.BEEM_REQUEST_TIMEOUT) as response:
            status = response.status
            raw = response.read(65536)
    except HTTPError as exc:
        if exc.code >=500 or exc.code in (408,429):
            raise BeemUncertain(f'Beem HTTP {exc.code}') from None
        raise BeemError(f'Beem HTTP {exc.code}') from None
    except (URLError, OSError, TimeoutError):
        raise BeemUncertain('Beem connection error; verify provider records') from None
    try:
        data = json.loads(raw)
    except (ValueError, UnicodeError):
        raise BeemUncertain('Invalid provider response') from None
    if not isinstance(data,dict) or not 200 <= status < 300:
        raise BeemUncertain('Unexpected provider response')
    if data.get('successful') is False:
        raise BeemError('Beem rejected request')
    if data.get('successful') is not True:
        raise BeemUncertain('Beem acceptance not confirmed')
    ref = str(data.get('request_id') or data.get('requestId') or '')
    return ref[:120] if re.fullmatch(r'[A-Za-z0-9._:-]*',ref) else ''
