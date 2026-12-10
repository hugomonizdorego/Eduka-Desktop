#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Hugo Moniz do Rego and the Edukasaun OS contributors
"""Translation services for the Translation tab of Eduka-Norra (1.2.8).

The text goes to a translation service the person chooses, not to an AI:

    google     Google Translate. Without a key: the web address of Google
               Translate that free programs use (translate.googleapis.com,
               "gtx", as translate-shell and Crow Translate); with a key of
               the school: the Cloud Translation API (v2).
    bing       Microsoft Bing Translator. Without a key: the page of
               bing.com/translator gives its tokens, then ttranslatev3 (as
               translate-shell); with a key and region of the school:
               Microsoft Translator (Azure, v3).
    deepl      DeepL, with a key (the free plan too).
    libre      LibreTranslate on a server of the school (or one with a key).

Tetun is known by Google Translate; the others say when they do not know a
language. Keys are kept like the keys of the AI services, in
~/.config/eduka-norra/keys/<service>, a file only the account can read.
Only the standard library is used; Eduka-Norra calls translate() in a
thread. Every error is a TranslateError with a short reason.
"""
import http.cookiejar
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request

USER_AGENT = ('Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) '
              'Chrome/124.0 Safari/537.36 Eduka-Norra/1.2.10')
PROVIDERS = (('google', 'Google Translate'), ('bing', 'Microsoft Bing Translator'), ('deepl', 'DeepL (a key)'),
             ('libre', 'LibreTranslate (a server of the school)'))
NAMES = {'google': 'Google Translate', 'bing': 'Microsoft Bing Translator', 'deepl': 'DeepL',
         'libre': 'LibreTranslate'}
# The keys of the services (eduka_norra_ai keeps them): Google Cloud,
# Microsoft Translator (Azure), DeepL and LibreTranslate.
KEYS = {'google': 'google_translate', 'bing': 'microsoft_translator', 'deepl': 'deepl', 'libre': 'libretranslate'}
LANGUAGES = (('tet', 'Tetun'), ('pt', 'Portuguese'), ('en', 'English'), ('id', 'Indonesian'), ('ms', 'Malay'),
             ('tl', 'Filipino'), ('es', 'Spanish'), ('fr', 'French'), ('de', 'German'), ('it', 'Italian'),
             ('nl', 'Dutch'), ('ru', 'Russian'), ('ar', 'Arabic'), ('hi', 'Hindi'), ('th', 'Thai'),
             ('vi', 'Vietnamese'), ('zh', 'Chinese (simplified)'), ('zh-TW', 'Chinese (traditional)'),
             ('ja', 'Japanese'), ('ko', 'Korean'))
LANGUAGE_NAMES = dict(LANGUAGES)
# Codes of each service where they differ from the list above (None: the
# service does not know the language). Portuguese in Timor-Leste is the one
# of Portugal.
CODES = {
    'google': {'zh': 'zh-CN', 'zh-TW': 'zh-TW'},
    'bing': {'pt': 'pt-pt', 'zh': 'zh-Hans', 'zh-TW': 'zh-Hant', 'tl': 'fil', 'tet': None},
    'deepl': {'pt': 'PT-PT', 'en': 'EN-GB', 'zh': 'ZH-HANS', 'zh-TW': 'ZH-HANT', 'tet': None},
    'libre': {'zh': 'zh-Hans', 'zh-TW': 'zh-Hant', 'tet': None},
}
GOOGLE_WEB = 'https://translate.googleapis.com/translate_a/single'
GOOGLE_API = 'https://translation.googleapis.com/language/translate/v2'
BING_PAGE = 'https://www.bing.com/translator'
BING_TRANSLATE = 'https://www.bing.com/ttranslatev3'
MICROSOFT_API = 'https://api.cognitive.microsofttranslator.com/translate'
DEEPL_FREE = 'https://api-free.deepl.com/v2/translate'
DEEPL_PRO = 'https://api.deepl.com/v2/translate'
MAX_CHARS = 5000
_BING = {}                                   # tokens of bing.com/translator (an hour)


class TranslateError(Exception):
    """reason: 'offline', 'busy', 'key', 'language', 'server' or a text."""


def code_for(provider, lang):
    """The code of a language for a service; None when it does not know it."""
    table = CODES.get(provider, {})
    return table[lang] if lang in table else lang


def _read_key(provider):
    try:
        import eduka_norra_ai as nai
        return nai.read_key(KEYS[provider])
    except Exception:
        return ''


