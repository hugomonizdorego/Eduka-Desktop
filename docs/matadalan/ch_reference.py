# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Hugo Moniz do Rego and the Edukasaun OS contributors
"""Matadalan Edukasaun OS: the reference chapters.

The keyboard shortcuts come from usr/lib/edukasaun-desktop/eduka_shortcuts.py
and the credits from usr/bin/eduka-about, with their Tetun and Portuguese
from the translations of Eduka (usr/share/edukasaun-desktop/i18n), so the
book says what this version of Edukasaun Desktop Suite does."""
import ast, json
from pathlib import Path

from tetun import formal

ROOT = Path(__file__).resolve().parents[2]
I18N = ROOT/'usr'/'share'/'edukasaun-desktop'/'i18n'
_TET = json.loads((I18N/'tet.json').read_text(encoding='utf-8'))
_PT = json.loads((I18N/'pt.json').read_text(encoding='utf-8'))
# Texts the translations of Eduka do not have (yet).
_EXTRA = {
    'Laptop': ('Laptop', 'Portátil'),
    'Brightness up key': ('Tekla naroman sa\'e', 'Tecla de aumentar o brilho'),
    'Brightness down key': ('Tekla naroman tun', 'Tecla de baixar o brilho'),
    'Website': ('Website', 'Sítio web'),
}


def tr(text):
    """(formal Tetun, Portuguese) of an English text of Eduka."""
    t = _TET.get(text) or _EXTRA.get(text, (text, text))[0]
    p = _PT.get(text) or _EXTRA.get(text, (text, text))[1]
    return formal(t), p


def _assignments(path, names):
    """The values of the top-level (or nested) assignments |names| of a
    Python file, read without running it: plain values as they are, _('…')
    as ('_', '…')."""
    def value(node):
        if isinstance(node, ast.Call) and getattr(node.func, 'id', '') == '_':
            return ('_', node.args[0].value)
        if isinstance(node, (ast.Tuple, ast.List)):
            return tuple(value(x) for x in node.elts)
        return ast.literal_eval(node)
    found = {}
    for node in ast.walk(ast.parse(Path(path).read_text(encoding='utf-8'))):
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and getattr(node.targets[0], 'id', None) in names:
            found.setdefault(node.targets[0].id, value(node.value))
    return found


# ------------------------------------------------------------------ shortcuts
_KEYS = {'Meta': 'Super', 'Control': 'Ctrl', 'period': '.', 'equal': '=', 'Return': 'Enter', 'Escape': 'Esc',
         'Left': '←', 'Right': '→', 'Up': '↑', 'Down': '↓'}
_MEDIA = {'XF86AudioRaiseVolume': 'Volume up key', 'XF86AudioLowerVolume': 'Volume down key', 'XF86AudioMute': 'Mute key',
          'XF86AudioMicMute': 'Microphone mute key', 'XF86AudioPlay': 'Play key', 'XF86AudioPause': 'Pause key',
          'XF86AudioNext': 'Next key', 'XF86AudioPrev': 'Previous key', 'XF86AudioStop': 'Stop key',
          'XF86Calculator': 'Calculator key', 'XF86Explorer': 'Explorer key', 'XF86MyComputer': 'My Computer key',
          'XF86WWW': 'Browser key', 'XF86HomePage': 'Home page key', 'XF86Mail': 'Mail key',
          'XF86TouchpadToggle': 'Touchpad key', 'XF86Display': 'Display key',
          'XF86MonBrightnessUp': 'Brightness up key', 'XF86MonBrightnessDown': 'Brightness down key'}
_ORDER = {'Ctrl': 0, 'Super': 1, 'Shift': 2, 'Alt': 3}


def _keys(keys):
    """('Meta+period', 'XF86Display') → ('[[Super+.]] / Tekla ekran', '[[Super+.]] / Tecla de ecrã')."""
    tet, pt = [], []
    for k in keys:
        if k in _MEDIA:
            t, p = tr(_MEDIA[k]); tet.append(t); pt.append(p); continue
        if k.endswith('KP_Add'):            # the same as Super+= on the number pad
            continue
        parts = [_KEYS.get(x, x) for x in k.split('+')]
        mods = sorted(parts[:-1], key=lambda m: _ORDER.get(m, 9))
        text = '[[' + '+'.join(mods + parts[-1:]) + ']]'
        tet.append(text); pt.append(text)
    return ' / '.join(tet), ' / '.join(pt)


