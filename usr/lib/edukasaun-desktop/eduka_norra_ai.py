#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Hugo Moniz do Rego and the Edukasaun OS contributors
"""More AI services for the AI chat and translation of Eduka-Norra (1.2.7).

Before 1.2.7 Eduka-Notch knew Claude (eduka_notch_claude, the official
Anthropic library) and Ollama (eduka_notch_ollama). Eduka-Norra adds:

    openai      ChatGPT through the OpenAI API (api.openai.com)
    gemini      Gemini through the Gemini API of Google
                (generativelanguage.googleapis.com)
    compatible  any server that speaks the OpenAI API (a school server,
                LocalAI, vLLM, LM Studio, OpenRouter …): its address ends
                with /v1

1.2.8 adds two more that speak the OpenAI API:

    deepseek    DeepSeek (api.deepseek.com)
    grok        Grok through the xAI API (api.x.ai)

and keeps the keys of the translation services (eduka_translate).

The answers stream in (Server-Sent Events). Each service has its own key in
~/.config/eduka-norra/keys/<service>, a file only the account can read
(never in panel.json or a backup); only the address chosen is contacted.

The tokens every answer used are counted per day in
~/.config/eduka-norra/ai-usage.json for the "AI usage" tab, with the limits
the service reports in its answer (OpenAI: x-ratelimit-* headers).

Only the standard library is used; Eduka-Norra calls this in a thread.
"""
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

NORRA_DIR = Path(os.environ.get('XDG_CONFIG_HOME') or Path.home()/'.config')/'eduka-norra'
KEY_DIR = NORRA_DIR/'keys'
USAGE_FILE = NORRA_DIR/'ai-usage.json'
OPENAI_URL = 'https://api.openai.com/v1'
GEMINI_URL = 'https://generativelanguage.googleapis.com/v1beta'
DEEPSEEK_URL = 'https://api.deepseek.com'
XAI_URL = 'https://api.x.ai/v1'
# The services that speak the OpenAI API with a key: address, first model.
OPENAI_LIKE = {'openai': (OPENAI_URL, 'gpt-4o-mini'), 'deepseek': (DEEPSEEK_URL, 'deepseek-chat'),
               'grok': (XAI_URL, 'grok-4')}
SERVICES = ('openai', 'gemini', 'compatible', 'github', 'deepseek', 'grok',
            # 1.2.8: the keys of the translation services (eduka_translate)
            'google_translate', 'microsoft_translator', 'deepl', 'libretranslate')
USER_AGENT = 'Eduka-Norra/1.2.10 (Edukasaun Desktop Suite)'


# ---------------------------------------------------------------- keys
def read_key(service):
    if service not in SERVICES:
        return ''
    try:
        return (KEY_DIR/service).read_text(encoding='utf-8').strip()[:600]
    except OSError:
        return ''


def write_key(service, value):
    """Keep a key in a file only this account can read ('' removes it)."""
    if service not in SERVICES:
        return False
    value = ''.join(str(value or '').split())[:600]
    path = KEY_DIR/service
    try:
        if not value:
            path.unlink(missing_ok=True)
            return True
        KEY_DIR.mkdir(parents=True, exist_ok=True)
        os.chmod(KEY_DIR, 0o700)
        tmp = path.with_name(path.name + '.tmp')
        fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC | getattr(os, 'O_NOFOLLOW', 0), 0o600)
        with os.fdopen(fd, 'w', encoding='utf-8') as f:
            f.write(value + '\n')
        os.chmod(tmp, 0o600)
        os.replace(tmp, path)
        return True
    except OSError:
        return False


# ---------------------------------------------------------------- usage
def record_usage(service, model, tokens_in=0, tokens_out=0, limits=None):
    """Count the tokens of one answer (today) and keep the last limits."""
    try:
        data = json.loads(USAGE_FILE.read_text(encoding='utf-8'))
        data = data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        data = {}
    day = time.strftime('%Y-%m-%d')
    days = data.setdefault('days', {})
    entry = days.setdefault(day, {}).setdefault(service, {'in': 0, 'out': 0, 'answers': 0})
    entry['in'] += int(tokens_in or 0); entry['out'] += int(tokens_out or 0); entry['answers'] += 1
    for old in sorted(days)[:-31]:
        days.pop(old, None)
    if limits:
        data.setdefault('limits', {})[service] = dict(limits, time=time.time(), model=str(model or ''))
    data.setdefault('models', {})[service] = str(model or '')
    try:
        NORRA_DIR.mkdir(parents=True, exist_ok=True)
        tmp = USAGE_FILE.with_name(USAGE_FILE.name + f'.{os.getpid()}.tmp')
        tmp.write_text(json.dumps(data, indent=1), encoding='utf-8')
        os.replace(tmp, USAGE_FILE)
    except OSError:
        pass


