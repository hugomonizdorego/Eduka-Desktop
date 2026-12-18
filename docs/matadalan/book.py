# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Hugo Moniz do Rego and the Edukasaun OS contributors
# "Matadalan Edukasaun OS": the parts, the chapters and the front matter of
# the handbook. Every text is a pair (formal Tetun, Portuguese).
#
# Blocks (see build-matadalan.py): ('p', tet, pt) ('h3', tet, pt)
# ('h4', tet, pt) ('ul'|'ol', [tet...], [pt...]) ('steps', [(tet, pt)...])
# ('tip'|'note'|'warn', tet, pt) ('img', name, tet, pt[, 'half'|'third'])
# ('img2', [(name, tet, pt)...]) ('table', head_tet, head_pt, rows_tet,
# rows_pt) ('plaintable', head, rows). [[Ctrl+Alt+T]] becomes keys and
# **text** bold. A chapter with 'guide' takes the chapter of that id from the
# user guide (docs/manual/content_tet.py and content_pt.py).
import ch_history
import ch_install
import ch_categories
import ch_programs
import ch_tutorials
import ch_reference

VERSION = '1.2.20'
TITLE = ('Matadalan Edukasaun OS', 'Manual do Edukasaun OS')
EDITION = ('Versaun ' + VERSION + ' · Edisaun dahuluk · Dezembru 2026',
           'Versão ' + VERSION + ' · Primeira edição · Dezembro de 2026')
FOOTER = 'Matadalan Edukasaun OS ' + VERSION + ' · Manual do Edukasaun OS'
COVER_IMAGE = 'menu'
COVER = {
    'tag': ('Sistema operativu ba eskola sira iha Timor-Leste: desktop, instalasaun, programa, konfigurasaun no tutoriál.',
            'O sistema operativo para as escolas de Timor-Leste: ambiente de trabalho, instalação, programas, definições e '
            'tutoriais.'),
    'version': ('Versaun ' + VERSION, 'Versão ' + VERSION + ' · Dezembro de 2026'),
    'base': ('Edukasaun Desktop Suite · Debian 13 · LXQt', 'Tétum e português'),
}
LABELS = {
    'contents': ('Índise', 'Índice'),
    'part': ('Parte', 'Parte'),
    'chapter': ('Kapítulu', 'Capítulo'),
    'figure': ('Imajen', 'Figura'),
    'tip': ('Sujestaun', 'Sugestão'),
    'note': ('Nota', 'Nota'),
    'warn': ('Importante', 'Importante'),
}
PUBLISHER_HTML = (
    '<b>Edukasaun OS</b> · <a href="https://www.edukasaunos.tl" style="color:inherit">www.edukasaunos.tl</a><br>'
    'Dezenvolvedór · Desenvolvedor: Hugo Moniz do Rego<br>'
    'Organizasaun · Organizações: STI, Digitalização &amp; Mídia – MCAS no · e Grupo IDEA<br>'
    'Dili, Timor-Leste · 2026')