def _shortcut_blocks():
    lib = ROOT/'usr'/'lib'/'edukasaun-desktop'/'eduka_shortcuts.py'
    data = _assignments(lib, {'SHORTCUTS', 'BUILT_IN', 'GROUPS'})
    rows = {g: [] for g in data['GROUPS']}
    for key, label, group in data['BUILT_IN']:
        rows[group].append(((key,), label))
    for _action, keys, label, group in data['SHORTCUTS']:
        rows[group].append((keys, label))
    blocks = []
    for group in data['GROUPS']:
        gt, gp = tr(group)
        blocks.append(('h4', gt, gp))
        rt, rp = [], []
        seen = set()
        for keys, label in rows[group]:
            kt, kp = _keys(keys)
            if (kt, label) in seen:
                continue
            seen.add((kt, label))
            lt, lp = tr(label)
            rt.append([kt, lt]); rp.append([kp, lp])
        blocks.append(('table', ['Tekla', 'Saida mak nia halo'], ['Teclas', 'O que fazem'], rt, rp))
    return blocks


SHORTCUTS = {'id': 'shortcuts', 'title': ('Atallu tekladu', 'Atalhos de teclado'), 'blocks': [
    ('p', 'Lista ida-ne\'e hatudu atallu hotu ne\'ebé Edukasaun Desktop Suite 1.2.20 fó, tuir grupu, hanesan pájina '
          'Eduka-Settings → **Keyboard** → **Shortcuts**. Tekla **Super** mak tekla ho logo Windows. Iha pájina ne\'e '
          'Ita-Boot bele hasai marka husi liña ida atu fó fali tekla ne\'e ba programa seluk.',
          'Esta lista mostra todos os atalhos que o Edukasaun Desktop Suite 1.2.20 oferece, por grupos, como a página '
          'Eduka-Settings → **Keyboard** → **Shortcuts**. A tecla **Super** é a tecla com o logótipo do Windows. Nessa página '
          'pode desmarcar uma linha para deixar a tecla a outro programa.'),
] + _shortcut_blocks() + [
    ('h4', 'Atallu iha programa barak', 'Atalhos na maior parte dos programas'),
    ('table', ['Tekla', 'Saida mak nia halo'], ['Teclas', 'O que fazem'], [
        ['[[Ctrl+C]] / [[Ctrl+X]] / [[Ctrl+V]]', 'Kopia / koa / kola'],
        ['[[Ctrl+Z]] / [[Ctrl+Y]]', 'Kansela asaun ikus / halo fali'],
        ['[[Ctrl+S]]', 'Rai'],
        ['[[Ctrl+P]]', 'Imprime'],
        ['[[Ctrl+F]]', 'Buka iha dokumentu ka pájina'],
        ['[[Ctrl+A]]', 'Hili hotu'],
        ['[[Ctrl+Q]] / [[Ctrl+W]]', 'Sai husi programa / taka tab ka dokumentu'],
        ['[[Ctrl++]] / [[Ctrl+-]]', 'Halo boot / halo ki\'ik (web, PDF, imajen)'],
        ['[[F2]]', 'Muda naran arkivu (jestór arkivu)'],
        ['[[Delete]]', 'Haruka ba Lixu'],
    ], [
        ['[[Ctrl+C]] / [[Ctrl+X]] / [[Ctrl+V]]', 'Copiar / cortar / colar'],
        ['[[Ctrl+Z]] / [[Ctrl+Y]]', 'Anular a última ação / refazer'],
        ['[[Ctrl+S]]', 'Guardar'],
        ['[[Ctrl+P]]', 'Imprimir'],
        ['[[Ctrl+F]]', 'Procurar no documento ou na página'],
        ['[[Ctrl+A]]', 'Selecionar tudo'],
        ['[[Ctrl+Q]] / [[Ctrl+W]]', 'Sair do programa / fechar o separador ou o documento'],
        ['[[Ctrl++]] / [[Ctrl+-]]', 'Ampliar / reduzir (web, PDF, imagens)'],
        ['[[F2]]', 'Mudar o nome do ficheiro (gestor de ficheiros)'],
        ['[[Delete]]', 'Enviar para o Lixo'],
    ]),
]}


