# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Hugo Moniz do Rego and the Edukasaun OS contributors
# Matadalan Edukasaun OS: the history of the development (formal Tetun, Portuguese).
# The facts come from usr/share/edukasaun-desktop/doc/HISTORY.txt, the
# release notes README_*.txt and packaging/changelog (the dates).

ROWS = [
    # version, date (tet), date (pt), what is new (tet), what is new (pt)
    ('0.8.1 alpha – 0.8.2 alpha', '2026', '2026',
     'Edukasaun Desktop dahuluk: menu hahú Eduka-Desktop ne\'ebé loke ho klik ida, Eduka-Panel ho barra tarefa no programa '
     'fiksa, Eduka-Menu Settings.',
     'O primeiro Edukasaun Desktop: o menu iniciar Eduka-Desktop, que abre com um clique, o Eduka-Panel com a barra de tarefas '
     'e os programas fixados, o Eduka-Menu Settings.'),
    ('0.9.5 – 0.9.11', '30 Set 2026', '30 set. 2026',
     'Naran foun **Edukasaun Desktop Suite**; parte hotu ho versaun hanesan. Buka iha programa hotu, kartaun transparente.',
     'Novo nome **Edukasaun Desktop Suite**; todas as partes com a mesma versão. Pesquisa em todos os programas, cartões '
     'transparentes.'),
    ('0.9.12 – 0.9.16', '30 Set – 1 Out 2026', '30 set. – 1 out. 2026',
     '**Sentru Asaun** foun, menu kabuar, la iha ona área metan bainhira la iha kompozitór, Eduka-Menu-Settings ho dezeñu '
     'foun.',
     'Novo **Centro de ações**, menus arredondados, já não há áreas pretas sem compositor, novo desenho do '
     'Eduka-Menu-Settings.'),
    ('0.9.17 – 0.9.21', '1 – 2 Out 2026', '1 – 2 out. 2026',
     'Konta ida ba sistema live no ISO (edukasaun), ekran tama foun ho imajen utilizadór, kór destake 16, kontrolu '
     'kompozitór.',
     'Uma só conta para o sistema live e a ISO (edukasaun), novo ecrã de entrada com as imagens dos utilizadores, 16 cores '
     'de destaque, verificação do compositor.'),
    ('0.9.22 – 0.9.25', '5 – 21 Out 2026', '5 – 21 out. 2026',
     'Ikone USB iha panel (Loke, Ejeta, Hasai ho seguru), kartaun programa ho tamañu hanesan, aparénsia ida ba programa GTK '
     'no Qt.',
     'Ícone USB no painel (Abrir, Ejetar, Remover com segurança), cartões de programas do mesmo tamanho, um só aspeto para os '
     'programas GTK e Qt.'),
    ('0.10.0 Beta', '25 – 27 Out 2026', '25 – 27 out. 2026',
     'Tema **Eduka-Pastel** sai padraun; lisensa GPL-3 no kréditu iha arkivu hotu; integrasaun ho Debian 13 no LXQt.',
     'O tema **Eduka-Pastel** passa a ser o predefinido; licença GPL-3 e créditos em todos os ficheiros; integração com o '
     'Debian 13 e o LXQt.'),
    ('0.11 RC1 – RC3', '10 – 14 Nov 2026', '10 – 14 nov. 2026',
     '**Eduka-Quick** foun; **Konfigurasaun hotu** ho buka; pájina foun Utilizadór no Letra; ekran tama ho kartaun vidru; '
     'ekran sai ho klik ida.',
     'Novo **Eduka-Quick**; **Todas as definições** com pesquisa; novas páginas Utilizadores e Tipos de letra; ecrã de '
     'entrada com cartões de vidro; ecrã de saída com um clique.'),
    ('0.11 Pre-Stable', '19 Nov 2026', '19 nov. 2026',
     'Kontrolu ikus molok versaun estável; menu loke ho klik ida ka [[Super]]; Eduka-Pastel ho azúl mamar logotipu nian.',
     'Última verificação antes da versão estável; o menu abre com um clique ou com [[Super]]; Eduka-Pastel no azul suave do '
     'logótipo.'),
    ('1.1.28', '29 Nov 2026', '29 nov. 2026',
     'Versaun estável dahuluk: lais iha komputadór tuan (2 GB memória), kategoria Edukasaun tuir nivel eskola, Desinstala '
     'husi menu, SDDM ekran tama ida de\'it.',
     'Primeira versão estável: rápida em computadores antigos (2 GB de memória), categoria Edukasaun por níveis de ensino, '
     'Desinstalar a partir do menu, o SDDM como único ecrã de entrada.'),
    ('1.1.29', '30 Nov 2026', '30 nov. 2026',
     '**Eduka-Notch** foun (oras, múzika, notifikasaun); projetór, TV no ekran daruak; pasta /usr/share/EdukasaunOS.',
     'Novo **Eduka-Notch** (hora, música, notificações); projetores, televisores e segundo ecrã; pasta /usr/share/EdukasaunOS.'),
    ('1.1.30', '1 Dez 2026', '1 dez. 2026',
     'Desktop hahú kedas hafoin ekran tama no iha sistema live; Openbox mak jestór janela.',
     'O ambiente de trabalho começa logo depois do ecrã de entrada e no sistema live; o Openbox é o gestor de janelas.'),
    ('1.2.1 – 1.2.2', '1 Dez 2026', '1 dez. 2026',
     'Wi-Fi no son servisu kedas (driver no firmware); panel Sempre hatudu / Subar / Subar matenek; avizu rai-nakdoko no '
     'tempu; naroman ekran.',
     'Wi-Fi e som funcionam logo (controladores e firmware); painel Sempre visível / Ocultar / Ocultar inteligente; avisos de '
     'sismos e de meteorologia; brilho do ecrã.'),
    ('1.2.3', '6 Dez 2026', '6 dez. 2026',
     'Pasta utilizadór (Documents, Music, Pictures, Videos); son makas liu to\'o 200 %; liriku tuir múzika.',
     'Pastas do utilizador (Documents, Music, Pictures, Videos); som mais alto até 200 %; letras que seguem a música.'),
    ('1.2.7', '6 Dez 2026', '6 dez. 2026',
     'Eduka-Notch sai **Eduka-Norra**; tab foun Apps, Folders, Religion (relijiaun 13) no seluk; pájina Lian.',
     'O Eduka-Notch passa a chamar-se **Eduka-Norra**; novos separadores Apps, Folders, Religion (13 religiões) e outros; '
     'página Língua.'),
    ('1.2.8', '7 Dez 2026', '7 dez. 2026',
     'Notifikasaun iha fatin ida; Wi-Fi ho kódigu QR no kámara; tradusaun ho tradutór; hili IA; feriadu iha kalendáriu.',
     'Notificações num só lugar; Wi-Fi com código QR e câmara; tradução por tradutores; escolha da IA; feriados no calendário.'),
    ('1.2.10', '10 Dez 2026', '10 dez. 2026',
     'Favoritu ualu; oras fatin seluk; notísia edukasaun; eskala ekran ba programa hotu; avizu mundu tomak; kategoria mamuk '
     'subar.',
     'Oito favoritos; horas de outros lugares; notícias de educação; escala do ecrã para todos os programas; avisos do mundo '
     'inteiro; categorias vazias ocultas.'),
    ('1.2.20', '17 Dez 2026', '17 dez. 2026',
     '**Merkadu** (sentru software); Photo, Gallery, Xanara no Taca ba Debian 13; fonte foun EMSC no MET Norway; instalasaun '
     'mamós la ho KDE Plasma; VLC.',
     '**Merkadu** (centro de software); Photo, Gallery, Xanara e Taca para o Debian 13; novas fontes EMSC e MET Norway; '
     'instalação limpa sem o KDE Plasma; VLC.'),
]

