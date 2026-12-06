#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Hugo Moniz do Rego and the Edukasaun OS contributors
"""Claude for Eduka-Norra's AI chat and translation (Edukasaun Desktop Suite 1.1.29).

Uses Anthropic's official Python SDK (`anthropic`). Debian has no package of
it, so Eduka-Settings → Eduka-Norra installs it for the account into
~/.local/share/eduka-desktop/claude-sdk (a Python virtual environment) when
a teacher or an administrator switches Claude on; a copy installed for the
whole computer is used first. Nothing is sent anywhere until a key is set
(or ANTHROPIC_API_KEY / an `ant auth login` profile exists) and the AI chat
or translation module is switched on.

Refusal fallbacks are on: when Claude declines a request for a safety
reason, the API retries it on a fallback model (server-side fallback,
"default" routing). A refusal of the whole chain is reported, not shown as
an empty answer.
"""
import glob
import importlib
import os
import sys
from pathlib import Path

SDK_DIR = Path.home()/'.local'/'share'/'eduka-desktop'/'claude-sdk'
MODELS = (('claude-opus-5-5', 'Claude Opus 5.5 (best answers)'), ('claude-sonnet-5-5', 'Claude Sonnet 5.5 (faster)'),
          ('claude-haiku-5-5', 'Claude Haiku 5.5 (fastest)'))
DEFAULT_MODEL = 'claude-opus-5-5'
# Server-side refusal fallbacks ("default" routing); Haiku has none.
FALLBACK_MODELS = ('claude-opus-5-5', 'claude-sonnet-5-5')
FALLBACK_BETA = 'server-side-fallback-2026-07-01'
LANGUAGES = (('tet', 'Tetun'), ('pt', 'Portuguese'), ('en', 'English'), ('id', 'Indonesian'), ('es', 'Spanish'),
             ('fr', 'French'), ('zh', 'Chinese'), ('ja', 'Japanese'), ('ko', 'Korean'), ('ar', 'Arabic'))
CHAT_SYSTEM = ('You are Eduka, the assistant inside Eduka-Norra on Edukasaun OS, a computer system for schools in '
               'Timor-Leste. Students and teachers ask you about lessons, homework, writing and everyday questions. '
               'Answer in the language the person writes in (Tetun, Portuguese, Indonesian, English or another). '
               'Be kind, clear and suitable for school; explain step by step when it helps learning. Keep answers '
               'short unless the person asks for more. When something needs a teacher, a parent or a doctor, say so.')


def _load():
    try:
        import anthropic
        return anthropic
    except ImportError:
        pass
    for site in sorted(glob.glob(str(SDK_DIR/'lib'/'python3*'/'site-packages'))):
        if site not in sys.path:
            sys.path.append(site)
    importlib.invalidate_caches()           # installed a moment ago by Eduka-Settings
    try:
        import anthropic
        return anthropic
    except ImportError:
        return None


def sdk_available():
    return _load() is not None


def install_command():
    """The command that installs the SDK for this account."""
    return ['sh', '-c', f'python3 -m venv "{SDK_DIR}" && "{SDK_DIR}/bin/pip" install --upgrade --quiet anthropic']


def key_present(api_key=''):
    return bool(api_key or os.environ.get('ANTHROPIC_API_KEY') or os.environ.get('ANTHROPIC_AUTH_TOKEN')
                or (Path.home()/'.config'/'anthropic').exists())


def _text_after_fallbacks(message):
    """The answer: text blocks after the last model that declined (a
    fallback block marks where the fallback model went on)."""
    parts = []
    for block in message.content:
        if block.type == 'fallback':
            parts = []
        elif block.type == 'text':
            parts.append(block.text)
    return ''.join(parts).strip()


def ask(messages, system=CHAT_SYSTEM, model=DEFAULT_MODEL, api_key='', effort='medium', on_text=None):
    """Send a conversation to Claude; returns (answer, error). on_text(piece)
    is called while the answer streams in."""
    anthropic = _load()
    if anthropic is None:
        return '', 'sdk'
    client = anthropic.Anthropic(api_key=api_key) if api_key else anthropic.Anthropic()
    params = dict(model=model, max_tokens=16000, system=system, messages=messages, output_config={'effort': effort})
    if model in FALLBACK_MODELS:
        params.update(betas=[FALLBACK_BETA], fallbacks='default')
    try:
        with client.beta.messages.stream(**params) as stream:
            for piece in stream.text_stream:
                if on_text is not None:
                    on_text(piece)
            final = stream.get_final_message()
    except anthropic.AuthenticationError:
        return '', 'key'
    except anthropic.PermissionDeniedError:
        return '', 'permission'
    except anthropic.NotFoundError:
        return '', 'model'
    except anthropic.RateLimitError:
        return '', 'busy'
    except anthropic.BadRequestError as e:
        return '', 'request: ' + str(getattr(e, 'message', e))[:200]
    except anthropic.APIStatusError as e:
        return '', ('server' if e.status_code >= 500 else 'request: ' + str(getattr(e, 'message', e))[:200])
    except anthropic.APIConnectionError:
        return '', 'offline'
    try:
        # 1.2.7: the tokens of the answer count in Eduka-Norra → AI usage.
        import eduka_norra_ai
        usage = getattr(final, 'usage', None)
        eduka_norra_ai.record_usage('claude', model, getattr(usage, 'input_tokens', 0) or 0,
                                    getattr(usage, 'output_tokens', 0) or 0)
    except Exception:
        pass
    if final.stop_reason == 'refusal':
        return '', 'refusal'
    answer = _text_after_fallbacks(final)
    if final.stop_reason == 'max_tokens':
        answer += '\n…'
    return answer, ''


def translate(text, target, model=DEFAULT_MODEL, api_key='', on_text=None):
    language = dict(LANGUAGES).get(target, target)
    system = (f'Translate the text the user sends into {language}. Keep the meaning, the tone and the line breaks. '
              'Reply with the translation only, without notes or quotation marks.')
    return ask([{'role': 'user', 'content': text}], system=system, model=model, api_key=api_key, effort='low',
               on_text=on_text)
