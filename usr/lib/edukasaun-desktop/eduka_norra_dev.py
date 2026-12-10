#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Hugo Moniz do Rego and the Edukasaun OS contributors
"""AI usage, Claude Code and GitHub for Eduka-Norra (1.2.7).

* AI usage: Claude Code writes every answer with its tokens to
  ~/.claude/projects/<project>/<session>.jsonl; Codex writes its sessions to
  ~/.codex/sessions/YYYY/MM/DD/*.jsonl, with the share of its 5-hour and
  weekly limits that is used. Both are only read, on this computer.
* Claude Code: hooks in ~/.claude/settings.json run eduka-norra-hook when
  Claude Code asks for permission, asks a question (Notification) or is
  done (Stop); the hook shows a notification and keeps a short log in
  ~/.cache/eduka-norra/claude-code.jsonl. They are added and removed only
  with the buttons of the Claude Code tab (a copy of settings.json is kept
  the first time).
* GitHub: the pull requests that wait for a review by this person
  (search "is:open is:pr review-requested:@me"), with a read-only token
  kept like the keys of the AI services (eduka_norra_ai).

Only the standard library is used.
"""
import datetime as dt
import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

HOME = Path.home()
CACHE_DIR = Path(os.environ.get('XDG_CACHE_HOME') or HOME/'.cache')/'eduka-norra'
CLAUDE_LOG = CACHE_DIR/'claude-code.jsonl'
HOOK = '/usr/lib/edukasaun-desktop/eduka-norra-hook'
BLOCK = 5 * 3600                       # the usage window of Claude Code (5 hours)
_FILES = {}                            # path → (mtime, size, [(time, tokens, key)])


def _when(text):
    try:
        return dt.datetime.fromisoformat(str(text).replace('Z', '+00:00')).timestamp()
    except (TypeError, ValueError):
        return None


# ---------------------------------------------------------------- Claude Code usage
def claude_dirs():
    dirs = []
    if os.environ.get('CLAUDE_CONFIG_DIR'):
        dirs += [Path(d)/'projects' for d in os.environ['CLAUDE_CONFIG_DIR'].split(',') if d]
    dirs += [HOME/'.claude'/'projects', Path(os.environ.get('XDG_CONFIG_HOME') or HOME/'.config')/'claude'/'projects']
    return [d for d in dirs if d.is_dir()]


def _claude_entries(path):
    """[(time, tokens, id)] of the answers in one session file (cached)."""
    try:
        st = path.stat()
    except OSError:
        return []
    cached = _FILES.get(str(path))
    if cached and cached[0] == st.st_mtime and cached[1] == st.st_size:
        return cached[2]
    out = []
    try:
        with open(path, 'r', encoding='utf-8', errors='replace') as f:
            for line in f:
                if '"usage"' not in line:
                    continue
                try:
                    data = json.loads(line)
                except ValueError:
                    continue
                msg = data.get('message') if isinstance(data.get('message'), dict) else {}
                usage = msg.get('usage') if isinstance(msg.get('usage'), dict) else None
                when = _when(data.get('timestamp'))
                if not usage or when is None:
                    continue
                tokens = sum(int(usage.get(k) or 0) for k in ('input_tokens', 'output_tokens',
                                                             'cache_creation_input_tokens', 'cache_read_input_tokens'))
                out.append((when, tokens, f"{msg.get('id', '')}:{data.get('requestId', '')}"))
    except OSError:
        return []
    _FILES[str(path)] = (st.st_mtime, st.st_size, out)
    return out