def _open(req, timeout=20, opener=None):
    try:
        with (opener.open(req, timeout=timeout) if opener else urllib.request.urlopen(req, timeout=timeout)) as r:
            return r.geturl(), r.read(2_000_000)
    except urllib.error.HTTPError as e:
        if e.code in (401, 403):
            raise TranslateError('key')
        if e.code == 429:
            raise TranslateError('busy')
        if e.code == 456:                    # DeepL: the characters of the month are used up
            raise TranslateError('busy')
        if e.code >= 500:
            raise TranslateError('server')
        try:
            body = e.read(4000).decode('utf-8', 'replace')
        except Exception:
            body = ''
        raise TranslateError(f'HTTP {e.code} {body[:160]}'.strip())
    except (urllib.error.URLError, OSError):
        raise TranslateError('offline')


def _json(raw):
    try:
        return json.loads(raw.decode('utf-8', 'replace'))
    except ValueError:
        raise TranslateError('server')


# ---------------------------------------------------------------- Google
def _google(text, target, source):
    key = _read_key('google')
    if key:
        body = urllib.parse.urlencode({'q': text, 'target': target, 'format': 'text',
                                       **({'source': source} if source != 'auto' else {})}).encode()
        req = urllib.request.Request(GOOGLE_API + '?key=' + urllib.parse.quote(key), data=body,
                                     headers={'User-Agent': USER_AGENT})
        data = _json(_open(req)[1])
        t = ((data.get('data') or {}).get('translations') or [{}])[0]
        return t.get('translatedText', ''), t.get('detectedSourceLanguage', source)
    params = urllib.parse.urlencode({'client': 'gtx', 'sl': source, 'tl': target, 'dt': 't'})
    body = urllib.parse.urlencode({'q': text}).encode()
    for attempt in range(2):
        req = urllib.request.Request(GOOGLE_WEB + '?' + params, data=body,
                                     headers={'User-Agent': USER_AGENT,
                                              'Content-Type': 'application/x-www-form-urlencoded;charset=utf-8'})
        url, raw = _open(req)
        if '/sorry/' not in url and raw.lstrip()[:1] == b'[':
            data = _json(raw)
            out = ''.join(seg[0] for seg in (data[0] or []) if isinstance(seg, list) and seg and seg[0])
            return out, (data[2] if len(data) > 2 and isinstance(data[2], str) else source)
        time.sleep(1.5)                      # Google asks for a pause ("sorry"): once more
    raise TranslateError('busy')


# ---------------------------------------------------------------- Microsoft
def _bing_tokens(opener):
    have = _BING.get('tokens')
    if have and time.time() - have['time'] < 3000:
        return have
    req = urllib.request.Request(BING_PAGE, headers={'User-Agent': USER_AGENT, 'Accept-Language': 'en'})
    html = _open(req, opener=opener)[1].decode('utf-8', 'replace')
    ig = re.search(r'IG:"([0-9A-Za-z]+)"', html)
    iid = re.search(r'data-iid="([^"]+)"', html)
    helper = re.search(r'params_AbusePreventionHelper\s*=\s*\[\s*(\d+)\s*,\s*"([^"]+)"', html)
    if not (ig and helper):
        raise TranslateError('server')
    have = {'time': time.time(), 'ig': ig.group(1), 'iid': iid.group(1) if iid else 'translator.5028',
            'key': helper.group(1), 'token': helper.group(2)}
    _BING['tokens'] = have
    return have


def _bing(text, target, source):
    key = _read_key('bing')
    if key:
        region = ''
        if ':' in key:                       # "key:region" (the region of the Azure resource)
            key, region = key.split(':', 1)
        params = {'api-version': '3.0', 'to': target, **({'from': source} if source != 'auto' else {})}
        headers = {'Ocp-Apim-Subscription-Key': key, 'Content-Type': 'application/json', 'User-Agent': USER_AGENT}
        if region:
            headers['Ocp-Apim-Subscription-Region'] = region
        req = urllib.request.Request(MICROSOFT_API + '?' + urllib.parse.urlencode(params),
                                     data=json.dumps([{'Text': text}]).encode('utf-8'), headers=headers)
        data = _json(_open(req)[1])
        first = data[0] if isinstance(data, list) and data else {}
        out = ((first.get('translations') or [{}])[0]).get('text', '')
        return out, ((first.get('detectedLanguage') or {}).get('language') or source)
    if 'jar' not in _BING:
        _BING['jar'] = http.cookiejar.CookieJar()
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(_BING['jar']))
    for attempt in range(2):
        t = _bing_tokens(opener)
        body = urllib.parse.urlencode({'fromLang': 'auto-detect' if source == 'auto' else source, 'to': target,
                                       'text': text, 'token': t['token'], 'key': t['key']}).encode()
        url = f"{BING_TRANSLATE}?isVertical=1&&IG={t['ig']}&IID={t['iid']}.1"
        req = urllib.request.Request(url, data=body, headers={
            'User-Agent': USER_AGENT, 'Content-Type': 'application/x-www-form-urlencoded', 'Referer': BING_PAGE})
        data = _json(_open(req, opener=opener)[1])
        if isinstance(data, list) and data:
            first = data[0]
            out = ((first.get('translations') or [{}])[0]).get('text', '')
            if out:
                return out, ((first.get('detectedLanguage') or {}).get('language') or source)
        _BING.pop('tokens', None)            # old tokens ("statusCode": 205): fetch new ones once
    raise TranslateError('server')


