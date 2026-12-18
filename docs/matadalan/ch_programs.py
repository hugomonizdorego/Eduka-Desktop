# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Hugo Moniz do Rego and the Edukasaun OS contributors
# Matadalan Edukasaun OS: the main programs of Edukasaun OS (formal Tetun, Portuguese).

PROGRAMS = {'id': 'programs', 'title': ('Programa sira iha Edukasaun OS', 'Os programas do Edukasaun OS'), 'blocks': [
    ('p', 'Edukasaun OS mai ho programa sira ne\'ebé eskola presiza loron-loron: jestór arkivu, LibreOffice, navegadór web, '
          'korreiu eletróniku, programa múzika no vídeo, no programa SDE (Photo, Gallery, Xanara, Taca). Programa ida-idak bele '
          'hasai, no programa seluk bele instala ho Merkadu.',
          'O Edukasaun OS traz os programas de que uma escola precisa todos os dias: gestor de ficheiros, LibreOffice, navegador '
          'web, correio eletrónico, programas de música e vídeo e os programas do SDE (Photo, Gallery, Xanara, Taca). Cada '
          'programa pode ser removido, e outros podem ser instalados com o Merkadu.'),
    ('h3', 'Jestór arkivu (PCManFM-Qt)', 'Gestor de ficheiros (PCManFM-Qt)'),
    ('p', 'Jestór arkivu loke ho butaun **File Manager** iha menu, ikone ki\'ik iha Eduka-Panel ka ho [[Super+E]]. Iha karuk '
          'mosu fatin sira (pasta uma, Desktop, Lixu, Computer) no pasta favoritu (Documents, Downloads, Music, Pictures, '
          'Videos). Klik dala rua atu loke; klik liman-loos atu kopia, muda naran ka haruka ba Lixu.',
          'O gestor de ficheiros abre-se com o botão **File Manager** do menu, com o pequeno ícone no Eduka-Panel ou com '
          '[[Super+E]]. À esquerda aparecem os lugares (pasta pessoal, Desktop, Lixo, Computer) e os marcadores (Documents, '
          'Downloads, Music, Pictures, Videos). Faça duplo clique para abrir; clique com o botão direito para copiar, mudar o '
          'nome ou enviar para o Lixo.'),
    ('ul', [
        'Kopia: hili arkivu, [[Ctrl+C]], loke pasta seluk, [[Ctrl+V]].',
        'USB: bainhira tau USB, ikone mosu iha Eduka-Panel; uza **Safely remove** molok hasai.',
        'Lixu: arkivu ne\'ebé hasai ba Lixu bele fila fali to\'o Ita-Boot hamamuk Lixu.',
    ], [
        'Copiar: escolha os ficheiros, [[Ctrl+C]], abra outra pasta, [[Ctrl+V]].',
        'Pen USB: quando liga uma pen, aparece um ícone no Eduka-Panel; use **Safely remove** antes de a retirar.',
        'Lixo: os ficheiros enviados para o Lixo podem voltar até esvaziar o Lixo.',
    ]),
    ('h3', 'LibreOffice: testu, folla kálkulu no aprezentasaun', 'LibreOffice: texto, folhas de cálculo e apresentações'),
    ('p', '**LibreOffice Writer** ba testu (lisaun, karta, relatóriu), **Calc** ba folla kálkulu (valór estudante, orsamentu) no '
          '**Impress** ba aprezentasaun. Sira loke no rai mós arkivu Microsoft Office (.docx, .xlsx, .pptx). Atu fahe dokumentu '
          'ne\'ebé ema seluk labele muda, uza **File → Export as PDF**.',
          'O **LibreOffice Writer** serve para textos (lições, cartas, relatórios), o **Calc** para folhas de cálculo (notas dos '
          'alunos, orçamentos) e o **Impress** para apresentações. Também abrem e guardam ficheiros do Microsoft Office (.docx, '
          '.xlsx, .pptx). Para partilhar um documento que os outros não possam alterar, use **File → Export as PDF**.'),
    ('img', 'prog-writer', 'LibreOffice Writer ho lisaun matemátika ba klase 7A.',
     'O LibreOffice Writer com uma lição de matemática para a turma 7A.'),
    ('img', 'prog-calc', 'LibreOffice Calc ho valór klase ida; koluna Média sura rasik ho fórmula =AVERAGE().',
     'O LibreOffice Calc com as notas de uma turma; a coluna Média calcula sozinha com a fórmula =AVERAGE().'),
    ('tip', 'Rai servisu beibeik ho [[Ctrl+S]]. Formatu LibreOffice nian (.odt, .ods, .odp) mak formatu livre no estandarte '
            'ISO.',
            'Guarde o trabalho com frequência com [[Ctrl+S]]. Os formatos do LibreOffice (.odt, .ods, .odp) são formatos livres '
            'e normas ISO.'),
    ('h3', 'Internet: Firefox ESR no Thunderbird', 'Internet: Firefox ESR e Thunderbird'),
    ('p', '**Firefox ESR** mak navegadór web ho versaun apoiu naruk (Extended Support Release): nia hetan atualizasaun '
          'seguransa durante tempu naruk la muda nia aparénsia, di\'ak ba eskola. **Thunderbird** jere korreiu eletróniku, '
          'kalendáriu no kontaktu.',
          'O **Firefox ESR** é o navegador web na versão de suporte alargado (Extended Support Release): recebe atualizações de '
          'segurança durante muito tempo sem mudar de aspeto, o que é bom para as escolas. O **Thunderbird** gere o correio '
          'eletrónico, o calendário e os contactos.'),
    ('img', 'prog-firefox', 'Firefox ESR iha loke dahuluk.', 'O Firefox ESR na primeira abertura.'),
    ('h3', 'Múzika no vídeo', 'Música e vídeo'),
    ('p', '**VLC** toka kuaze formatu vídeo no múzika hotu, mós DVD no CD. **Audacious** mak programa múzika kmaan ho lista '
          'múzika. Bainhira programa ida toka, Eduka-Norra hatudu múzika no nia liriku, no botaun iha Sentru Asaun kontrola '
          'nia.',
          'O **VLC** reproduz quase todos os formatos de vídeo e de música, também DVD e CD. O **Audacious** é um programa de '
          'música leve com listas de reprodução. Quando um programa toca, o Eduka-Norra mostra a música e a letra, e os botões do '
          'Centro de ações controlam-no.'),
    ('img', 'prog-vlc', 'VLC media player.', 'O VLC media player.', 'half'),
    ('h3', 'Programa eskola', 'Programas escolares'),
    ('p', 'Programa eskola instala ho Merkadu (kategoria **Education**) no mosu iha kategoria **Edukasaun** tuir nivel. Ezemplu '
          'sira iha imajen sira mak programa livre husi Debian: **Tux Paint** ba labarik atu dezeña, **Kalzium** ba kímika no '
          '**GeoGebra** ba matemátika.',
          'Os programas escolares instalam-se com o Merkadu (categoria **Education**) e aparecem na categoria **Edukasaun** por '
          'níveis. Os exemplos das imagens são programas livres do Debian: o **Tux Paint** para as crianças desenharem, o '
          '**Kalzium** para a química e o **GeoGebra** para a matemática.'),
    ('img2', [('prog-tuxpaint', 'Tux Paint: dezeñu ba labarik.', 'Tux Paint: desenho para crianças.'),
              ('prog-kalzium', 'Kalzium: tabela periódika.', 'Kalzium: a tabela periódica.')]),
    ('img', 'prog-geogebra', 'GeoGebra: jeometria, áljebra no gráfiku.', 'GeoGebra: geometria, álgebra e gráficos.'),
    ('h3', 'Terminál', 'Terminal'),
    ('p', 'Terminál (QTerminal) loke ho [[Ctrl+Alt+T]]. Nia ba utilizadór ne\'ebé hatene ona komandu Linux. Servisu loron-loron '
          'hotu bele halo la ho terminál: Eduka-Settings, Merkadu no jestór arkivu kobre buat hotu.',
          'O terminal (QTerminal) abre-se com [[Ctrl+Alt+T]]. É para utilizadores que já conhecem os comandos do Linux. Todo o '
          'trabalho diário pode ser feito sem terminal: o Eduka-Settings, o Merkadu e o gestor de ficheiros cobrem tudo.'),
    ('img', 'prog-terminal', 'QTerminal ho lista arkivu pasta Eskola nian.', 'O QTerminal com a lista dos ficheiros da pasta Eskola.',
     'half'),
]}