def claude_usage(now=None):
    """{'found', 'block_tokens', 'block_end', 'block_answers', 'today', 'week'}
    of Claude Code on this computer (its 5-hour window as Claude Code counts
    it: from the first answer after a pause of five hours)."""
    now = now or time.time()
    dirs = claude_dirs()
    if not dirs:
        return {'found': False}
    entries, seen = [], set()
    for d in dirs:
        for path in d.glob('*/*.jsonl'):
            try:
                if now - path.stat().st_mtime > 8 * 86400:
                    continue
            except OSError:
                continue
            for when, tokens, key in _claude_entries(path):
                if key in seen and key != ':':
                    continue
                seen.add(key); entries.append((when, tokens))
    entries.sort()
    midnight = dt.datetime.fromtimestamp(now).replace(hour=0, minute=0, second=0, microsecond=0).timestamp()
    out = {'found': True, 'today': sum(t for w, t in entries if w >= midnight),
           'week': sum(t for w, t in entries if w >= now - 7 * 86400), 'block_tokens': 0, 'block_end': None,
           'block_answers': 0}
    start = None
    for when, _t in entries:
        if start is None or when >= start + BLOCK:
            start = when - (when % 3600)               # a window starts at the full hour
    if start is not None and now < start + BLOCK:
        inside = [t for w, t in entries if start <= w < start + BLOCK]
        out.update(block_tokens=sum(inside), block_end=start + BLOCK, block_answers=len(inside))
    return out


# ---------------------------------------------------------------- Codex usage
def codex_usage(now=None):
    """The newest limits Codex wrote: {'found', 'primary': {'used', 'window',
    'resets'}, 'secondary': {…}, 'time'} (used in percent, resets as a time)."""
    now = now or time.time()
    base = Path(os.environ.get('CODEX_HOME') or HOME/'.codex')/'sessions'
    if not base.is_dir():
        return {'found': False}
    files = []
    for path in base.glob('*/*/*/*.jsonl'):
        try:
            mt = path.stat().st_mtime
        except OSError:
            continue
        if now - mt < 8 * 86400:
            files.append((mt, path))
    best = None
    for _mt, path in sorted(files, reverse=True)[:6]:
        try:
            with open(path, 'r', encoding='utf-8', errors='replace') as f:
                for line in f:
                    if '"rate_limits"' not in line:
                        continue
                    try:
                        data = json.loads(line)
                    except ValueError:
                        continue
                    payload = data.get('payload') if isinstance(data.get('payload'), dict) else {}
                    limits = payload.get('rate_limits') if isinstance(payload.get('rate_limits'), dict) else None
                    when = _when(data.get('timestamp')) or _mt
                    if limits and (best is None or when > best[0]):
                        best = (when, limits)
        except OSError:
            continue
        if best:
            break
    if not best:
        return {'found': True, 'primary': None, 'secondary': None}
    when, limits = best
    out = {'found': True, 'time': when}
    for key in ('primary', 'secondary'):
        lim = limits.get(key) if isinstance(limits.get(key), dict) else None
        if not lim:
            out[key] = None
            continue
        resets = lim.get('resets_at')
        if resets is None and lim.get('resets_in_seconds') is not None:
            resets = when + float(lim['resets_in_seconds'])
        out[key] = {'used': float(lim.get('used_percent') or 0), 'window': int(lim.get('window_minutes') or 0),
                    'resets': float(resets) if resets else None}
    return out


# ---------------------------------------------------------------- Claude Code hooks
def claude_settings_path():
    base = os.environ.get('CLAUDE_CONFIG_DIR', '').split(',')[0] or str(HOME/'.claude')
    return Path(base)/'settings.json'


def claude_installed():
    import shutil
    return bool(shutil.which('claude')) or (HOME/'.claude').is_dir()


def _read_settings():
    path = claude_settings_path()
    try:
        data = json.loads(path.read_text(encoding='utf-8'))
        return data if isinstance(data, dict) else None
    except FileNotFoundError:
        return {}
    except (OSError, ValueError):
        return None                     # a settings file we cannot read is never overwritten


def hooks_installed():
    data = _read_settings() or {}
    hooks = data.get('hooks') if isinstance(data.get('hooks'), dict) else {}
    return all(any(HOOK in str(h.get('command', '')) for g in hooks.get(ev) or [] if isinstance(g, dict)
                   for h in g.get('hooks') or [] if isinstance(h, dict)) for ev in ('Notification', 'Stop'))


