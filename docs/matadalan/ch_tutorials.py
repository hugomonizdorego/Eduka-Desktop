# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Hugo Moniz do Rego and the Edukasaun OS contributors
# Matadalan Edukasaun OS: step-by-step tutorials (formal Tetun, Portuguese).
# The names of buttons and pages are those of Edukasaun Desktop Suite 1.2.20
# and Merkadu 0.2.0 (English interface, as in the pictures).


def tut(tet_title, pt_title, tet_goal, pt_goal, steps, extra=()):
    return [('h3', tet_title, pt_title), ('p', tet_goal, pt_goal), ('steps', steps)] + list(extra)


DAILY = {'id': 'tutorials-daily', 'title': ('Tutoriál ba loron-loron', 'Tutoriais para o dia a dia'), 'blocks': [
    ('p', 'Tutoriál sira iha kapítulu ida-ne\'e esplika, pasu-ba-pasu, servisu ne\'ebé estudante no manorin halo beibeik. '
          'Kapítulu seluk iha livru ida-ne\'e esplika detalle liu.',
          'Os tutoriais deste capítulo explicam, passo a passo, tarefas que alunos e professores fazem muitas vezes. Os outros '
          'capítulos deste livro explicam os pormenores.'),
] + tut('1. Liga ba Wi-Fi', '1. Ligar-se ao Wi-Fi',
        'Atu uza internet, komputadór tenke liga ba rede ida.', 'Para usar a internet, o computador tem de estar ligado a uma rede.', [
            ('Klik ikone rede iha sorin loos Eduka-Panel. Lista rede Wi-Fi sira mosu.',
             'Clique no ícone da rede, à direita do Eduka-Panel. Aparece a lista das redes Wi-Fi.'),
            ('Klik naran rede eskola nian (ezemplu Eskola-WiFi).', 'Clique no nome da rede da escola (por exemplo Eskola-WiFi).'),
            ('Hakerek liafuan-xave Wi-Fi nian no klik **Connect**. Ka klik **Scan its QR code instead** no hatudu kódigu QR '
             'Wi-Fi nian ba kámara: komputadór liga kedas.',
             'Escreva a palavra-passe do Wi-Fi e clique em **Connect**. Ou clique em **Scan its QR code instead** e mostre o '
             'código QR do Wi-Fi à câmara: o computador liga-se logo.'),
            ('Bainhira liga ona, mensajen **Connected to …** mosu. Komputadór hanoin rede ne\'e ba tempu tuir mai.',
             'Quando estiver ligado, aparece a mensagem **Connected to …**. O computador lembra-se desta rede para a próxima '
             'vez.'),
        ], [('note', 'Bainhira Ita-Boot liga Eduka-Norra (Eduka-Settings → **Eduka-Norra**), ikone rede muda ba Eduka-Norra: loke '
                     'tab **Wi-Fi & Bluetooth**, klik dala rua iha rede, hakerek liafuan-xave no hanehan [[Enter]].',
             'Quando o Eduka-Norra está ligado (Eduka-Settings → **Eduka-Norra**), o ícone da rede passa para o Eduka-Norra: abra '
             'o separador **Wi-Fi & Bluetooth**, faça duplo clique na rede, escreva a palavra-passe e prima [[Enter]].')]) + tut(
        '2. Rai servisu iha USB', '2. Guardar o trabalho numa pen USB',
        'USB mak dalan fasil atu lori arkivu ba komputadór seluk.', 'A pen USB é uma forma fácil de levar ficheiros para outro computador.', [
            ('Tau USB iha komputadór. Ikone USB mosu iha Eduka-Panel.', 'Ligue a pen ao computador. Aparece o ícone USB no Eduka-Panel.'),
            ('Klik ikone USB → **Open**. Jestór arkivu loke USB nia konteúdu.',
             'Clique no ícone USB → **Open**. O gestor de ficheiros abre o conteúdo da pen.'),
            ('Iha jestór arkivu, hili arkivu sira iha Documents, hanehan [[Ctrl+C]], loke USB no hanehan [[Ctrl+V]].',
             'No gestor de ficheiros, escolha os ficheiros em Documents, prima [[Ctrl+C]], abra a pen e prima [[Ctrl+V]].'),
            ('Molok hasai USB: klik ikone USB → **Safely remove**. USB nia lampu mate; agora Ita-Boot bele hasai nia.',
             'Antes de retirar a pen: clique no ícone USB → **Safely remove**. A luz da pen apaga-se; agora pode retirá-la.'),
        ], [('warn', 'Hasai USB molok **Eject** ka **Safely remove** bele estraga arkivu sira.',
             'Retirar a pen antes de **Eject** ou **Safely remove** pode estragar os ficheiros.')]) + tut(
        '3. Imprime dokumentu ida', '3. Imprimir um documento',
        'Impresora rede no USB barak mosu rasik.', 'A maior parte das impressoras de rede e USB aparece sozinha.', [
            ('Iha programa (ezemplu LibreOffice Writer), hili **File → Print…** ka hanehan [[Ctrl+P]].',
             'No programa (por exemplo o LibreOffice Writer), escolha **File → Print…** ou prima [[Ctrl+P]].'),
            ('Hili impresora, númeru kópia no pájina sira, depois klik **Print**.',
             'Escolha a impressora, o número de cópias e as páginas e clique em **Print**.'),
            ('Atu hili impresora padraun ka imprime pájina teste: Eduka-Settings → **Printers**.',
             'Para escolher a impressora predefinida ou imprimir uma página de teste: Eduka-Settings → **Printers**.'),
        ]) + tut('4. Kaptura no grava ekran', '4. Capturar e gravar o ecrã',
        'Kaptura ekran di\'ak atu hatudu buat ruma ba manorin ka kolega.', 'As capturas de ecrã servem para mostrar algo ao professor ou aos colegas.', [
            ('[[Print]]: ekran tomak. [[Alt+Print]]: janela ativa. [[Super+Shift+S]]: parte ida husi ekran.',
             '[[Print]]: o ecrã inteiro. [[Alt+Print]]: a janela ativa. [[Super+Shift+S]]: uma parte do ecrã.'),
            ('[[Super+Print]] rai kedas imajen iha pasta Pictures/Screenshots.',
             '[[Super+Print]] guarda logo a imagem na pasta Pictures/Screenshots.'),
            ('Atu grava vídeo ekran nian: [[Super+Alt+R]]. Butaun mean **REC** mosu iha Eduka-Panel; klik nia ka hanehan '
             '[[Super+Alt+R]] fali atu para. Vídeu rai iha Videos/Screen recordings.',
             'Para gravar um vídeo do ecrã: [[Super+Alt+R]]. Aparece o botão vermelho **REC** no Eduka-Panel; clique nele ou '
             'prima de novo [[Super+Alt+R]] para parar. O vídeo fica em Videos/Screen recordings.'),
        ]) + tut('5. Muda lian', '5. Mudar a língua',
        'Konta ida-idak bele iha nia lian rasik.', 'Cada conta pode ter a sua própria língua.', [
            ('Loke Eduka-Settings ([[Super+I]]) → **Language & Time** → **Language & Startup**.',
             'Abra o Eduka-Settings ([[Super+I]]) → **Language & Time** → **Language & Startup**.'),
            ('Iha **Language**, hili lian (ezemplu Tetun, Português ka Bahasa Indonesia), depois klik **Save & Close**.',
             'Em **Language**, escolha a língua (por exemplo Tetun, Português ou Bahasa Indonesia) e clique em **Save & Close**.'),
            ('Eduka-Desktop, Eduka-Panel no Eduka-Norra muda kedas. Programa seluk muda bainhira Ita-Boot sai husi sesaun no tama '
             'fali.',
             'O Eduka-Desktop, o Eduka-Panel e o Eduka-Norra mudam logo. Os outros programas mudam depois de sair da sessão e '
             'entrar de novo.'),
        ]) + tut('6. Muda imajen fundu no tema', '6. Mudar o fundo e o tema',
        'Desktop bele hetan aparénsia tuir gostu.', 'O ambiente de trabalho pode ter o aspeto que preferir.', [
            ('Eduka-Settings → **Wallpaper & Desktop** → **Wallpaper**: klik imajen ida, ka **Add pictures…** atu uza imajen '
             'rasik.',
             'Eduka-Settings → **Wallpaper & Desktop** → **Wallpaper**: clique numa imagem, ou em **Add pictures…** para usar '
             'imagens suas.'),
            ('Eduka-Settings → **Appearance** → **Theme**: hili tema ida husi hitu. Desktop tomak muda kedas.',
             'Eduka-Settings → **Appearance** → **Theme**: escolha um dos sete temas. Todo o ambiente muda logo.'),
            ('Iha okos, **Accent color** hili kór ba butaun no seleksaun sira.',
             'Em baixo, **Accent color** escolhe a cor dos botões e das seleções.'),
        ]) + tut('7. Liga projetór ka ekran daruak', '7. Ligar um projetor ou um segundo ecrã',
        'Ba aprezentasaun iha klase.', 'Para apresentações na aula.', [
            ('Liga kabu HDMI ka VGA projetór nian.', 'Ligue o cabo HDMI ou VGA do projetor.'),
            ('Janela ida mosu no husu saida mak atu hatudu: **Only this screen**, **Duplicate** (imajen hanesan iha ekran rua), '
             '**Extend** (desktop luan ida iha ekran rua) ka **Only the second screen**. Klik ida ka hanehan nia númeru.',
             'Aparece uma janela que pergunta o que mostrar: **Only this screen**, **Duplicate** (a mesma imagem nos dois '
             'ecrãs), **Extend** (um ambiente largo sobre os dois ecrãs) ou **Only the second screen**. Clique numa opção ou '
             'prima o seu número.'),
            ('Iha tempu hotu: [[Super+P]], ka Eduka-Settings → **Display & Power** → **Display**.',
             'A qualquer momento: [[Super+P]], ou Eduka-Settings → **Display & Power** → **Display**.'),
        ]) + tut('8. Halo programa favoritu', '8. Escolher programas favoritos',
        'Programa favoritu mosu iha menu, iha Eduka-Quick no iha Eduka-Norra.', 'Os favoritos aparecem no menu, no Eduka-Quick e no Eduka-Norra.', [
            ('Loke menu ([[Super]]) no buka programa.', 'Abra o menu ([[Super]]) e procure o programa.'),
            ('Klik liman-loos → **Add to Favorites** (to\'o programa ualu).',
             'Clique com o botão direito → **Add to Favorites** (até oito programas).'),
            ('Atu hasai: klik liman-loos iha favoritu → **Remove from Favorites**.',
             'Para retirar: clique com o botão direito no favorito → **Remove from Favorites**.'),
        ]) + tut('9. Hakerek nota no kartaun aprende', '9. Escrever notas e cartões de estudo',
        'Eduka-Norra iha tab **Notes** ba nota lalais no ba estuda.', 'O Eduka-Norra tem o separador **Notes** para notas rápidas e para estudar.', [
            ('Liga Eduka-Norra dala ida: Eduka-Settings → **Eduka-Norra**, ka butaun Eduka-Norra iha Sentru Asaun.',
             'Ligue o Eduka-Norra uma vez: Eduka-Settings → **Eduka-Norra**, ou o botão do Eduka-Norra no Centro de ações.'),
            ('Loke Eduka-Norra ([[Super+Alt+N]]) → **Notes** → **New**.', 'Abra o Eduka-Norra ([[Super+Alt+N]]) → **Notes** → **New**.'),
            ('Hakerek. Liña ida ho forma "pergunta :: resposta" sai kartaun aprende (flashcard).',
             'Escreva. Uma linha com a forma "pergunta :: resposta" torna-se um cartão de estudo (flashcard).'),
            ('Klik **Study the cards** atu estuda: kartaun hatudu pergunta, depois resposta.',
             'Clique em **Study the cards** para estudar: o cartão mostra a pergunta e depois a resposta.'),
        ]) + tut('10. Hamate komputadór ho seguru', '10. Desligar o computador em segurança',
        'Rai servisu molok hamate.', 'Guarde o trabalho antes de desligar.', [
            ('Rai dokumentu sira no taka programa sira.', 'Guarde os documentos e feche os programas.'),
            ('Klik relójiu iha Eduka-Panel (ka [[Super+A]]) atu loke Sentru Asaun.',
             'Clique no relógio do Eduka-Panel (ou [[Super+A]]) para abrir o Centro de ações.'),
            ('Klik **Shut Down** iha okos. Ekran sai mosu ho butaun boot sira: klik **Shut Down** (ka hanehan [[Enter]]). '
             '[[Esc]] kansela.',
             'Clique em **Shut Down**, em baixo. Aparece o ecrã de saída com botões grandes: clique em **Shut Down** (ou prima '
             '[[Enter]]). [[Esc]] cancela.'),
            ('Bainhira ekran sai metan no lampu komputadór mate, Ita-Boot bele hasai kabu eletrisidade.',
             'Quando o ecrã ficar preto e a luz do computador se apagar, pode desligar o cabo de alimentação.'),
        ])}