COLOPHON = [
    ('**Matadalan Edukasaun OS** — Versaun ' + VERSION + ', edisaun dahuluk, Dezembru 2026. Livru ida-ne\'e esplika '
     'Edukasaun OS ho Edukasaun Desktop Suite versaun ' + VERSION + ', ne\'ebé halai iha Debian 13 "trixie" ho LXQt.',
     '**Manual do Edukasaun OS** — Versão ' + VERSION + ', primeira edição, dezembro de 2026. Este livro explica o '
     'Edukasaun OS com o Edukasaun Desktop Suite versão ' + VERSION + ', que funciona no Debian 13 "trixie" com o LXQt.'),
    ('© 2026 Hugo Moniz do Rego no kontribuidór sira Edukasaun OS nian. Testu no imajen sira iha livru ida-ne\'e mak '
     'livre: Ita-Boot bele fahe, imprime no adapta sira tuir lisensa GNU General Public License versaun 3 ka versaun '
     'foun liu, hanesan Edukasaun Desktop Suite rasik.',
     '© 2026 Hugo Moniz do Rego e os contribuidores do Edukasaun OS. Os textos e as imagens deste livro são livres: '
     'pode partilhá-los, imprimi-los e adaptá-los nos termos da GNU General Public License, versão 3 ou posterior, '
     'tal como o próprio Edukasaun Desktop Suite.'),
    ('Imajen hotu-hotu mak fotografia ekran (screenshot) husi Edukasaun OS ' + VERSION + ' iha komputadór teste ida ho '
     'Debian 13, ho tema Eduka-Pastel, interface iha lian inglés no ekran 1366 × 768. Naran sira hanesan **Software** ka '
     '**Settings** iha testu mak naran ne\'ebé mosu iha ekran.',
     'Todas as imagens são capturas de ecrã do Edukasaun OS ' + VERSION + ' num computador de teste com o Debian 13, '
     'com o tema Eduka-Pastel, a interface em inglês e um ecrã de 1366 × 768. Nomes como **Software** ou **Settings** '
     'no texto são os nomes que aparecem no ecrã.'),
    ('Debian mak marka rejistada husi Software in the Public Interest, Inc. LibreOffice mak marka husi The Document '
     'Foundation; Firefox no Thunderbird husi Mozilla Foundation. Naran no marka seluk mak sira-nia na\'in nian.',
     'Debian é uma marca registada da Software in the Public Interest, Inc. LibreOffice é uma marca da The Document '
     'Foundation; Firefox e Thunderbird da Mozilla Foundation. Os outros nomes e marcas pertencem aos seus titulares.'),
]