# ---------------------------------------------------------------- DeepL
def _deepl(text, target, source):
    key = _read_key('deepl')
    if not key:
        raise TranslateError('key')
    url = DEEPL_FREE if key.endswith(':fx') else DEEPL_PRO
    body = {'text': [text], 'target_lang': target.upper()}
    if source != 'auto':
        body['source_lang'] = source.split('-')[0].upper()
    req = urllib.request.Request(url, data=json.dumps(body).encode('utf-8'), headers={
        'Authorization': 'DeepL-Auth-Key ' + key, 'Content-Type': 'application/json', 'User-Agent': USER_AGENT})
    try:
        data = _json(_open(req)[1])
    except TranslateError as e:
        # DeepL says which languages it does not know ("target_lang" not supported).
        if str(e).startswith('HTTP 400') and 'lang' in str(e):
            raise TranslateError('language')
        raise
    t = (data.get('translations') or [{}])[0]
    return t.get('text', ''), str(t.get('detected_source_language', source)).lower()


# ---------------------------------------------------------------- LibreTranslate
def _libre(text, target, source, server):
    server = str(server or '').strip().rstrip('/')
    if not server.startswith(('http://', 'https://')):
        raise TranslateError('the address of the LibreTranslate server is missing')
    body = {'q': text, 'source': source, 'target': target, 'format': 'text'}
    key = _read_key('libre')
    if key:
        body['api_key'] = key
    req = urllib.request.Request(server + '/translate', data=json.dumps(body).encode('utf-8'),
                                 headers={'Content-Type': 'application/json', 'User-Agent': USER_AGENT})
    data = _json(_open(req)[1])
    if data.get('error'):
        raise TranslateError(str(data['error'])[:160])
    detected = data.get('detectedLanguage') or {}
    return data.get('translatedText', ''), (detected.get('language') if isinstance(detected, dict) else '') or source


# ---------------------------------------------------------------- the one call
def translate(text, target, source='auto', provider='google', server=''):
    """(translation, the language of the text) or TranslateError."""
    text = str(text or '').strip()[:MAX_CHARS]
    if not text:
        return '', source
    if provider not in NAMES:
        provider = 'google'
    tgt = code_for(provider, target)
    if not tgt:
        raise TranslateError('language')
    src = 'auto' if source in ('', 'auto') else (code_for(provider, source) or 'auto')
    if provider == 'google':
        return _google(text, tgt, src)
    if provider == 'bing':
        return _bing(text, tgt, src)
    if provider == 'deepl':
        return _deepl(text, tgt, src)
    return _libre(text, tgt, src, server)


def web_page(text, target, provider='google', server=''):
    """The page of the service with the text, for the web browser."""
    q = urllib.parse.quote(str(text or '')[:MAX_CHARS])
    server = str(server or '').strip().rstrip('/')
    if provider == 'libre' and server.startswith(('http://', 'https://')) and code_for('libre', target):
        return f"{server}/?source=auto&target={urllib.parse.quote(code_for('libre', target))}&q={q}"
    if provider == 'bing':
        return f"https://www.bing.com/translator?from=auto&to={urllib.parse.quote(code_for('bing', target) or 'en')}&text={q}"
    if provider == 'deepl':
        return f"https://www.deepl.com/translator#auto/{(code_for('deepl', target) or 'en').lower()}/{q}"
    return f"https://translate.google.com/?sl=auto&tl={urllib.parse.quote(code_for('google', target))}&text={q}&op=translate"


if __name__ == '__main__':
    import sys
    if len(sys.argv) < 3:
        print('usage: eduka_translate.py TARGET TEXT… [--provider google|bing|deepl|libre]', file=sys.stderr)
        sys.exit(2)
    args = sys.argv[1:]
    prov = 'google'
    if '--provider' in args:
        i = args.index('--provider'); prov = args[i + 1]; del args[i:i + 2]
    try:
        out, lang = translate(' '.join(args[1:]), args[0], provider=prov)
        print(f'[{lang}] {out}')
    except TranslateError as e:
        print('error:', e, file=sys.stderr); sys.exit(1)