# ------------------------------------------------------------------ glossary
_GLOSSARY = [
    # (Tetun, Português, English)
    ('administradór', 'administrador', 'administrator'),
    ('aplikasaun, programa', 'aplicação, programa', 'application, program'),
    ('área servisu', 'área de trabalho', 'workspace'),
    ('arkivu', 'ficheiro', 'file'),
    ('asesibilidade', 'acessibilidade', 'accessibility'),
    ('atallu', 'atalho', 'shortcut'),
    ('atualizasaun', 'atualização', 'update'),
    ('bateria', 'bateria', 'battery'),
    ('buka', 'procurar', 'search'),
    ('desinstala, hasai', 'desinstalar, remover', 'uninstall, remove'),
    ('desktop', 'ambiente de trabalho', 'desktop'),
    ('dezempeñu', 'desempenho', 'performance'),
    ('driver', 'controlador', 'driver'),
    ('ekran', 'ecrã', 'screen, display'),
    ('ekran tama', 'ecrã de entrada', 'login screen'),
    ('enerjia', 'energia', 'power'),
    ('favoritu', 'favorito', 'favorite'),
    ('fonte (letra)', 'tipo de letra', 'font'),
    ('grava ekran', 'gravação do ecrã', 'screen recording'),
    ('hahú fali', 'reiniciar', 'restart'),
    ('hamate', 'desligar', 'shut down'),
    ('hamoos', 'apagar', 'delete'),
    ('ikone', 'ícone', 'icon'),
    ('imajen fundu', 'imagem de fundo', 'wallpaper'),
    ('impresora', 'impressora', 'printer'),
    ('instala', 'instalar', 'install'),
    ('istória clipboard', 'histórico da área de transferência', 'clipboard history'),
    ('janela', 'janela', 'window'),
    ('jestór arkivu', 'gestor de ficheiros', 'file manager'),
    ('jestór knaar', 'gestor de tarefas', 'task manager'),
    ('kalendáriu', 'calendário', 'calendar'),
    ('kaptura ekran', 'captura de ecrã', 'screenshot'),
    ('kategoria', 'categoria', 'category'),
    ('klik', 'clicar', 'click'),
    ('klik dala rua', 'fazer duplo clique', 'double-click'),
    ('klik liman-loos', 'clicar com o botão direito', 'right-click'),
    ('kódigu QR', 'código QR', 'QR code'),
    ('konfigurasaun', 'definições', 'settings'),
    ('koneksaun', 'ligação', 'connection'),
    ('konta', 'conta', 'account'),
    ('Kontrolu Inan-Aman', 'Controlo parental', 'Parental Control'),
    ('kopia', 'copiar', 'copy'),
    ('leitór ekran', 'leitor de ecrã', 'screen reader'),
    ('lian', 'idioma, língua', 'language'),
    ('liafuan-xave', 'palavra-passe', 'password'),
    ('lixu', 'lixo', 'trash'),
    ('loke', 'abrir', 'open'),
    ('lupa', 'lupa', 'magnifier'),
    ('manutensaun', 'manutenção', 'maintenance'),
    ('menu hahú', 'menu iniciar', 'start menu'),
    ('modu aviaun', 'modo de avião', 'airplane mode'),
    ('mouse', 'rato', 'mouse'),
    ('naroman', 'brilho', 'brightness'),
    ('navegadór web', 'navegador web', 'web browser'),
    ('nivel klase', 'nível de ensino', 'class level'),
    ('notifikasaun', 'notificação', 'notification'),
    ('pakote', 'pacote', 'package'),
    ('pasta', 'pasta', 'folder'),
    ('privasidade', 'privacidade', 'privacy'),
    ('programa padraun', 'programa predefinido', 'default program'),
    ('rai', 'guardar', 'save'),
    ('rede', 'rede', 'network'),
    ('relójiu', 'relógio', 'clock'),
    ('sai (husi sesaun)', 'terminar sessão', 'log out'),
    ('Sentru Asaun', 'Centro de ações', 'Action Center'),
    ('sesaun', 'sessão', 'session'),
    ('son', 'som', 'sound'),
    ('taka', 'fechar', 'close'),
    ('taka ho forsa', 'forçar o fecho', 'force close'),
    ('tama', 'entrar (na sessão)', 'log in'),
    ('tekladu', 'teclado', 'keyboard'),
    ('tekladu iha ekran', 'teclado no ecrã', 'on-screen keyboard'),
    ('tema', 'tema', 'theme'),
    ('toba', 'suspender', 'sleep'),
    ('transparénsia', 'transparência', 'transparency'),
    ('USB', 'pen USB', 'USB stick'),
    ('utilizadór', 'utilizador', 'user'),
    ('xave (ekran)', 'bloquear (o ecrã)', 'lock (the screen)'),
    ('zona oras', 'fuso horário', 'time zone'),
]