TEACHERS = {'id': 'tutorials-admin', 'title': ('Tutoriál ba manorin no administradór',
                                               'Tutoriais para professores e administradores'), 'blocks': [
    ('p', 'Tutoriál sira ne\'e presiza liafuan-xave administradór. Konta ne\'ebé halo iha instalasaun mak administradór; '
          'konta estudante nian mak Standard.',
          'Estes tutoriais pedem a palavra-passe de um administrador. A conta criada na instalação é de administrador; as contas '
          'dos alunos são Standard.'),
] + tut('1. Halo konta ba klase ida', '1. Criar uma conta para uma turma',
        'Konta ida-idak iha nia pasta no nia konfigurasaun rasik.', 'Cada conta tem as suas pastas e as suas definições.', [
            ('Eduka-Settings → **Users & Login** → **Users** → **Add account…**.',
             'Eduka-Settings → **Users & Login** → **Users** → **Add account…**.'),
            ('Hakerek naran tomak (ezemplu Estudante 7A) no naran tama (estudante7a). Klik kuadru imajen atu hili retratu.',
             'Escreva o nome completo (por exemplo Estudante 7A) e o nome de entrada (estudante7a). Clique no quadro da imagem '
             'para escolher uma fotografia.'),
            ('Hili tipu konta: **Standard account** ba estudante; **Administrator** de\'it ba manorin ne\'ebé jere komputadór.',
             'Escolha o tipo de conta: **Standard account** para os alunos; **Administrator** só para o professor que gere o '
             'computador.'),
            ('Hakerek liafuan-xave dala rua. **Show this account on the login screen** hatudu konta iha ekran tama.',
             'Escreva a palavra-passe duas vezes. **Show this account on the login screen** mostra a conta no ecrã de entrada.'),
            ('Klik **Add account** no konfirma ho liafuan-xave administradór.',
             'Clique em **Add account** e confirme com a palavra-passe de administrador.'),
        ]) + tut('2. Instala programa eskola nian', '2. Instalar um programa da escola',
        'Merkadu buka iha Debian, Flathub no Snap Store.', 'O Merkadu procura no Debian, no Flathub e na Snap Store.', [
            ('Loke menu no klik butaun **Software** iha okos: Merkadu loke.',
             'Abra o menu e clique no botão **Software**, em baixo: abre-se o Merkadu.'),
            ('Hakerek naran programa iha **Search apps** (ezemplu GCompris) ka loke kategoria **Education**.',
             'Escreva o nome do programa em **Search apps** (por exemplo GCompris) ou abra a categoria **Education**.'),
            ('Klik programa. Bainhira programa iha fonte barak, **Choose where to get it** hatudu sira; hili Debian bainhira iha '
             '(nia atualiza hamutuk ho sistema).',
             'Clique no programa. Quando há várias origens, **Choose where to get it** mostra-as; escolha o Debian quando '
             'existir (é atualizado com o sistema).'),
            ('Klik **Install** no hakerek liafuan-xave administradór. Programa mosu iha menu, kategoria **Edukasaun**, tuir nia '
             'nivel.',
             'Clique em **Install** e escreva a palavra-passe de administrador. O programa aparece no menu, na categoria '
             '**Edukasaun**, pelo seu nível.'),
        ]) + tut('3. Atualiza sistema', '3. Atualizar o sistema',
        'Atualizasaun hadi\'a problema seguransa. Halo dala ida kada semana.', 'As atualizações corrigem problemas de segurança. Faça-o uma vez por semana.', [
            ('Menu → butaun **Software** → **Updates** (iha liman-karuk).', 'Menu → botão **Software** → **Updates** (à esquerda).'),
            ('Iha kartaun **System Updates**, klik **Update the System…**.',
             'No cartão **System Updates**, clique em **Update the System…**.'),
            ('Pájina **Review Changes** hatudu saida mak atualiza, instala ka hasai, no tamañu download. Klik **Apply Changes** '
             'no hakerek liafuan-xave administradór.',
             'A página **Review Changes** mostra o que é atualizado, instalado ou removido e o tamanho da transferência. Clique '
             'em **Apply Changes** e escreva a palavra-passe de administrador.'),
            ('Pájina **In Progress** hatudu progresu; pakote ida-idak sai **Updated**. Bainhira kernel atualiza, hahú fali '
             'komputadór.',
             'A página **In Progress** mostra o progresso; cada pacote passa a **Updated**. Quando o kernel for atualizado, '
             'reinicie o computador.'),
        ]) + tut('4. Hasai programa ida', '4. Remover um programa',
        'Programa ne\'ebé la uza okupa fatin iha disku.', 'Os programas que não são usados ocupam espaço no disco.', [
            ('Iha menu, klik liman-loos programa → **Uninstall…**.', 'No menu, clique com o botão direito no programa → **Uninstall…**.'),
            ('Eduka-Desktop hatudu uluk saida mak sei hasai. Klik **Uninstall** no hakerek liafuan-xave.',
             'O Eduka-Desktop mostra primeiro o que vai ser removido. Clique em **Uninstall** e escreva a palavra-passe.'),
            ('Arkivu no konfigurasaun utilizadór sira nian hela.', 'Os ficheiros e as definições dos utilizadores ficam.'),
        ]) + tut('5. Kontrolu Inan-Aman: limite tempu', '5. Controlo parental: limite de tempo',
        'Limite tempu uza komputadór ba labarik ka ba klase.', 'Limitar o tempo de uso do computador para crianças ou turmas.', [
            ('Eduka-Settings → **Parental Control** → marka **Use a time limit on this computer**.',
             'Eduka-Settings → **Parental Control** → marque **Use a time limit on this computer**.'),
            ('Hili rekomendasaun ida, ezemplu **Primary school (6–12 years)** ka **Computer lesson at school**, ka hatur rasik '
             'iha **Or set it yourself**.',
             'Escolha uma recomendação, por exemplo **Primary school (6–12 years)** ou **Computer lesson at school**, ou defina '
             'em **Or set it yourself**.'),
            ('Hili **Break reminder** (intervalu ba matan no isin) no hakerek mensajen ne\'ebé mosu bainhira tempu hotu. '
             '**Preview message** hatudu nia.',
             'Escolha o **Break reminder** (pausa para os olhos e o corpo) e escreva a mensagem que aparece quando o tempo acaba. '
             '**Preview message** mostra-a.'),
            ('Klik **Save Parental Control** no hakerek liafuan-xave administradór.',
             'Clique em **Save Parental Control** e escreva a palavra-passe de administrador.'),
        ]) + tut('6. Muda ekran tama', '6. Mudar o ecrã de entrada',
        'Ekran tama bele hatudu naran eskola no kór eskola nian.', 'O ecrã de entrada pode mostrar o nome e as cores da escola.', [
            ('Eduka-Settings → **Users & Login** → **Login Screen**.', 'Eduka-Settings → **Users & Login** → **Login Screen**.'),
            ('Hili **Style**, **Accent color**, **Title** (ezemplu naran eskola), **Show the clock**, imajen fundu no logo. '
             'Previzaun muda kedas.',
             'Escolha **Style**, **Accent color**, **Title** (por exemplo o nome da escola), **Show the clock**, o fundo e o '
             'logótipo. A pré-visualização muda logo.'),
            ('Klik **Save Login Screen** no hakerek liafuan-xave administradór.',
             'Clique em **Save Login Screen** e escreva a palavra-passe de administrador.'),
        ]) + tut('7. Hili nivel klase ba programa ida', '7. Escolher o nível de ensino de um programa',
        'Eduka-Desktop fahe rasik programa aprendizajen, maibé manorin bele muda.', 'O Eduka-Desktop arruma sozinho os programas de aprendizagem, mas o professor pode mudar.', [
            ('Menu → kategoria **Edukasaun**.', 'Menu → categoria **Edukasaun**.'),
            ('Klik liman-loos programa → **Class level** → marka nivel sira.',
             'Clique com o botão direito no programa → **Class level** → marque os níveis.'),
            ('**Automatic** fó fali hili ba Eduka-Desktop.', '**Automatic** devolve a escolha ao Eduka-Desktop.'),
        ]) + tut('8. Halo komputadór tuan lais liu', '8. Tornar mais rápido um computador antigo',
        'Iha komputadór ho memória 2 GB.', 'Em computadores com 2 GB de memória.', [
            ('Eduka-Settings → **Appearance** → **Theme** → **Eduka-Low-Theme**.',
             'Eduka-Settings → **Appearance** → **Theme** → **Eduka-Low-Theme**.'),
            ('Eduka-Settings → **Performance & Maintenance** → **Performance**: hili **Light**, no liga zram no earlyoom.',
             'Eduka-Settings → **Performance & Maintenance** → **Performance**: escolha **Light** e ligue o zram e o earlyoom.'),
            ('Hasai programa ne\'ebé la uza (tutoriál 4).', 'Remova os programas que não usa (tutorial 4).'),
        ]) + tut('9. Fila desktop ba konfigurasaun padraun', '9. Repor as definições predefinidas',
        'Bainhira menu ka panel la hatudu loos.', 'Quando o menu ou o painel não aparecem bem.', [
            ('Eduka-Settings → **Performance & Maintenance** → **Maintenance**.',
             'Eduka-Settings → **Performance & Maintenance** → **Maintenance**.'),
            ('Klik **Reset Eduka-Desktop to the defaults…** no konfirma. Tema, transparénsia, tamañu, layout no butaun menu fila '
             'ba padraun; favoritu, programa fiksa no ekran tama hela.',
             'Clique em **Reset Eduka-Desktop to the defaults…** e confirme. O tema, a transparência, o tamanho, a disposição e '
             'o botão do menu voltam ao padrão; os favoritos, os programas fixados e o ecrã de entrada ficam.'),
        ]) + tut('10. Fahe Wi-Fi eskola ho kódigu QR', '10. Partilhar o Wi-Fi da escola com um código QR',
        'Telemóvel bele tama ba Wi-Fi la ho hakerek liafuan-xave.', 'Um telemóvel pode entrar no Wi-Fi sem escrever a palavra-passe.', [
            ('Eduka-Settings → **Network & Bluetooth** → **Connection**.', 'Eduka-Settings → **Network & Bluetooth** → **Connection**.'),
            ('Klik **Show the code of this Wi-Fi**.', 'Clique em **Show the code of this Wi-Fi**.'),
            ('Telemóvel loke kámara no aponta ba kódigu QR; nia liga ba Wi-Fi.',
             'O telemóvel abre a câmara e aponta para o código QR; liga-se ao Wi-Fi.'),
        ], [('img', 'wifi-qr', 'Kódigu QR Wi-Fi eskola nian ba telemóvel.', 'O código QR do Wi-Fi da escola para o telemóvel.',
             'half')])}
