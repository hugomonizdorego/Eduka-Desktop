# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Hugo Moniz do Rego and the Edukasaun OS contributors
# Matadalan Edukasaun OS: every category of the start menu with its programs
# (formal Tetun, Portuguese). The lists are what Eduka-Desktop 1.2.20 shows on
# Debian 13 with the programs that come with Edukasaun Desktop Suite, plus the
# school programs of the examples (installed with Merkadu).


def table(rows):
    """('table', …) of (program, what it does tet, what it does pt) rows."""
    return ('table', ['Programa', 'Saida mak nia halo'], ['Programa', 'O que faz'],
            [[f'**{n}**', t] for n, t, _p in rows], [[f'**{n}**', p] for n, _t, p in rows])


EDU_LEVELS = [
    ('Pre-eskolár (idade 3–5)', 'Pré-escolar (3 a 5 anos)', 'Gamine', 'dezeñu ho mouse ba labarik ki\'ik',
     'desenhar com o rato, para as crianças pequenas'),
    ('Siklu 1 (ano 1–4)', '1.º ciclo (1.º ao 4.º ano)', 'Tux Math, Tux Paint', 'jogu matemátika; dezeñu no pintura',
     'jogo de matemática; desenho e pintura'),
    ('Siklu 2 (ano 5–6)', '2.º ciclo (5.º e 6.º anos)', 'KBruch, KGeography, Klavaro, KTouch',
     'frasaun; jeografia; hakerek ho tekladu', 'frações; geografia; escrever ao teclado'),
    ('Siklu 3 (ano 7–9)', '3.º ciclo (7.º ao 9.º ano)', 'Kalzium', 'tabela periódika kímika nian', 'tabela periódica da química'),
    ('Ensinu sekundáriu (ano 10–12)', 'Ensino secundário (10.º ao 12.º ano)', 'GeoGebra, KmPlot, Qalculate!, Stellarium',
     'jeometria no áljebra; gráfiku funsaun; kalkuladora; planetáriu',
     'geometria e álgebra; gráficos de funções; calculadora; planetário'),
    ('Ensinu superiór no manorin', 'Ensino superior e professores', 'GNU PSPP', 'estatístika', 'estatística'),
    ('Ba idade hotu', 'Para todas as idades', 'Atomix, GoldenDict-ng', 'jogu molékula; disionáriu',
     'jogo de moléculas; dicionário'),
]


def cat(key, tet_title, pt_title, tet_intro, pt_intro, rows, tet_cap, pt_cap):
    return [('h3', tet_title, pt_title), ('p', tet_intro, pt_intro), table(rows),
            ('img', f'menu-cat-{key}', tet_cap, pt_cap)]