GLOSSARY = {'id': 'glossary', 'title': ('Glosáriu', 'Glossário'), 'blocks': [
    ('p', 'Liafuan sira-ne\'e mosu beibeik iha livru no iha ekran. Koluna daruak hatudu liafuan portugés, koluna datoluk '
          'liafuan inglés ne\'ebé mosu iha interface lian inglés (hanesan iha imajen sira).',
          'Estas palavras aparecem muitas vezes no livro e no ecrã. A segunda coluna mostra a palavra portuguesa, a terceira a '
          'palavra inglesa que aparece na interface em inglês (como nas imagens).'),
    ('plaintable', ['Tetun', 'Português', 'English'], sorted(_GLOSSARY, key=lambda r: r[0].lower())),
]}


# ------------------------------------------------------------------ credits
def _credit_blocks():
    about = _assignments(ROOT/'usr'/'bin'/'eduka-about', {'credits'})['credits']

    def text(v):
        return tr(v[1]) if isinstance(v, tuple) and v[:1] == ('_',) else (v, v)
    rt, rp = [], []
    for name, who, _url, lic, use in about:
        wt, wp = text(who); ut, up = text(use); lt, lp = text(lic)
        rt.append([f'**{name}** — {wt}', ut, lt]); rp.append([f'**{name}** — {wp}', up, lp])
    intro = tr('Edukasaun Desktop Suite is built on the work of these people and projects. Thank you!')
    return [('p', intro[0], intro[1]),
            ('table', ['Projetu', 'Uza ba', 'Lisensa'], ['Projeto', 'Usado para', 'Licença'], rt, rp)]


_THANKS = ('Thank you to {wawata}, {puru} and {likisa} for their support and help during the development of '
           'Edukasaun OS; to the {fdsl}, the umbrella of Linux and open-source development in Timor-Leste; '
           'and to everyone who has supported the development of Edukasaun OS.')


def _thanks():
    names = {'{wawata}': 'WAWATA BIEN, Lda', '{puru}': 'Puru Timor', '{likisa}': 'Likisahost',
             '{fdsl}': 'Fundasaun Desenvolvimento Software Livre (FDSL)'}
    t, p = tr(_THANKS)
    for k, v in names.items():
        t, p = t.replace(k, f'**{v}**'), p.replace(k, f'**{v}**')
    return t, p


_LICENSE = tr('Edukasaun Desktop Suite is free software: you can share and change it under the GNU General Public License, '
              'version 3 or (at your option) any later version. It comes without any warranty.')

CREDITS = {'id': 'credits', 'title': ('Kréditu no lisensa', 'Créditos e licença'), 'blocks': [
    ('h3', 'Dezenvolvedór no organizasaun', 'Programador e organizações'),
    ('ul', [
        '**' + tr('Developer')[0] + '**: Hugo Moniz do Rego',
        '**' + tr('Organizations')[0] + '**: STI, Digitalização & Mídia – MCAS no Grupo IDEA',
        '**' + tr('Website')[0] + '**: www.edukasaunos.tl',
        '**Kódigu-fonte**: github.com/hugomonizdorego/Eduka-Desktop',
    ], [
        '**' + tr('Developer')[1] + '**: Hugo Moniz do Rego',
        '**' + tr('Organizations')[1] + '**: STI, Digitalização & Mídia – MCAS e Grupo IDEA',
        '**' + tr('Website')[1] + '**: www.edukasaunos.tl',
        '**Código-fonte**: github.com/hugomonizdorego/Eduka-Desktop',
    ]),
    ('h3', 'Obrigadu', 'Agradecimentos'),
    ('p',) + _thanks(),
    ('h3', 'Lisensa', 'Licença'),
    ('p', _LICENSE[0], _LICENSE[1]),
    ('p', 'Lisensa ba parte ida-idak iha /usr/share/doc/edukasaun-desktop-menu/copyright; testu GNU GPL versaun 3 iha '
          '/usr/share/common-licenses/GPL-3. Livru ida-ne\'e mós fahe tuir lisensa hanesan (GPL-3.0-or-later): ninia '
          'kódigu-fonte iha pasta docs/matadalan.',
          'As licenças de cada parte estão em /usr/share/doc/edukasaun-desktop-menu/copyright; o texto da GNU GPL versão 3 '
          'está em /usr/share/common-licenses/GPL-3. Este livro é distribuído com a mesma licença (GPL-3.0-or-later): o '
          'seu código-fonte está na pasta docs/matadalan.'),
    ('h3', 'Projetu sira ne\'ebé Edukasaun Desktop Suite uza', 'Projetos usados pelo Edukasaun Desktop Suite'),
] + _credit_blocks() + [
    ('p', '© 2026 Hugo Moniz do Rego ' + tr('and the Edukasaun OS contributors')[0] + '.',
          '© 2026 Hugo Moniz do Rego ' + tr('and the Edukasaun OS contributors')[1] + '.'),
]}