HISTORY = {'id': 'history', 'title': ('Istória dezenvolvimentu', 'História do desenvolvimento'), 'blocks': [
    ('p', 'Edukasaun OS moris husi hakarak ida: eskola hotu iha Timor-Leste tenke iha komputadór ne\'ebé servisu di\'ak, '
          'livre no fasil atu uza, iha lian ne\'ebé estudante no manorin ko\'alia. Dezenvolvimentu halo husi Hugo Moniz do '
          'Rego, ho organizasaun STI, Digitalização & Mídia – MCAS no Grupo IDEA, no ho apoiu husi WAWATA BIEN, Lda, Puru '
          'Timor, Likisahost no Fundasaun Desenvolvimento Software Livre (FDSL).',
          'O Edukasaun OS nasceu de um desejo: todas as escolas de Timor-Leste devem ter computadores que funcionem bem, '
          'livres e fáceis de usar, nas línguas que os alunos e os professores falam. O desenvolvimento é de Hugo Moniz do '
          'Rego, com as organizações STI, Digitalização & Mídia – MCAS e Grupo IDEA, e com o apoio da WAWATA BIEN, Lda, da '
          'Puru Timor, da Likisahost e da Fundasaun Desenvolvimento Software Livre (FDSL).'),
    ('p', 'Edukasaun OS hari\'i iha **Debian**, sistema livre ida ne\'ebé eziste dezde 1993 no ne\'ebé famozu ho nia '
          'estabilidade, no iha **LXQt**, sesaun desktop kmaan ida ne\'ebé halai di\'ak iha komputadór tuan. Iha leten, '
          '**Edukasaun Desktop Suite** fó menu, panel no konfigurasaun rasik. Kódigu hotu mak software livre tuir lisensa '
          'GNU GPL versaun 3.',
          'O Edukasaun OS assenta no **Debian**, um sistema livre que existe desde 1993 e é conhecido pela sua estabilidade, e '
          'no **LXQt**, uma sessão de ambiente de trabalho leve que funciona bem em computadores antigos. Por cima, o '
          '**Edukasaun Desktop Suite** traz o seu próprio menu, painel e definições. Todo o código é software livre, nos termos '
          'da licença GNU GPL versão 3.'),
    ('h3', 'Faze alpha: Edukasaun Desktop 0.8', 'Fase alfa: Edukasaun Desktop 0.8'),
    ('p', 'Versaun dahuluk ne\'ebé hakerek iha istória mak **Edukasaun Desktop 0.8.1 alpha**. Nia iha ona parte prinsipál '
          'tolu: **Eduka-Desktop**, menu hahú ne\'ebé loke ho klik ida no taka ho klik ida tan; **Eduka-Panel**, barra iha '
          'ekran okos ho barra tarefa no programa fiksa; no **Eduka-Menu Settings**, atu muda konfigurasaun. Versaun 0.8.2 '
          'alpha hatama ikone husi tema LXQt no hadi\'a barra tarefa.',
          'A primeira versão registada na história é o **Edukasaun Desktop 0.8.1 alpha**. Já tinha as três partes principais: '
          'o **Eduka-Desktop**, o menu iniciar que abre com um clique e fecha com outro; o **Eduka-Panel**, a barra no fundo do '
          'ecrã com a barra de tarefas e os programas fixados; e o **Eduka-Menu Settings**, para mudar as definições. A versão '
          '0.8.2 alpha trouxe os ícones do tema do LXQt e melhorou a barra de tarefas.'),
    ('h3', 'Edukasaun Desktop Suite 0.9 (Setembru – Outubru 2026)', 'Edukasaun Desktop Suite 0.9 (setembro – outubro de 2026)'),
    ('p', 'Husi versaun 0.9.5 projetu hetan naran **Edukasaun Desktop Suite**, no parte hotu hetan númeru versaun hanesan. '
          'Iha semana balun de\'it versaun 0.9.6 to\'o 0.9.25 mosu. Buat importante liu:',
          'A partir da versão 0.9.5 o projeto passou a chamar-se **Edukasaun Desktop Suite**, e todas as partes passaram a ter '
          'o mesmo número de versão. Em poucas semanas saíram as versões 0.9.6 a 0.9.25. O mais importante:'),
    ('ul', [
        '0.9.11: buka iha menu hetan programa hotu, la\'ós de\'it kategoria ne\'ebé hili.',
        '0.9.12: **Sentru Asaun** (relójiu, kalendáriu, volume, butaun sesaun) no menu klik liman-loos ho kantu kabuar.',
        '0.9.14: la iha ona área metan iha panel no menu bainhira komputadór la iha kompozitór.',
        '0.9.17: konta ida de\'it ba sistema live no ISO: **edukasaun**, ho direitu administradór.',
        '0.9.19: ekran tama foun ho imajen utilizadór sira.',
        '0.9.20: kór destake 16 ba desktop tomak.',
        '0.9.22: ikone foun iha panel ba USB, kartaun memória no disku esterna.',
        '0.9.25: tema Eduka ida-idak lori nia tema GTK no kór Qt rasik: aparénsia ida ba programa hotu.',
    ], [
        '0.9.11: a pesquisa do menu encontra todos os programas, não só os da categoria escolhida.',
        '0.9.12: o **Centro de ações** (relógio, calendário, volume, botões da sessão) e menus de contexto com cantos arredondados.',
        '0.9.14: acabaram as áreas pretas no painel e no menu quando o computador não tem compositor.',
        '0.9.17: uma só conta para o sistema live e a ISO: **edukasaun**, com direitos de administrador.',
        '0.9.19: novo ecrã de entrada com as imagens dos utilizadores.',
        '0.9.20: 16 cores de destaque para todo o ambiente de trabalho.',
        '0.9.22: novo ícone no painel para pens USB, cartões de memória e discos externos.',
        '0.9.25: cada tema Eduka traz o seu tema GTK e as suas cores Qt: um só aspeto para todos os programas.',
    ]),
    ('h3', 'Versaun beta no kandidatu (Outubru – Novembru 2026)', 'Versões beta e candidatas (outubro – novembro de 2026)'),
    ('p', '**0.10.0 Beta** (25 Outubru 2026) hatama tema **Eduka-Pastel**, ne\'ebé sai tema padraun, no lisensa GPL-3 ho '
          'kréditu iha arkivu hotu. Versaun **0.11 RC** (kandidatu ba versaun estável) mosu iha Novembru: RC2 hatama '
          '**Eduka-Quick**, lansadór kabuar, no pájina **Konfigurasaun hotu** ho buka; RC3 hatama ekran tama foun ho kartaun '
          'vidru; 0.11 Pre-Stable (19 Novembru) mak kontrolu ikus.',
          'A **0.10.0 Beta** (25 de outubro de 2026) trouxe o tema **Eduka-Pastel**, que passou a ser o predefinido, e a licença '
          'GPL-3 com os créditos em todos os ficheiros. As versões **0.11 RC** (candidatas à versão estável) saíram em '
          'novembro: a RC2 trouxe o **Eduka-Quick**, o lançador redondo, e a página **Todas as definições** com pesquisa; a RC3 '
          'trouxe o novo ecrã de entrada com cartões de vidro; a 0.11 Pre-Stable (19 de novembro) foi a última verificação.'),
    ('h3', 'Versaun estável 1.1 no 1.2 (Novembru – Dezembru 2026)', 'Versões estáveis 1.1 e 1.2 (novembro – dezembro de 2026)'),
    ('p', '**1.1.28** (29 Novembru 2026) mak versaun estável dahuluk. Husi ne\'e ba oin versaun ida hetan naran ho nia '
          'númeru de\'it. Nia halai di\'ak ho memória 2 GB, fahe programa aprendizajen tuir nivel eskola Timor-Leste nian '
          '(Lei de Bases da Educação), no fó **Desinstala…** iha menu. **1.1.29** hatama **Eduka-Notch**, pílula ki\'ik iha '
          'ekran leten, no ajuda ba projetór. Versaun 1.2 hatama Wi-Fi no son ne\'ebé servisu kedas, avizu rai-nakdoko no '
          'tempu, tab barak iha Eduka-Norra (naran foun Eduka-Notch nian dezde 1.2.7), notifikasaun iha fatin ida, Wi-Fi ho '
          'kódigu QR, notísia edukasaun no, iha **1.2.20**, sentru software **Merkadu** ho programa Photo, Gallery, Xanara no '
          'Taca.',
          'A **1.1.28** (29 de novembro de 2026) é a primeira versão estável. A partir daí cada versão tem só o seu número como '
          'nome. Funciona bem com 2 GB de memória, ordena os programas de aprendizagem pelos níveis de ensino de Timor-Leste '
          '(Lei de Bases da Educação) e traz **Desinstalar…** no menu. A **1.1.29** trouxe o **Eduka-Notch**, a pequena pílula '
          'no topo do ecrã, e a ajuda para projetores. As versões 1.2 trouxeram Wi-Fi e som que funcionam logo, avisos de '
          'sismos e de meteorologia, muitos separadores no Eduka-Norra (novo nome do Eduka-Notch desde a 1.2.7), notificações '
          'num só lugar, Wi-Fi com código QR, notícias de educação e, na **1.2.20**, o centro de software **Merkadu** com os '
          'programas Photo, Gallery, Xanara e Taca.'),
    ('h3', 'Versaun sira hotu', 'Todas as versões'),
    ('p', 'Tabela tuir mai hatudu versaun hotu Edukasaun Desktop Suite nian, husi alfa dahuluk to\'o versaun ida-ne\'e, ho '
          'data no buat foun prinsipál. Detalle kompletu iha HISTORY.txt.',
          'A tabela seguinte mostra todas as versões do Edukasaun Desktop Suite, da primeira alfa até esta versão, com a data e '
          'as principais novidades. Os pormenores completos estão no HISTORY.txt.'),
    ('table', ['Versaun', 'Data', 'Buat foun prinsipál'], ['Versão', 'Data', 'Principais novidades'],
     [[r[0], r[1], r[3]] for r in ROWS], [[r[0], r[2], r[4]] for r in ROWS]),
    ('h3', 'Númeru versaun nian', 'Os números das versões'),
    ('p', 'Parte hotu Edukasaun Desktop Suite nian (Eduka-Desktop, Eduka-Panel, Eduka-Menu, Eduka-Settings, Eduka-Quick no '
          'Eduka-Norra) iha númeru versaun hanesan, no pakote Debian **edukasaun-desktop-menu** mós. Merkadu, Photo, Gallery, '
          'Xanara no Taca mai husi projetu **SDE** (Selviana Desktop Environment) ho sira-nia númeru rasik '
          '(0.2.0~alpha4+eduka1). Ita-Boot bele haree versaun iha menu → **About** ka iha Eduka-Settings nia títulu.',
          'Todas as partes do Edukasaun Desktop Suite (Eduka-Desktop, Eduka-Panel, Eduka-Menu, Eduka-Settings, Eduka-Quick e '
          'Eduka-Norra) têm o mesmo número de versão, tal como o pacote Debian **edukasaun-desktop-menu**. O Merkadu, o Photo, '
          'a Gallery, o Xanara e o Taca vêm do projeto **SDE** (Selviana Desktop Environment) com o seu próprio número '
          '(0.2.0~alpha4+eduka1). A versão pode ver-se no menu → **About** ou no título do Eduka-Settings.'),
    ('note', 'Lista kompletu mudansa hotu iha arkivu /usr/share/edukasaun-desktop/doc/HISTORY.txt iha komputadór ida-idak '
             'ne\'ebé iha Edukasaun OS.',
             'A lista completa de todas as alterações está no ficheiro /usr/share/edukasaun-desktop/doc/HISTORY.txt de cada '
             'computador com o Edukasaun OS.'),
]}
