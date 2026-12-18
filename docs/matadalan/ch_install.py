# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Hugo Moniz do Rego and the Edukasaun OS contributors
# Matadalan Edukasaun OS: requirements and installation (formal Tetun, Portuguese).
# The facts: About (2 GB / 4 GB, computers from 2010), README.md (live
# session, the account edukasaun, the installer creates the owner's account,
# the live account is locked and hidden), README_1.2.20.txt (the packages).

INSTALL = {'id': 'install', 'title': ('Instala Edukasaun OS', 'Instalar o Edukasaun OS'), 'blocks': [
    ('p', 'Kapítulu ida-ne\'e esplika saida mak komputadór presiza, oinsá atu prepara USB instalasaun, oinsá atu koko '
          'Edukasaun OS ho sistema live, oinsá atu instala iha disku no saida mak tenke halo hafoin instalasaun.',
          'Este capítulo explica o que o computador precisa, como preparar a pen USB de instalação, como experimentar o '
          'Edukasaun OS com o sistema live, como instalá-lo no disco e o que fazer depois da instalação.'),
    ('h3', 'Komputadór ne\'ebé presiza', 'O computador necessário'),
    ('p', 'Edukasaun OS halo ba komputadór eskola nian husi tinan 2010 to\'o ohin loron. Nia halai kmaan ho memória 2 GB; '
          'ho memória 4 GB ka liu nia mós hatudu transparénsia, vidru no efeitu.',
          'O Edukasaun OS foi feito para os computadores das escolas, de 2010 até hoje. Funciona sem esforço com 2 GB de '
          'memória; com 4 GB ou mais mostra também transparências, vidro e efeitos.'),
    ('table', ['Parte', 'Mínimu', 'Rekomendadu'], ['Componente', 'Mínimo', 'Recomendado'], [
        ['Prosesadór', '64-bit (x86-64, Intel ka AMD), husi 2010', '2 núkleu ka liu'],
        ['Memória (RAM)', '2 GB', '4 GB ka liu (transparénsia no efeitu)'],
        ['Disku', '25 GB (sistema uza besik 8 GB)', '64 GB ka liu, SSD'],
        ['Ekran', '1024 × 600', '1366 × 768 ka liu'],
        ['USB ba instalasaun', '8 GB', '16 GB, USB 3'],
        ['Internet', 'La presiza atu instala', 'Ba atualizasaun, Merkadu, tempu no avizu'],
    ], [
        ['Processador', '64 bits (x86-64, Intel ou AMD), de 2010 em diante', '2 núcleos ou mais'],
        ['Memória (RAM)', '2 GB', '4 GB ou mais (transparências e efeitos)'],
        ['Disco', '25 GB (o sistema ocupa cerca de 8 GB)', '64 GB ou mais, SSD'],
        ['Ecrã', '1024 × 600', '1366 × 768 ou mais'],
        ['Pen USB para a instalação', '8 GB', '16 GB, USB 3'],
        ['Internet', 'Não é precisa para instalar', 'Para atualizações, Merkadu, meteorologia e avisos'],
    ]),
    ('note', 'Iha komputadór ho memória ki\'ik, Edukasaun OS hili rasik modu kmaan: la iha transparénsia no efeitu, no menu '
             'loke lais liu. Kapítulu "Komputadór tuan, Wayland no Compiz" esplika konfigurasaun seluk.',
             'Em computadores com pouca memória, o Edukasaun OS escolhe sozinho o modo leve: sem transparências nem efeitos, e '
             'com o menu a abrir mais depressa. O capítulo "Computadores antigos, Wayland e Compiz" explica outras definições.'),
    ('h3', 'Prepara USB instalasaun', 'Preparar a pen USB de instalação'),
    ('steps', [
        ('Hetan imajen Edukasaun OS (arkivu ida ho naran remata ho **.iso**) husi pájina ofisiál www.edukasaunos.tl ka husi '
         'koordenadór informátika eskola nian.',
         'Obtenha a imagem do Edukasaun OS (um ficheiro cujo nome termina em **.iso**) na página oficial www.edukasaunos.tl '
         'ou com o coordenador de informática da escola.'),
        ('Tau USB (8 GB ka liu) iha komputadór seluk. Buat hotu iha USB ne\'e sei lakon, entaun rai uluk arkivu importante.',
         'Ligue uma pen USB (8 GB ou mais) a outro computador. Tudo o que estiver na pen será apagado; guarde antes os '
         'ficheiros importantes.'),
        ('Hakerek imajen ba USB ho programa ida: iha Windows **Rufus** ka **balenaEtcher**; iha Linux **balenaEtcher** ka '
         '**Disks** (Restore Disk Image). Hili arkivu .iso, hili USB, depois hahú.',
         'Grave a imagem na pen com um programa: no Windows o **Rufus** ou o **balenaEtcher**; no Linux o **balenaEtcher** ou '
         'o **Discos** (Restaurar imagem de disco). Escolha o ficheiro .iso, escolha a pen e comece.'),
        ('Bainhira programa dehan katak remata ona, hasai USB ho seguru.',
         'Quando o programa disser que terminou, retire a pen com segurança.'),
    ]),
    ('warn', 'Labele kopia de\'it arkivu .iso ba USB hanesan arkivu baibain: komputadór sei la hahú husi nia. Tenke uza '
             'programa ida ne\'ebé hakerek imajen.',
             'Não basta copiar o ficheiro .iso para a pen como um ficheiro normal: o computador não arranca a partir dela. É '
             'preciso usar um programa que grave a imagem.'),
    ('h3', 'Hahú komputadór husi USB', 'Arrancar o computador a partir da pen USB'),
    ('steps', [
        ('Tau USB iha komputadór ne\'ebé Ita-Boot hakarak instala Edukasaun OS, depois liga ka hahú fali komputadór.',
         'Ligue a pen ao computador onde quer instalar o Edukasaun OS e ligue ou reinicie o computador.'),
        ('Lalais, hanehan xave menu hahú (boot menu). Xave depende ba marka: dala barak [[F12]], [[F9]], [[F11]], [[F8]] ka '
         '[[Esc]]. Ekran dahuluk komputadór nian dala barak hatudu xave ne\'e.',
         'Logo a seguir, prima a tecla do menu de arranque (boot menu). A tecla depende da marca: muitas vezes [[F12]], [[F9]], '
         '[[F11]], [[F8]] ou [[Esc]]. O primeiro ecrã do computador mostra muitas vezes essa tecla.'),
        ('Iha lista, hili USB (dala barak ho naran marka USB nian ka "UEFI: USB").',
         'Na lista, escolha a pen (muitas vezes com o nome da marca da pen ou "UEFI: USB").'),
        ('Menu imajen Edukasaun OS nian mosu. Hili opsaun dahuluk atu hahú sistema live.',
         'Aparece o menu da imagem do Edukasaun OS. Escolha a primeira opção para arrancar o sistema live.'),
    ]),
    ('tip', 'Se komputadór la hahú husi USB, loke konfigurasaun BIOS/UEFI (dala barak ho [[F2]] ka [[Del]]) no haree katak '
            'hahú husi USB permite.',
            'Se o computador não arrancar a partir da pen, abra as definições do BIOS/UEFI (muitas vezes com [[F2]] ou [[Del]]) '
            'e confirme que o arranque por USB está permitido.'),
    ('h3', 'Koko ho sistema live', 'Experimentar com o sistema live'),
    ('p', 'Sistema live hahú Edukasaun OS husi USB, la muda buat ida iha disku. Nia tama rasik ba Eduka-Desktop ho konta '
          '**edukasaun** (liafuan-xave **edukasaun**), entaun Ita-Boot bele koko menu, Wi-Fi, son no programa sira molok '
          'instala. Buat ne\'ebé Ita-Boot rai iha sistema live sei lakon bainhira komputadór hamate.',
          'O sistema live arranca o Edukasaun OS a partir da pen sem mudar nada no disco. Entra sozinho no Eduka-Desktop com a '
          'conta **edukasaun** (palavra-passe **edukasaun**), por isso pode experimentar o menu, o Wi-Fi, o som e os programas '
          'antes de instalar. O que guardar no sistema live perde-se quando o computador se desligar.'),
    ('img', 'live-desktop', 'Desktop Edukasaun OS nian: hanesan iha sistema live no hafoin instalasaun.',
     'O ambiente de trabalho do Edukasaun OS: igual no sistema live e depois da instalação.'),
    ('h3', 'Instala iha disku', 'Instalar no disco'),
    ('p', 'Iha sistema live, loke programa instalasaun (instaladór) husi desktop ka husi menu. Instaladór husu buat balun, '
          'pájina ida-idak, no depois kopia Edukasaun OS ba disku.',
          'No sistema live, abra o programa de instalação (o instalador) a partir do ambiente de trabalho ou do menu. O '
          'instalador faz algumas perguntas, página a página, e depois copia o Edukasaun OS para o disco.'),
    ('steps', [
        ('**Lian**: hili lian instalasaun no sistema nian (ezemplu Tetun, Portugés ka English).',
         '**Língua**: escolha a língua da instalação e do sistema (por exemplo tétum, português ou inglês).'),
        ('**Fatin no oras**: hili Asia/Dili (Timor-Leste) atu relójiu loos.',
         '**Localização e hora**: escolha Asia/Dili (Timor-Leste) para que o relógio fique certo.'),
        ('**Tekladu**: hili tekladu ne\'ebé iha komputadór (ezemplu English (US) ka Portuguese). Ita-Boot bele koko iha '
         'kaixa testu.',
         '**Teclado**: escolha o teclado do computador (por exemplo English (US) ou Portuguese). Pode experimentá-lo na caixa '
         'de texto.'),
        ('**Disku (partisaun)**: hili **Hamoos disku** atu uza disku tomak ba Edukasaun OS, ka instala hamutuk ho sistema '
         'seluk ne\'ebé iha ona.',
         '**Disco (partições)**: escolha **Apagar o disco** para usar o disco todo para o Edukasaun OS, ou instale ao lado de '
         'outro sistema que já exista.'),
        ('**Utilizadór**: hakerek Ita-Boot nia naran, naran tama (login), naran komputadór no liafuan-xave. Konta ida-ne\'e '
         'sai administradór komputadór nian.',
         '**Utilizador**: escreva o seu nome, o nome de entrada (login), o nome do computador e a palavra-passe. Esta conta '
         'será a do administrador do computador.'),
        ('**Rezumu**: lee saida mak sei akontese, depois hahú instalasaun. Kopia dura minutu balun.',
         '**Resumo**: leia o que vai acontecer e comece a instalação. A cópia demora alguns minutos.'),
        ('**Remata**: hahú fali komputadór no hasai USB bainhira ekran husu.',
         '**Concluir**: reinicie o computador e retire a pen quando o ecrã o pedir.'),
    ]),
    ('warn', '**Hamoos disku** hamoos buat hotu iha disku ne\'e. Rai uluk arkivu importante iha USB ka disku seluk.',
             '**Apagar o disco** apaga tudo o que está nesse disco. Guarde antes os ficheiros importantes numa pen ou noutro '
             'disco.'),
    ('note', 'Pájina instaladór nian bele diferente uitoan tuir edisaun imajen Edukasaun OS nian, maibé pergunta sira '
             'hanesan: lian, fatin, tekladu, disku no utilizadór.',
             'As páginas do instalador podem variar um pouco conforme a edição da imagem do Edukasaun OS, mas as perguntas são '
             'as mesmas: língua, localização, teclado, disco e utilizador.'),
    ('h3', 'Hahú dahuluk', 'O primeiro arranque'),
    ('p', 'Hafoin hahú fali, ekran tama mosu ho konta ne\'ebé Ita-Boot halo. Konta live **edukasaun** taka no subar rasik '
          'iha hahú dahuluk (nia arkivu sira hela). Iha tama dahuluk, Edukasaun OS prepara konta: pasta Documents, Downloads, '
          'Music, Pictures no Videos, tema Eduka-Pastel, no programa padraun (Photo ba imajen, Xanara ba PDF, Taca ba arkivu '
          'kompresadu).',
          'Depois de reiniciar, aparece o ecrã de entrada com a conta que criou. A conta live **edukasaun** é bloqueada e '
          'escondida sozinha no primeiro arranque (os seus ficheiros ficam). Na primeira entrada, o Edukasaun OS prepara a '
          'conta: as pastas Documents, Downloads, Music, Pictures e Videos, o tema Eduka-Pastel e os programas predefinidos '
          '(Photo para imagens, Xanara para PDF, Taca para ficheiros comprimidos).'),
    ('img', 'login-users', 'Ekran tama Edukasaun OS nian ho konta sira komputadór nian.',
     'O ecrã de entrada do Edukasaun OS com as contas do computador.'),
    ('h3', 'Hafoin instalasaun: lista kontrolu', 'Depois da instalação: lista de verificação'),
    ('steps', [
        ('Liga ba internet: klik ikone rede iha Eduka-Panel no hili Wi-Fi (kapítulu Eduka-Panel).',
         'Ligue-se à internet: clique no ícone da rede no Eduka-Panel e escolha o Wi-Fi (capítulo Eduka-Panel).'),
        ('Atualiza sistema: menu → **Software** → **Updates** → **Update the System…** (kapítulu Merkadu).',
         'Atualize o sistema: menu → **Software** → **Updates** → **Update the System…** (capítulo Merkadu).'),
        ('Hili lian Ita-Boot nian: Eduka-Settings → **Language & Time** (kapítulu Utilizadór, lian…).',
         'Escolha a sua língua: Eduka-Settings → **Language & Time** (capítulo Utilizadores, língua…).'),
        ('Halo konta ba manorin no estudante: Eduka-Settings → **Users & Login** (tutoriál "Halo konta ba klase ida").',
         'Crie contas para os professores e os alunos: Eduka-Settings → **Users & Login** (tutorial "Criar uma conta para '
         'uma turma").'),
        ('Instala programa aprendizajen: **Software** → kategoria **Education** (tutoriál "Instala programa eskola nian").',
         'Instale programas de aprendizagem: **Software** → categoria **Education** (tutorial "Instalar um programa da '
         'escola").'),
        ('Haree impresora no projetór: Eduka-Settings → **Printers** no **Display & Power**.',
         'Verifique a impressora e o projetor: Eduka-Settings → **Printers** e **Display & Power**.'),
    ]),
    ('h3', 'Ba administradór: Edukasaun Desktop Suite iha Debian 13', 'Para administradores: o Edukasaun Desktop Suite no Debian 13'),
    ('p', 'Iha komputadór ne\'ebé iha ona Debian 13 ho LXQt, administradór bele instala Edukasaun Desktop Suite husi nia '
          'pakote sira: edukasaun-desktop-menu no pakote SDE lima (merkadu, sde-photo, sde-gallery, xanara, taca). Instala '
          'sira hamutuk ho apt, atu apt bele lori mós programa sira ne\'ebé pakote rekomenda. Arkivu README_1.2.20.txt '
          'hatudu liña instalasaun kompletu.',
          'Num computador que já tenha o Debian 13 com o LXQt, o administrador pode instalar o Edukasaun Desktop Suite a partir '
          'dos seus pacotes: edukasaun-desktop-menu e os cinco pacotes do SDE (merkadu, sde-photo, sde-gallery, xanara, taca). '
          'Instale-os em conjunto com o apt, para que o apt traga também os programas que os pacotes recomendam. O ficheiro '
          'README_1.2.20.txt mostra a linha de instalação completa.'),
]}