FRONT = [
    {'title': ('Liafuan-makloke', 'Prefácio'), 'blocks': [
        ('p', '**Edukasaun OS** mak sistema operativu ida ne\'ebé halo ba eskola sira iha Timor-Leste. Nia fó ba estudante, '
              'manorin no funsionáriu eskola nian desktop ida ne\'ebé klaru, kapás no fasil atu uza, iha komputadór foun no '
              'iha komputadór tuan. Nia hari\'i iha Debian 13, sistema livre ida ne\'ebé estável tebes, ho sesaun LXQt '
              'ne\'ebé kmaan, no ho **Edukasaun Desktop Suite**: menu hahú, panel, Sentru Asaun, Eduka-Quick, Eduka-Norra, '
              'Eduka-Settings no Merkadu.',
              'O **Edukasaun OS** é um sistema operativo feito para as escolas de Timor-Leste. Oferece aos alunos, aos '
              'professores e ao pessoal das escolas um ambiente de trabalho claro, bonito e fácil de usar, em computadores '
              'novos e antigos. Assenta no Debian 13, um sistema livre muito estável, com a sessão leve LXQt e com o '
              '**Edukasaun Desktop Suite**: o menu iniciar, o painel, o Centro de ações, o Eduka-Quick, o Eduka-Norra, o '
              'Eduka-Settings e o Merkadu.'),
        ('p', 'Matadalan ida-ne\'e esplika Edukasaun OS husi hahú to\'o remata: nia istória, oinsá atu instala, oinsá atu '
              'tama, menu no nia kategoria hotu, programa sira ne\'ebé mai hamutuk, konfigurasaun hotu iha Eduka-Settings, '
              'no tutoriál pasu-ba-pasu ba servisu loron-loron iha eskola. Testu iha lian Tetun mosu uluk, no testu iha lian '
              'Portugés, lian ofisiál seluk, mosu iha okos, atu livru ida de\'it bele serve ema hotu.',
              'Este manual explica o Edukasaun OS do princípio ao fim: a sua história, como o instalar, como entrar, o menu e '
              'todas as suas categorias, os programas que o acompanham, todas as definições do Eduka-Settings e tutoriais '
              'passo a passo para o trabalho diário na escola. O texto em tétum aparece primeiro e o texto em português, a '
              'outra língua oficial, aparece por baixo, para que um só livro sirva a todos.'),
        ('p', 'Ami agradese ba eskola, manorin no estudante sira ne\'ebé koko ona Edukasaun OS no fó hanoin atu hadi\'a; ba '
              'WAWATA BIEN, Lda, Puru Timor no Likisahost ba sira-nia apoiu; ba Fundasaun Desenvolvimento Software Livre '
              '(FDSL), fatin hamutuk ba dezenvolvimentu Linux no software livre iha Timor-Leste; no ba projetu software livre '
              'hotu-hotu ne\'ebé Edukasaun OS uza.',
              'Agradecemos às escolas, aos professores e aos alunos que experimentaram o Edukasaun OS e deram ideias para o '
              'melhorar; à WAWATA BIEN, Lda, à Puru Timor e à Likisahost pelo seu apoio; à Fundasaun Desenvolvimento Software '
              'Livre (FDSL), a casa comum do desenvolvimento do Linux e do software livre em Timor-Leste; e a todos os projetos '
              'de software livre que o Edukasaun OS usa.'),
    ]},
    {'title': ('Oinsá atu uza livru ida-ne\'e', 'Como usar este livro'), 'blocks': [
        ('p', 'Livru ida-ne\'e fahe ba parte neen. Ita-Boot bele lee husi hahú to\'o remata, ka loke de\'it kapítulu ne\'ebé '
              'Ita-Boot presiza. Índise iha pájina tuir mai hatudu kapítulu hotu ho nia pájina.',
              'Este livro está dividido em seis partes. Pode lê-lo do princípio ao fim ou abrir só o capítulo de que precisa. '
              'O índice, na página seguinte, mostra todos os capítulos com a respetiva página.'),
        ('table', ['Parte', 'Saida mak iha'], ['Parte', 'O que contém'], [
            ['I · Hatene Edukasaun OS', 'Saida mak Edukasaun OS, nia parte sira no nia istória husi versaun 0.8 to\'o ' + VERSION + '.'],
            ['II · Instalasaun no hahú', 'Komputadór ne\'ebé presiza, instalasaun husi USB, tama no sai.'],
            ['III · Desktop no programa sira', 'Menu hahú no nia kategoria, Merkadu, programa sira, panel, Sentru Asaun, '
                                               'Eduka-Quick, Eduka-Norra no notifikasaun.'],
            ['IV · Konfigurasaun', 'Pájina hotu Eduka-Settings nian: aparénsia, rede, ekran, son, tekladu, utilizadór, '
                                   'Kontrolu Inan-Aman no seluk tan.'],
            ['V · Tutoriál', 'Servisu loron-loron, pasu-ba-pasu, ba estudante, manorin no administradór.'],
            ['VI · Ajuda no referénsia', 'Problema no solusaun, atallu tekladu, glosáriu, kréditu no lisensa.'],
        ], [
            ['I · Conhecer o Edukasaun OS', 'O que é o Edukasaun OS, as suas partes e a sua história, da versão 0.8 à ' + VERSION + '.'],
            ['II · Instalação e primeiros passos', 'O computador necessário, a instalação a partir de uma pen USB, entrar e sair.'],
            ['III · O ambiente de trabalho e os programas', 'O menu iniciar e as suas categorias, o Merkadu, os programas, o '
                                                             'painel, o Centro de ações, o Eduka-Quick, o Eduka-Norra e as notificações.'],
            ['IV · Definições', 'Todas as páginas do Eduka-Settings: aspeto, rede, ecrã, som, teclado, utilizadores, '
                                'Controlo parental e muito mais.'],
            ['V · Tutoriais', 'O trabalho diário, passo a passo, para alunos, professores e administradores.'],
            ['VI · Ajuda e referência', 'Problemas e soluções, atalhos de teclado, glossário, créditos e licenças.'],
        ]),
        ('h3', 'Oinsá lee testu', 'Como ler o texto'),
        ('ul', [
            'Testu Tetun mosu uluk. Testu Portugés mosu iha okos, ho letra ki\'ik liu no ho kór azúl.',
            'Letra **mean** (bold) hatudu naran butaun, menu ka pájina hanesan mosu iha ekran, ezemplu **Software** ka '
            '**Save & Close**.',
            'Xave tekladu nian mosu iha kaixa: [[Super]], [[Ctrl+Alt+T]]. Sinál "+" katak hanehan xave sira hamutuk.',
            'Seta "→" hatudu dalan: Eduka-Settings → Sound → Clear Sound katak loke Eduka-Settings, hili Sound, depois '
            'tab Clear Sound.',
            'Imajen sira hetan númeru tuir kapítulu (Imajen 6.3 mak imajen terseiru iha kapítulu 6).',
            'Kaixa **Sujestaun** fó dalan lais ida; **Nota** esplika buat ruma; **Importante** hatudu buat ne\'ebé tenke '
            'kuidadu.',
        ], [
            'O texto em tétum aparece primeiro. O texto em português aparece por baixo, em letra mais pequena e a azul.',
            'O **negrito** mostra nomes de botões, menus ou páginas tal como aparecem no ecrã, por exemplo **Software** ou '
            '**Save & Close**.',
            'As teclas aparecem em caixas: [[Super]], [[Ctrl+Alt+T]]. O sinal "+" quer dizer premir as teclas em conjunto.',
            'A seta "→" mostra um caminho: Eduka-Settings → Sound → Clear Sound quer dizer abrir o Eduka-Settings, escolher '
            'Sound e depois o separador Clear Sound.',
            'As imagens estão numeradas por capítulo (a Figura 6.3 é a terceira imagem do capítulo 6).',
            'As caixas **Sugestão** dão um atalho; as caixas **Nota** explicam algo; as caixas **Importante** mostram aquilo '
            'com que é preciso ter cuidado.',
        ]),
        ('h3', 'Lian interface nian', 'A língua da interface'),
        ('p', 'Imajen sira iha livru ida-ne\'e hatudu interface iha lian inglés, tanba naran sira iha inglés mak hanesan iha '
              'komputadór hotu. Edukasaun OS mós ko\'alia Tetun, Portugés, Indonézia no lian seluk: hili lian iha '
              'Eduka-Settings → Language & Time. Iha Tetun ka Portugés, butaun sira hatudu naran tradusaun, maibé fatin no '
              'ikone sira hanesan.',
              'As imagens deste livro mostram a interface em inglês, porque os nomes em inglês são iguais em todos os '
              'computadores. O Edukasaun OS também fala tétum, português, indonésio e outras línguas: escolha a língua em '
              'Eduka-Settings → Language & Time. Em tétum ou em português os botões mostram o nome traduzido, mas o lugar e '
              'os ícones são os mesmos.'),
        ('tip', 'Livru ida-ne\'e halo husi kódigu-fonte Edukasaun Desktop Suite nian (pasta docs/matadalan). Bainhira versaun '
                'foun mosu, livru bele halo fali ho imajen foun.',
                'Este livro é feito a partir do código-fonte do Edukasaun Desktop Suite (pasta docs/matadalan). Quando sair uma '
                'versão nova, o livro pode ser refeito com imagens novas.'),
    ]},
]