def read_usage():
    try:
        data = json.loads(USAGE_FILE.read_text(encoding='utf-8'))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


# ---------------------------------------------------------------- asking
def _error(e):
    code = getattr(e, 'code', None)
    if code in (401, 403):
        return 'key'
    if code == 404:
        return 'model'
    if code == 429:
        return 'busy'
    if code is not None and code >= 500:
        return 'server'
    if code is not None:
        try:
            body = json.loads(e.read(20000).decode('utf-8', 'replace'))
            msg = (body.get('error') or {}).get('message') if isinstance(body.get('error'), dict) else body.get('error')
            return 'request: ' + str(msg or code)[:200]
        except Exception:
            return f'request: HTTP {code}'
    return 'offline'


def _sse(response):
    """The JSON objects of a Server-Sent Events answer."""
    for raw in response:
        line = raw.decode('utf-8', 'replace').strip()
        if not line.startswith('data:'):
            continue
        data = line[5:].strip()
        if data == '[DONE]':
            break
        try:
            yield json.loads(data)
        except ValueError:
            continue


def ask(service, messages, system='', model='', url='', on_text=None, timeout=300):
    """Send a conversation; returns (answer, error) like eduka_notch_claude.
    messages: [{'role': 'user'|'assistant', 'content': text}]."""
    if service == 'gemini':
        return _ask_gemini(messages, system, model or 'gemini-2.0-flash', on_text, timeout)
    first_model = ''
    if service in OPENAI_LIKE:
        (base, first_model), key = OPENAI_LIKE[service], read_key(service)
        if not key:
            return '', 'key'
    elif service == 'compatible':
        base, key = str(url or '').strip().rstrip('/'), read_key('compatible')
        if not base.startswith(('http://', 'https://')):
            return '', 'request: ' + 'the address of the server is missing'
    else:
        return '', 'request: unknown service'
    body = {'model': model or first_model, 'stream': True,
            'messages': ([{'role': 'system', 'content': system}] if system else []) + list(messages)}
    if service in ('openai', 'deepseek'):
        body['stream_options'] = {'include_usage': True}
    headers = {'Content-Type': 'application/json', 'User-Agent': USER_AGENT, 'Accept': 'text/event-stream'}
    if key:
        headers['Authorization'] = 'Bearer ' + key
    req = urllib.request.Request(base + '/chat/completions', data=json.dumps(body).encode('utf-8'), headers=headers)
    parts, usage = [], {}
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            limits = {k[len('x-ratelimit-'):]: v for k, v in r.headers.items() if k.lower().startswith('x-ratelimit-')}
            for data in _sse(r):
                if data.get('usage'):
                    usage = data['usage']
                for choice in data.get('choices') or []:
                    piece = (choice.get('delta') or {}).get('content') or ''
                    if piece:
                        parts.append(piece)
                        if on_text is not None:
                            on_text(piece)
    except urllib.error.HTTPError as e:
        return ''.join(parts), _error(e)
    except (OSError, ValueError):
        return ''.join(parts), 'offline'
    record_usage(service, body['model'], usage.get('prompt_tokens', 0), usage.get('completion_tokens', 0),
                 {k.lower(): v for k, v in limits.items()} if limits else None)
    return ''.join(parts).strip(), ''


def _ask_gemini(messages, system, model, on_text, timeout):
    key = read_key('gemini')
    if not key:
        return '', 'key'
    contents = [{'role': 'model' if m['role'] == 'assistant' else 'user', 'parts': [{'text': m['content']}]}
                for m in messages]
    body = {'contents': contents}
    if system:
        body['systemInstruction'] = {'parts': [{'text': system}]}
    url = f"{GEMINI_URL}/models/{urllib.parse.quote(model, safe='.-_')}:streamGenerateContent?alt=sse"
    req = urllib.request.Request(url, data=json.dumps(body).encode('utf-8'),
                                 headers={'Content-Type': 'application/json', 'User-Agent': USER_AGENT,
                                          'x-goog-api-key': key})
    parts, usage = [], {}
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            for data in _sse(r):
                if data.get('usageMetadata'):
                    usage = data['usageMetadata']
                for cand in data.get('candidates') or []:
                    for part in (cand.get('content') or {}).get('parts') or []:
                        piece = part.get('text') or ''
                        if piece:
                            parts.append(piece)
                            if on_text is not None:
                                on_text(piece)
    except urllib.error.HTTPError as e:
        return ''.join(parts), _error(e)
    except (OSError, ValueError):
        return ''.join(parts), 'offline'
    record_usage('gemini', model, usage.get('promptTokenCount', 0), usage.get('candidatesTokenCount', 0))
    return ''.join(parts).strip(), ''
