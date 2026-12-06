#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Hugo Moniz do Rego and the Edukasaun OS contributors
"""Ollama for Eduka-Norra's AI chat and translation (Edukasaun Desktop Suite 1.1.29).

Ollama runs language models on this computer or on a computer of the
school (http://<server>:11434), so the AI chat works in a class without
internet. Only the address set in Eduka-Settings is contacted.
"""
import json
import urllib.request

DEFAULT_URL = 'http://localhost:11434'


def models(url=DEFAULT_URL, timeout=3):
    """The models installed on the Ollama server ([] when it is not there)."""
    try:
        with urllib.request.urlopen(url.rstrip('/') + '/api/tags', timeout=timeout) as r:
            data = json.loads(r.read(1_000_000).decode('utf-8', 'replace'))
        return [str(m.get('name')) for m in data.get('models', []) if m.get('name')]
    except Exception:
        return []


def ask(messages, system='', model='', url=DEFAULT_URL, on_text=None, timeout=300):
    """Send a conversation to Ollama; returns (answer, error)."""
    if not model:
        found = models(url)
        if not found:
            return '', 'offline'
        model = found[0]
    body = {'model': model, 'stream': True,
            'messages': ([{'role': 'system', 'content': system}] if system else []) + list(messages)}
    req = urllib.request.Request(url.rstrip('/') + '/api/chat', data=json.dumps(body).encode('utf-8'),
                                 headers={'Content-Type': 'application/json'})
    parts = []
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            for line in r:
                if not line.strip():
                    continue
                data = json.loads(line.decode('utf-8', 'replace'))
                if data.get('error'):
                    return ''.join(parts), 'request: ' + str(data['error'])[:200]
                piece = (data.get('message') or {}).get('content', '')
                if piece:
                    parts.append(piece)
                    if on_text is not None:
                        on_text(piece)
                if data.get('done'):
                    break
    except OSError:
        return ''.join(parts), 'offline'
    except ValueError:
        return ''.join(parts), 'request: bad answer'
    return ''.join(parts).strip(), ''