def set_hooks(on):
    """Add (on) or remove the hooks of Eduka-Norra in settings.json of Claude
    Code; the other hooks and settings stay as they are."""
    data = _read_settings()
    if data is None:
        return False
    path = claude_settings_path()
    hooks = data.get('hooks') if isinstance(data.get('hooks'), dict) else {}
    for ev in ('Notification', 'Stop'):
        groups = [g for g in (hooks.get(ev) or []) if isinstance(g, dict)]
        kept = []
        for g in groups:
            inner = [h for h in g.get('hooks') or [] if not (isinstance(h, dict) and HOOK in str(h.get('command', '')))]
            if inner:
                kept.append(dict(g, hooks=inner))
        if on:
            kept.append({'hooks': [{'type': 'command', 'command': f'{HOOK} {ev.lower()}'}]})
        if kept:
            hooks[ev] = kept
        else:
            hooks.pop(ev, None)
    if hooks:
        data['hooks'] = hooks
    else:
        data.pop('hooks', None)
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        backup = path.with_name('settings.json.before-eduka-norra')
        if path.is_file() and not backup.exists():
            backup.write_bytes(path.read_bytes())
        tmp = path.with_name(path.name + f'.{os.getpid()}.tmp')
        tmp.write_text(json.dumps(data, indent=2) + '\n', encoding='utf-8')
        os.replace(tmp, path)
        return True
    except OSError:
        return False


def claude_events(limit=40):
    """The newest events of the hook: [{'time', 'kind', 'project', 'message'}]."""
    try:
        lines = CLAUDE_LOG.read_text(encoding='utf-8', errors='replace').splitlines()[-limit:]
    except OSError:
        return []
    out = []
    for line in reversed(lines):
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if isinstance(e, dict):
            out.append(e)
    return out


def log_event(kind, project, message):
    try:
        CACHE_DIR.mkdir(parents=True, exist_ok=True)
        old = CLAUDE_LOG.read_text(encoding='utf-8', errors='replace').splitlines()[-199:] if CLAUDE_LOG.is_file() else []
        old.append(json.dumps({'time': time.time(), 'kind': kind, 'project': project[:80], 'message': message[:400]},
                              ensure_ascii=False))
        tmp = CLAUDE_LOG.with_name(CLAUDE_LOG.name + f'.{os.getpid()}.tmp')
        tmp.write_text('\n'.join(old) + '\n', encoding='utf-8')
        os.replace(tmp, CLAUDE_LOG)
    except OSError:
        pass


# ---------------------------------------------------------------- GitHub
def github_reviews(token, timeout=8):
    """(pull requests that wait for this person's review, error)."""
    if not token:
        return [], 'key'
    q = urllib.parse.quote('is:open is:pr review-requested:@me archived:false')
    req = urllib.request.Request(f'https://api.github.com/search/issues?q={q}&per_page=30&sort=updated',
                                 headers={'Authorization': 'Bearer ' + token, 'Accept': 'application/vnd.github+json',
                                          'X-GitHub-Api-Version': '2022-11-28', 'User-Agent': 'Eduka-Norra/1.2.10'})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            data = json.loads(r.read(4_000_000).decode('utf-8', 'replace'))
    except urllib.error.HTTPError as e:
        return [], 'key' if e.code in (401, 403) else f'HTTP {e.code}'
    except (OSError, ValueError):
        return [], 'offline'
    out = []
    for it in data.get('items') or []:
        if not isinstance(it, dict):
            continue
        repo = re.sub(r'^https://api\.github\.com/repos/', '', str(it.get('repository_url', '')))
        out.append({'title': str(it.get('title', ''))[:200], 'repo': repo, 'number': it.get('number'),
                    'url': str(it.get('html_url', '')), 'author': str((it.get('user') or {}).get('login', '')),
                    'updated': _when(it.get('updated_at')) or 0, 'draft': bool(it.get('draft'))})
    return out, ''