CATEGORIES = {'id': 'categories', 'title': ('Kategoria menu nian no programa sira', 'As categorias do menu e os programas'),
              'blocks': [
    ('p', 'Eduka-Desktop fahe programa sira ba kategoria. Kada kategoria mosu de\'it bainhira iha programa ida husi nia; '
          'nia mosu kedas bainhira Ita-Boot instala programa foun, ka lakon bainhira nia programa ikus hasai. Kapítulu ida-ne\'e '
          'hatudu kategoria hotu ho programa sira ne\'ebé mai ho Edukasaun OS ' 'no ho programa eskola balun ne\'ebé instala ho '
          'Merkadu.',
          'O Eduka-Desktop arruma os programas por categorias. Cada categoria só aparece quando tem algum programa; aparece logo '
          'que instala um programa novo e desaparece quando o seu último programa é removido. Este capítulo mostra todas as '
          'categorias com os programas que acompanham o Edukasaun OS e com alguns programas escolares instalados com o Merkadu.'),
    ('table', ['Kategoria', 'Saida mak iha'], ['Categoria', 'O que contém'], [
        ['**All**', 'Programa hotu-hotu, tuir alfabetu.'],
        ['**Edukasaun**', 'Programa aprendizajen, fahe tuir nivel eskola.'],
        ['**Accessories**', 'Ferramenta ki\'ik: editór testu, karakter espesiál, tekladu iha ekran, arkivu kompresadu.'],
        ['**Graphics**', 'Imajen no foto: haree, edita, kaptura ekran.'],
        ['**Internet**', 'Navegadór web, korreiu eletróniku no download.'],
        ['**Office**', 'LibreOffice no PDF: testu, folla kálkulu, aprezentasaun.'],
        ['**Programming**', 'Programa atu aprende programasaun.'],
        ['**Sound & Video**', 'Múzika, vídeo no kontrolu volume.'],
        ['**System Tools**', 'Ferramenta sistema nian: arkivu, terminál, disku, software.'],
        ['**Universal Access**', 'Ajuda ba ema ho difikuldade: tekladu iha ekran.'],
        ['**Preferences**', 'Konfigurasaun LXQt no Openbox nian ne\'ebé Eduka-Settings la kobre.'],
    ], [
        ['**All**', 'Todos os programas, por ordem alfabética.'],
        ['**Edukasaun**', 'Programas de aprendizagem, por níveis de ensino.'],
        ['**Accessories**', 'Pequenas ferramentas: editor de texto, caracteres especiais, teclado no ecrã, ficheiros comprimidos.'],
        ['**Graphics**', 'Imagens e fotografias: ver, editar, capturar o ecrã.'],
        ['**Internet**', 'Navegador web, correio eletrónico e transferências.'],
        ['**Office**', 'LibreOffice e PDF: texto, folhas de cálculo, apresentações.'],
        ['**Programming**', 'Programas para aprender programação.'],
        ['**Sound & Video**', 'Música, vídeo e controlo do volume.'],
        ['**System Tools**', 'Ferramentas do sistema: ficheiros, terminal, discos, software.'],
        ['**Universal Access**', 'Ajuda para pessoas com dificuldades: teclado no ecrã.'],
        ['**Preferences**', 'Definições do LXQt e do Openbox que o Eduka-Settings não cobre.'],
    ]),
    ('img', 'menu-cat-all', 'Kategoria **All**: programa hotu-hotu iha vista Grade.',
     'A categoria **All**: todos os programas na vista em grelha.'),
    ('h3', 'Edukasaun: programa aprendizajen tuir nivel eskola', 'Edukasaun: programas de aprendizagem por níveis de ensino'),
    ('p', 'Kategoria **Edukasaun** fahe programa aprendizajen tuir nivel sistema eskola Timor-Leste nian (Lei de Bases da '
          'Educação). Butaun iha leten (**All levels**, **Pre-school**, **1st cycle** …) hatudu nivel ida de\'it. Edukasaun OS '
          'la lori programa eskola hotu kedas: manorin ka administradór hili sira iha Merkadu, kategoria **Education**. Tabela '
          'tuir mai hatudu ezemplu sira husi Debian ne\'ebé Eduka-Desktop fahe rasik.',
          'A categoria **Edukasaun** arruma os programas de aprendizagem pelos níveis do sistema de ensino de Timor-Leste (Lei de '
          'Bases da Educação). Os botões no topo (**All levels**, **Pre-school**, **1st cycle** …) mostram só um nível. O '
          'Edukasaun OS não traz logo todos os programas escolares: o professor ou o administrador escolhe-os no Merkadu, na '
          'categoria **Education**. A tabela seguinte mostra exemplos do Debian que o Eduka-Desktop arruma sozinho.'),
    ('table', ['Nivel', 'Programa (ezemplu)', 'Ba saida'], ['Nível', 'Programas (exemplos)', 'Para quê'],
     [[a, f'**{c}**', d] for a, _b, c, d, _e in EDU_LEVELS], [[b, f'**{c}**', e] for _a, b, c, _d, e in EDU_LEVELS]),
    ('tip', 'Programa ida bele iha nivel barak. Klik liman-loos programa → **Class level** atu hili nivel rasik; **Automatic** '
            'fó fali hili ba Eduka-Desktop.',
            'Um programa pode pertencer a vários níveis. Clique com o botão direito no programa → **Class level** para escolher os '
            'níveis; **Automatic** devolve a escolha ao Eduka-Desktop.'),
] + cat('accessories', 'Accessories (Asesóriu)', 'Accessories (Acessórios)',
        'Ferramenta ki\'ik ba servisu loron-loron.', 'Pequenas ferramentas para o trabalho diário.', [
            ('Character Map', 'hili no kopia karakter espesiál (á, ç, €, °)', 'escolher e copiar caracteres especiais (á, ç, €, °)'),
            ('FeatherPad', 'editór testu kmaan', 'editor de texto leve'),
            ('LXQt File Archiver', 'arkivu kompresadu husi LXQt', 'ficheiros comprimidos do LXQt'),
            ('Onboard', 'tekladu iha ekran', 'teclado no ecrã'),
            ('Passwords and Keys', 'rai liafuan-xave no xave enkriptasaun', 'guardar palavras-passe e chaves de encriptação'),
            ('picom', 'kompozitór: transparénsia no sombra janela nian', 'compositor: transparências e sombras das janelas'),
            ('Qlipper', 'istória testu ne\'ebé kopia ona', 'histórico do texto copiado'),
            ('Taca', 'loke, halo no hasai arkivu kompresadu (SDE)', 'abrir, criar e extrair ficheiros comprimidos (SDE)'),
        ], 'Kategoria Accessories.', 'A categoria Accessories.') + cat(
        'graphics', 'Graphics (Gráfiku)', 'Graphics (Gráficos)',
        'Imajen no foto.', 'Imagens e fotografias.', [
            ('Gallery', 'biblioteka foto tuir fulan, álbun no fatin (SDE)', 'biblioteca de fotografias por mês, álbuns e lugares (SDE)'),
            ('GNU Image Manipulation Program (GIMP)', 'edita foto no imajen ho ferramenta profisionál',
             'editar fotografias e imagens com ferramentas profissionais'),
            ('LXImage-Qt', 'haree imajen lalais', 'ver imagens rapidamente'),
            ('Photo', 'haree no edita imajen, halo kolajen (SDE)', 'ver e editar imagens, fazer colagens (SDE)'),
            ('ScreenGrab', 'kaptura ekran', 'capturar o ecrã'),
        ], 'Kategoria Graphics.', 'A categoria Graphics.') + cat(
        'internet', 'Internet', 'Internet',
        'Web, korreiu eletróniku no download.', 'Web, correio eletrónico e transferências.', [
            ('Firefox ESR', 'navegadór web, versaun ho apoiu naruk', 'navegador web, versão de suporte alargado'),
            ('Thunderbird', 'korreiu eletróniku, kalendáriu no kontaktu', 'correio eletrónico, calendário e contactos'),
            ('Transmission', 'download arkivu ho BitTorrent', 'transferir ficheiros com o BitTorrent'),
        ], 'Kategoria Internet.', 'A categoria Internet.') + cat(
        'office', 'Office (Eskritóriu)', 'Office (Escritório)',
        'LibreOffice ho nia parte hotu, no Xanara ba dokumentu PDF.',
        'O LibreOffice com todas as suas partes, e o Xanara para documentos PDF.', [
            ('LibreOffice', 'sentru hahú LibreOffice nian', 'o centro inicial do LibreOffice'),
            ('LibreOffice Writer', 'testu, karta, relatóriu', 'textos, cartas, relatórios'),
            ('LibreOffice Calc', 'folla kálkulu: valór estudante, orsamentu, gráfiku', 'folhas de cálculo: notas, orçamentos, gráficos'),
            ('LibreOffice Impress', 'aprezentasaun ba klase', 'apresentações para as aulas'),
            ('LibreOffice Draw', 'dezeñu, diagrama no póster', 'desenhos, diagramas e cartazes'),
            ('LibreOffice Math', 'fórmula matemátika', 'fórmulas matemáticas'),
            ('Xanara', 'lee no edita PDF, asina no proteje (SDE)', 'ler e editar PDF, assinar e proteger (SDE)'),
        ], 'Kategoria Office.', 'A categoria Office.') + cat(
        'programming', 'Programming (Programasaun)', 'Programming (Programação)',
        'Kategoria ne\'e mosu bainhira programa programasaun ida instala ona, ezemplu Thonny.',
        'Esta categoria aparece quando houver um programa de programação instalado, por exemplo o Thonny.', [
            ('Thonny', 'aprende programasaun Python, simples ba estudante', 'aprender a programar em Python, simples para alunos'),
        ], 'Kategoria Programming ho Thonny.', 'A categoria Programming com o Thonny.') + cat(
        'soundvideo', 'Sound & Video (Son no Vídeu)', 'Sound & Video (Som e vídeo)',
        'Rona múzika no haree vídeo.', 'Ouvir música e ver vídeos.', [
            ('Audacious', 'rona múzika no lista múzika', 'ouvir música e listas de reprodução'),
            ('VLC media player', 'haree vídeo no rona múzika, formatu hotu', 'ver vídeos e ouvir música, todos os formatos'),
            ('Volume Control', 'volume detalladu ba programa no aparellu ida-idak',
             'volume detalhado para cada programa e cada dispositivo'),
        ], 'Kategoria Sound & Video.', 'A categoria Sound & Video.') + cat(
        'system', 'System Tools (Ferramenta sistema)', 'System Tools (Ferramentas do sistema)',
        'Ferramenta sistema nian. Balun presiza liafuan-xave administradór.',
        'Ferramentas do sistema. Algumas pedem a palavra-passe de um administrador.', [
            ('Alternatives Configurator', 'hili programa alternativu sistema nian (administradór)',
             'escolher as alternativas do sistema (administrador)'),
            ('GParted', 'jere partisaun disku: kuidadu, bele hamoos dadus', 'gerir partições do disco: cuidado, pode apagar dados'),
            ('Merkadu', 'instala, atualiza no hasai programa', 'instalar, atualizar e remover programas'),
            ('PCManFM-Qt File Manager', 'jestór arkivu', 'gestor de ficheiros'),
            ('qps', 'lista prosesu ne\'ebé halai', 'lista dos processos em execução'),
            ('QTerminal', 'terminál ([[Ctrl+Alt+T]])', 'terminal ([[Ctrl+Alt+T]])'),
            ('QTerminal drop down', 'terminál ne\'ebé tun husi ekran leten', 'terminal que desce do topo do ecrã'),
            ('Zutty', 'terminál kmaan seluk', 'outro terminal leve'),
        ], 'Kategoria System Tools.', 'A categoria System Tools.') + cat(
        'access', 'Universal Access (Asesu universál)', 'Universal Access (Acesso universal)',
        'Ajuda ba ema ne\'ebé labele uza tekladu ka haree ho difikuldade. Eduka-Settings → **Accessibility** iha opsaun '
        'barak liu (letra boot, kontraste aas, lee-na\'in ekran).',
        'Ajuda para quem não consegue usar o teclado ou vê com dificuldade. Eduka-Settings → **Accessibility** tem muitas mais '
        'opções (letra grande, contraste alto, leitor de ecrã).', [
            ('Onboard', 'tekladu iha ekran, ho mouse ka ekran toka', 'teclado no ecrã, com o rato ou o ecrã tátil'),
            ('Onboard Settings', 'aparénsia no hahalok Onboard nian', 'aspeto e comportamento do Onboard'),
        ], 'Kategoria Universal Access.', 'A categoria Universal Access.') + cat(
        'preferences', 'Preferences (Preferénsia)', 'Preferences (Preferências)',
        'Konfigurasaun ki\'ik husi LXQt, Openbox no programa seluk. Konfigurasaun importante hotu iha Eduka-Settings.',
        'Pequenas definições do LXQt, do Openbox e de outros programas. Todas as definições importantes estão no '
        'Eduka-Settings.', [
            ('Alternatives Configurator', 'alternativa sistema nian', 'alternativas do sistema'),
            ('Onboard Settings', 'konfigurasaun tekladu iha ekran', 'definições do teclado no ecrã'),
            ('Openbox Configuration Manager', 'konfigurasaun jestór janela Openbox', 'definições do gestor de janelas Openbox'),
            ('Passwords and Keys', 'liafuan-xave no xave', 'palavras-passe e chaves'),
            ('XScreenSaver Settings', 'protesaun ekran', 'proteção de ecrã'),
        ], 'Kategoria Preferences.', 'A categoria Preferences.') + [
    ('note', 'Programa barak iha menu ho sira-nia naran inglés. Bainhira lian sistema mak Portugés ka Tetun, programa sira '
             'ne\'ebé iha tradusaun hatudu sira-nia naran tradusaun.',
             'Muitos programas aparecem no menu com o nome em inglês. Quando a língua do sistema é o português ou o tétum, os '
             'programas que têm tradução mostram o nome traduzido.'),
]}