PARTS = [
    {'num': 'I', 'title': ('Hatene Edukasaun OS', 'Conhecer o Edukasaun OS'), 'chapters': [
        {'id': 'intro', 'title': ('Bemvindu ba Edukasaun OS', 'Bem-vindo ao Edukasaun OS'), 'guide': 'intro', 'guide_stop': 1},
        ch_history.HISTORY,
    ]},
    {'num': 'II', 'title': ('Instalasaun no hahú', 'Instalação e primeiros passos'), 'chapters': [
        ch_install.INSTALL,
        {'id': 'login', 'title': ('Tama no sai', 'Entrar e sair'), 'guide': 'login'},
    ]},
    {'num': 'III', 'title': ('Desktop no programa sira', 'O ambiente de trabalho e os programas'), 'chapters': [
        {'id': 'menu', 'title': ('Eduka-Desktop: menu hahú', 'Eduka-Desktop: o menu iniciar'), 'guide': 'menu'},
        ch_categories.CATEGORIES,
        {'id': 'software', 'title': ('Merkadu: instala no hasai programa', 'Merkadu: instalar e remover programas'),
         'guide': 'software'},
        {'id': 'sde-apps', 'title': ('Photo, Gallery, Xanara no Taca', 'Photo, Gallery, Xanara e Taca'), 'guide': 'sde-apps'},
        ch_programs.PROGRAMS,
        {'id': 'panel', 'title': ('Eduka-Panel', 'Eduka-Panel'), 'guide': 'panel'},
        {'id': 'action-center', 'title': ('Sentru Asaun', 'Centro de ações'), 'guide': 'action-center'},
        {'id': 'quick', 'title': ('Eduka-Quick', 'Eduka-Quick'), 'guide': 'quick'},
        {'id': 'notch', 'title': ('Eduka-Norra', 'Eduka-Norra'), 'guide': 'notch', 'insert': {
            'notch-snap': [('img', 'settings-notch-buddy',
                            'Eduka-Settings → Eduka-Norra → **Buddy & more**: kolega ki\'ik (ezemplu busa) besik Eduka-Norra.',
                            'Eduka-Settings → Eduka-Norra → **Buddy & more**: o pequeno amigo (por exemplo um gato) junto ao '
                            'Eduka-Norra.')],
            'settings-notch-translate': [('img', 'settings-notch-features',
                                          'Eduka-Settings → Eduka-Norra → **Features**: liriku, vizualizasaun muzika, rádiu '
                                          'no konfigurasaun seluk husi tab sira.',
                                          'Eduka-Settings → Eduka-Norra → **Features**: letras, visualização da música, rádio '
                                          'e outras definições dos separadores.')]}},
        {'id': 'notifications', 'title': ('Notifikasaun', 'Notificações'), 'guide': 'notifications', 'after': [
            ('img', 'settings-notifications',
             'Eduka-Settings → Eduka-Panel → **Notifications**: Keta disturba, tempu ne\'ebé notifikasaun ida hela no istória.',
             'Eduka-Settings → Eduka-Panel → **Notifications**: Não incomodar, o tempo que cada notificação fica e o '
             'histórico.')]},
    ]},
    {'num': 'IV', 'title': ('Konfigurasaun: Eduka-Settings', 'Definições: Eduka-Settings'), 'chapters': [
        {'id': 'settings', 'title': ('Eduka-Settings', 'Eduka-Settings'), 'guide': 'settings'},
        {'id': 'network', 'title': ('Rede, Bluetooth, enerjia, impresora no programa padraun',
                                    'Rede, Bluetooth, energia, impressoras e programas predefinidos'), 'guide': 'network'},
        {'id': 'look', 'title': ('Aparénsia, imajen fundu no letra', 'Aspeto, fundo e tipos de letra'), 'guide': 'look',
         'insert': {'settings-appearance': [
             ('img2', [('settings-fonts', 'Appearance → **Fonts**: letra ba menu, desktop, dokumentu no títulu janela.',
                        'Appearance → **Fonts**: tipos de letra dos menus, do ambiente de trabalho, dos documentos e dos '
                        'títulos das janelas.'),
                       ('settings-effects', 'Appearance → **Effects**: animasaun Eduka-Desktop nian (komputadór ho memória '
                                            '4 GB ka liu).',
                        'Appearance → **Effects**: animações do Eduka-Desktop (computadores com 4 GB de memória ou mais).')]),
             ('img', 'settings-wallpaper',
              'Wallpaper & Desktop → **Wallpaper**: imajen husi /usr/share/EdukasaunOS/Backgrounds, ka imajen rasik ho '
              '**Add pictures…**.',
              'Wallpaper & Desktop → **Wallpaper**: imagens de /usr/share/EdukasaunOS/Backgrounds, ou imagens suas com '
              '**Add pictures…**.'),
             ('img', 'settings-desktopicons',
              'Wallpaper & Desktop → **Desktop Icons**: pasta uma, Lixu, Komputadór no USB iha desktop.',
              'Wallpaper & Desktop → **Desktop Icons**: pasta pessoal, Lixo, Computador e pens USB no ambiente de trabalho.',
              'half')]}},
        {'id': 'desktop-panel', 'title': ('Konfigurasaun Eduka-Desktop, Eduka-Quick no Eduka-Panel',
                                          'Definições do Eduka-Desktop, do Eduka-Quick e do Eduka-Panel'),
         'guide': 'desktop-panel', 'insert': {'settings-desktop': [
             ('img', 'settings-quick',
              'Eduka-Settings → **Eduka-Quick**: tekla, fatin, aparénsia, tamañu no fatia sira lansadór kabuar nian.',
              'Eduka-Settings → **Eduka-Quick**: a tecla, o lugar, o aspeto, o tamanho e as fatias do lançador redondo.')]}},
        {'id': 'windows', 'title': ('Janela, área-servisu no kaptura ekran', 'Janelas, áreas de trabalho e captura de ecrã'),
         'guide': 'windows', 'insert': {'settings-windows': [
             ('img', 'settings-window-manager',
              'Windows & Workspaces → **Windows**, iha okos: programa ne\'ebé la hatán no jestór janela (Openbox).',
              'Windows & Workspaces → **Windows**, mais abaixo: programas que não respondem e o gestor de janelas (Openbox).')]}},
        {'id': 'hang', 'title': ('Programa ne\'ebé la hatán', 'Programas que não respondem'), 'guide': 'hang'},
        {'id': 'display', 'title': ('Ekran no gráfiku', 'Ecrã e gráficos'), 'guide': 'display'},
        {'id': 'sound', 'title': ('Son', 'Som'), 'guide': 'sound'},
        {'id': 'keyboard', 'title': ('Tekladu no atallu', 'Teclado e atalhos'), 'guide': 'keyboard'},
        {'id': 'mouse', 'title': ('Mouse, touchpad, ekran toka no kaneta', 'Rato, touchpad, ecrã tátil e caneta'),
         'guide': 'mouse'},
        {'id': 'system', 'title': ('Utilizadór, lian, asesibilidade no Kontrolu Inan-Aman',
                                   'Utilizadores, língua, acessibilidade e Controlo parental'), 'guide': 'system', 'insert': {
            'settings-language': [('img', 'settings-datetime',
                                   'Language & Time → **Date & Time**: oras no zona oras (Asia/Dili), tuir oras rede.',
                                   'Language & Time → **Date & Time**: a hora e o fuso horário (Asia/Dili), pela hora da '
                                   'rede.')],
            'settings-accessibility': [('img2', [
                ('settings-hearing', 'Accessibility → **Hearing**: estadu hanesan testu no son mono.',
                 'Accessibility → **Hearing**: o estado como texto e o som mono.'),
                ('settings-screenreader', 'Accessibility → **Screen Reader**: Orca lee saida mak iha ekran.',
                 'Accessibility → **Screen Reader**: o Orca lê o que está no ecrã.')])],
            'settings-parental': [('img', 'settings-privacy',
                                   '**Privacy**: hamoos lista arkivu foin loke, imajen ki\'ik no lixu.',
                                   '**Privacy**: limpa a lista dos ficheiros recentes, as miniaturas e o lixo.')]},
         'after': [
             ('img', 'settings-login',
              'Users & Login → **Login Screen**: estilu, kór prinsipál, títulu no imajen; previzaun muda kedas.',
              'Users & Login → **Login Screen**: estilo, cor de destaque, título e imagem; a pré-visualização muda logo.'),
             ('img', 'settings-fingerprint',
              'Users & Login → **Fingerprint**: rejista liman-fuan atu tama no atu konfirma asaun administradór nian.',
              'Users & Login → **Fingerprint**: registar dedos para entrar e para confirmar ações de administrador.',
              'half')]},
        {'id': 'maintenance', 'title': ('Dezempeñu, manutensaun, driver no firmware',
                                        'Desempenho, manutenção, controladores e firmware'), 'guide': 'maintenance'},
        {'id': 'old-pc', 'title': ('Komputadór tuan, Wayland no Compiz', 'Computadores antigos, Wayland e Compiz'),
         'guide': 'old-pc'},
    ]},
    {'num': 'V', 'title': ('Tutoriál', 'Tutoriais'), 'chapters': [
        ch_tutorials.DAILY,
        ch_tutorials.TEACHERS,
    ]},
    {'num': 'VI', 'title': ('Ajuda no referénsia', 'Ajuda e referência'), 'chapters': [
        {'id': 'help', 'title': ('Problema no ajuda', 'Problemas e ajuda'), 'guide': 'help'},
        ch_reference.SHORTCUTS,
        ch_reference.GLOSSARY,
        ch_reference.CREDITS,
    ]},
]
