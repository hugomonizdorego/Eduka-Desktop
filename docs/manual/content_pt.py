# Guia do utilizador do Edukasaun Desktop Suite: português (PT).
# A mesma estrutura de content_en.py; os nomes da interface seguem a tradução
# portuguesa do Eduka-Desktop (as imagens mostram a interface em inglês).
HTML_LANG = 'pt'
FILE_SUFFIX = 'Portugues'
TITLE = 'Edukasaun Desktop Suite — Guia do Utilizador'
SUBTITLE = 'Versão {version} · Eduka-Desktop, Eduka-Panel, Eduka-Quick, Eduka-Norra e Eduka-Settings'
COVER_META = ('O ambiente de trabalho do **Edukasaun OS**, feito para as escolas, sobre a sessão LXQt do Debian. '
              'Imagens: interface em inglês, tema Eduka-Pastel, ecrã de 1366 × 768. Versão {version}, dezembro de 2026.')
FOOTER = 'Edukasaun Desktop Suite — Guia do Utilizador (Português)'
TOC_INTRO = ('Todas as partes do ambiente de trabalho: o menu iniciar, o painel, o Centro de ações, as definições, o Merkadu, '
             'o Photo, a Gallery, o Xanara, o Taca e as novidades das versões 1.1.30, 1.2.1, 1.2.2, 1.2.3, 1.2.7, 1.2.8, 1.2.10 '
             'e 1.2.20. As imagens mostram a interface em inglês; entre parênteses aparece o nome em inglês.')
LABELS = {'contents': 'Índice', 'tip': 'Dica', 'note': 'Nota', 'warn': 'Importante'}

SECTIONS = [
('intro', 'Bem-vindo ao Edukasaun Desktop', [
    ('p', 'O **Edukasaun Desktop Suite** é o ambiente de trabalho do Edukasaun OS. Foi pensado para as escolas: alunos, '
          'professores e secretarias têm um ambiente claro e simpático, que funciona tanto em portáteis novos como em computadores '
          'antigos. Funciona na sessão **LXQt** do Debian, por isso é leve e rápido; o LXQt fornece a sessão, o gestor de ficheiros '
          '(PCManFM-Qt), o terminal e muitas ferramentas, e o Eduka acrescenta o seu próprio menu iniciar, painel e definições.'),
    ('h3', 'As partes do conjunto'),
    ('table', ['Parte', 'O que faz'], [
        ['**Eduka-Desktop**', 'O menu iniciar: todos os programas por categorias, uma caixa de pesquisa, favoritos e informação do sistema.'],
        ['**Eduka-Panel**', 'A barra em baixo: botão MENU, barra de tarefas, áreas de trabalho, ícones de estado, notificações e relógio.'],
        ['**Centro de ações**', 'Abre a partir do relógio: calendário e agenda, interruptores rápidos, volume, brilho e botões da sessão.'],
        ['**Eduka-Quick**', 'Um lançador rápido redondo e transparente para os programas mais usados ([[Super+Q]]).'],
        ['**Eduka-Norra**', 'Uma pequena pílula no topo do ecrã com a hora, a música, notificações a cores, o Wi-Fi e mais '
                            'de 30 separadores ([[Super+Alt+N]]); chamava-se Eduka-Notch antes da versão 1.2.7.'],
        ['**Eduka-Settings**', 'O único lugar para todas as definições: aspeto, painel, janelas, rede, Bluetooth, energia, impressoras, ecrã, som, teclado, rato, utilizadores e mais.'],
        ['**Merkadu**', 'O centro de software: procura, instala, atualiza e remove programas (desde a versão 1.2.20, com o '
                        'Photo, a Gallery, o Xanara e o Taca).'],
    ]),
    ('img', 'desktop', 'O ambiente de trabalho depois de entrar: ícones à esquerda, o Eduka-Panel em baixo.'),
    ('h3', 'Novidades da versão 1.2.20'),
    ('ul', [
        '**Merkadu, o centro de software**: programas do Debian, do Flathub e da Snap Store numa só janela, para procurar, '
        'instalar, atualizar e remover; o novo botão **Software** do Eduka-Desktop abre-o.',
        '**Photo, Gallery, Xanara e Taca**: um visualizador e editor de imagens, uma biblioteca de fotografias, um visualizador '
        'e editor de PDF e um gestor de ficheiros comprimidos. Desde a primeira entrada abrem as imagens, os documentos PDF e os '
        'ficheiros comprimidos (ZIP, 7z, tar …).',
        'Estes cinco programas vêm do **SDE**, o Selviana Desktop Environment. Só funcionavam no Debian testing; agora são '
        'feitos para o **Debian 13 (stable)**, a base do Edukasaun OS.',
        '**O Merkadu também atualiza o sistema**: **Update the System…** mostra todas as atualizações do Debian e o que mudam '
        'antes de serem instaladas.',
        '**Ficheiros comprimidos (Archives)** é uma nova linha de Eduka-Settings → Programas predefinidos.',
        '**Mais fontes para os avisos e a meteorologia**: os sismos também do **EMSC**, o Centro Sismológico Euro-Mediterrânico '
        '(um sismo comunicado por várias fontes aparece uma só vez), e a meteorologia do **MET Norway** quando o Open-Meteo '
        'não responde.',
        '**Uma instalação limpa no Debian 13** já não traz o ambiente KDE Plasma com o ecrã de entrada, e o **VLC** reproduz '
        'vídeos desde o início.',
        '**A barra de tarefas dá o nome certo a todas as janelas**: uma mensagem da sessão LXQt aparecia com o nome de outro '
        'programa.',
    ]),
    ('h3', 'Novidades da versão 1.2.10'),
    ('ul', [
        '**Oito favoritos** (antes cinco) no Eduka-Desktop, no Eduka-Quick e no painel geral do Eduka-Norra; um nome longo '
        'termina com "…".',
        '**Eduka-Norra**: o painel geral mostra exatamente os favoritos do Eduka-Desktop, o separador **Aplicações** (Apps) só '
        'os programas que escolhe para o Eduka-Norra. A **hora de outros lugares** está no painel geral: primeiro Díli, **+** '
        'acrescenta um lugar e **−** retira um.',
        '**Já não há o separador Definições** (Settings) no Eduka-Norra (a roda dentada abre o Eduka-Settings; o **Controlo** '
        'fica), e a **Meteorologia** está de novo ligada desde o início.',
        '**Notícias de educação** uma vez por dia: um inventor, uma descoberta, o clima, o espaço, a saúde ou um dia do mundo, '
        'em inglês, português, indonésio e tétum, sem internet (podem desligar-se).',
        '**Avisos perto e longe**: os sismos pequenos e os avisos de tsunami contam perto deste computador; os grandes sismos '
        'e desastres do mundo inteiro chegam como notícias a azul.',
        '**As letras continuam a tempo**, também com leitores que respondem tarde.',
        '**A escala do ecrã chega a todos os programas** (também ao Firefox, ao Chromium e aos programas GTK), e os **botões '
        'das janelas** (minimizar, maximizar, fechar) são nítidos e crescem com a escala.',
        '**Código QR do Wi-Fi**: a câmara abre numa pequena janela no canto, e fechá-la nunca fecha o Eduka-Panel.',
        '**As categorias sem programas ficam escondidas** até ser instalado um programa delas, de qualquer forma.',
    ]),
    ('h3', 'Novidades da versão 1.2.8'),
    ('ul', [
        '**As notificações num só lugar**: no Eduka-Panel enquanto o Eduka-Norra está desligado, no Eduka-Norra enquanto está '
        'ligado (o sino sai do painel e o separador Notificações mostra um número vermelho). Os avisos de atualização também '
        'chegam como notificações.',
        '**Wi-Fi com a câmara no Eduka-Panel**: escolha **Ler antes o código QR**, mostre o código QR do Wi-Fi e o computador '
        'liga-se.',
        '**Os cliques no Eduka-Norra voltam a funcionar**: as pastas, os ficheiros, as ligações e os programas abrem.',
        '**Tradução por um tradutor**: Google Translate, Microsoft Bing Translator, DeepL ou o LibreTranslate da escola.',
        '**Escolha a sua IA**: Claude, ChatGPT, Gemini, Microsoft Copilot, DeepSeek, Grok, um servidor da escola ou o Ollama; '
        'sem chave abre-se no navegador a página de conversa dessa IA.',
        '**Só os separadores importantes no início** do Eduka-Norra; a bateria só aparece no Eduka-Panel.',
        '**O calendário do Centro de ações** marca os feriados a vermelho e os dias comemorativos, como o Eduka-Norra.',
        '**O relógio do painel mostra os segundos.**',
        '**O ecrã de entrada já não tem menu de idiomas**: escolha o seu idioma em Eduka-Settings → Idioma e arranque.',
    ]),
    ('h3', 'Novidades da versão 1.2.7'),
    ('ul', [
        '**O Eduka-Notch passa a chamar-se Eduka-Norra**: a mesma pílula no topo do ecrã, com um nome novo; as definições e as '
        'notas mantêm-se.',
        '**Separadores numa nova ordem**: Painel geral, Calendário, Aplicações, Pastas, Notas, Wi-Fi e Bluetooth, Música e '
        'letras … Controlo e Definições. Os importantes estão ligados; os outros podem ser ligados.',
        '**Aplicações e Pastas**: os seus programas (também com "Adicionar a aplicação ao Eduka-Norra" no Eduka-Desktop e no '
        'gestor de ficheiros) e as suas pastas, a um clique.',
        '**Fé**: treze religiões e crenças à escolha (nenhuma no início), cada uma com o seu calendário, as horas de oração, '
        'um versículo do dia, orações e lembretes.',
        '**Notificações na cor do seu programa** (WhatsApp, Gmail, Telegram …) com os seus botões, nunca duas vezes.',
        '**A ligação neste momento** (sinal, velocidade, ligado ou limitado) e **Wi-Fi com um código QR**: leia-o ou mostre-o '
        'a um telemóvel.',
        '**Letras do NetEase Cloud Music** também; as canções com títulos em escritas asiáticas são encontradas.',
        '**Todos os idiomas instalados** no Eduka-Settings, usados logo.',
    ]),
    ('h3', 'Novidades da versão 1.2.3'),
    ('ul', [
        '**Um ambiente de trabalho inteiro depois de cada entrada**: uma escala de ecrã abaixo de 100 % volta a 100 %. Ela cortava '
        'o menu iniciar, o painel e o Centro de ações, também depois de sair e escolher um idioma. Para letras mais pequenas use '
        'Eduka-Settings → Tipos de letra (Fonts).',
        '**As suas pastas**: Documentos (Documents), Transferências (Downloads), Música (Music), Imagens (Pictures), Vídeos '
        '(Videos), Modelos (Templates) e Público (Public) estão na sua pasta pessoal, e o gestor de ficheiros mostra-as no painel '
        'lateral.',
        '**O calendário do Eduka-Notch já não fica preto**: hoje tem uma marca redonda, os feriados são vermelhos e os dias com '
        'eventos têm um ponto.',
        '**Meteorologia e avisos em movimento no Eduka-Notch**, como no Centro de ações; os separadores aparecem suavemente.',
        '**A música passa dentro do Eduka-Notch**: a música, ou a linha da sua letra, passa dentro do notch fechado, e sem nada '
        'a tocar passam lá as novidades do dia.',
        '**Som mais alto**: até 150 % (200 % se escolhido) em todo o lado onde se ajusta o volume, e cada programa que toca som '
        'tem o seu próprio volume.',
        '**Letras a tempo**: cada linha da letra chega quando é cantada, também depois de uma pausa, e são encontradas mais músicas.',
        '**Ícones do painel legíveis** com qualquer tema de ícones, e o logótipo do Edukasaun OS no fastfetch e no neofetch.',
        '**Bandeira e endereço de internet** no Eduka-Notch: no painel geral, na página Wi-Fi e Bluetooth e no seu menu.',
    ]),
    ('h3', 'Novidades da versão 1.2.2'),
    ('ul', [
        '**O Eduka-Panel pode ocultar-se**: **Mostrar sempre** (Always show), **Ocultar sempre** (Always hide) ou **Ocultar de '
        'forma inteligente** (Smart hide), em Eduka-Settings → Eduka-Panel → Modo de apresentação. Oculto, os programas usam o '
        'ecrã inteiro; pouse o ponteiro na margem do ecrã e o painel volta.',
        '**O brilho funciona no LXQt**: os controlos deslizantes e as teclas de brilho de um portátil mudam o ecrã logo e '
        'mostram o valor.',
        '**Escala do ecrã de imediato**: um novo tamanho é usado sem terminar a sessão.',
        '**Mais fluido**: o painel responde logo a um clique e o Eduka-Desktop abre depressa, também na primeira vez.',
        '**Este computador** na primeira página do Eduka-Settings: modelo, processador, memória, armazenamento, gráficos, ecrã e '
        'bateria, com **Copiar detalhes**.',
        '**Eduka-Notch**: segue o tema sem caixas escuras, pode ser transparente, fica atrás dos programas e vem para a frente na '
        'margem superior, mostra a **bandeira** do país, **cumprimenta** de manhã, ao meio-dia, à tarde e à noite, e marca os '
        '**feriados nacionais** no seu calendário.',
        '**Música**: pode escolher qualquer leitor de música no Eduka-Notch, e **a letra acompanha a música**.',
        '**Avisos** de sismos, tsunamis, tempestades e mau tempo perto do computador: no Eduka-Notch, ou no relógio do Centro de '
        'ações com uma notificação que permanece.',
    ]),
    ('h3', 'Novidades da versão 1.2.1'),
    ('ul', [
        '**O Wi-Fi e o som funcionam logo**: os controladores e o firmware das placas de Wi-Fi, som, Bluetooth e gráficas, o '
        'PipeWire e o NetworkManager vêm com o Edukasaun Desktop Suite.',
        '**Som**: o volume também funciona só com o PipeWire; quando não há som, a janela do som diz porquê e '
        '**Verificar o meu som** encontra a causa.',
        '**Wi-Fi**: uma palavra-passe errada ou alterada pode ser escrita de novo logo; quando não aparece nenhuma rede, é '
        'mostrada a causa com um botão que ajuda.',
        '**Janelas mais finas** no Eduka-Panel, com **−** e **+** ao lado do volume e do brilho.',
        '**Escala do ecrã**: também 85 % e 95 %, e qualquer tamanho de 75 a 200 % com **Tamanho à escolha**.',
        '**Duas áreas de trabalho** para começar; clique nos números com o botão direito para adicionar mais.',
        '**O Eduka-Notch começa desligado**: ligue-o quando for preciso com o **interruptor Ligado/Desligado** no topo de cada '
        'separador de Eduka-Settings → Eduka-Notch, ou com o seu botão no Centro de ações.',
        'O **Eduka-Quick** funciona desde a primeira entrada e no sistema live: prima [[Super+Q]].',
        'O ambiente de trabalho mostra a **Pasta pessoal, o Lixo e o Computador**; a Rede já não aparece, e o Computador e o '
        'Lixo abrem sem o erro "Operation not supported".',
        'As ferramentas do LXQt e os programas de um computador escolar (Firefox ESR, Thunderbird, LibreOffice, GIMP, '
        'Transmission, Audacious, GParted) vêm com ele, e cada um pode ser desinstalado.',
    ]),
    ('h3', 'Novidades da versão 1.1.30'),
    ('ul', [
        '**Diretamente para o ambiente de trabalho**: o Openbox, o gestor de janelas do Edukasaun Desktop Suite, vem com ele, tal como '
        'o gestor de ficheiros do LXQt e o ecrã de entrada SDDM com o tema Edukasaun. Depois do ecrã de entrada e no sistema live o '
        'ambiente de trabalho começa logo; o LXQt já não pergunta "Welcome to LXQt – Please select your default Window Manager".',
    ]),
    ('h3', 'Novidades da versão 1.1.29'),
    ('ul', [
        '**Eduka-Notch**: uma pequena pílula no topo do ecrã com 25 módulos: música e letras, calendário, tarefas, notas, temporizadores, saúde, conversa com IA e tradução, ficheiros do telemóvel e mais.',
        'À volta do Eduka-Notch: o **Buddy**, as **zonas de encaixe** para janelas, um teleponto e um seletor de cor.',
        '**Projetores, televisores e segundos monitores**: quando se liga um cabo, escolha Só este ecrã, Duplicar, Estender ou Só o segundo ecrã.',
        'Os fundos, as imagens do ecrã de entrada, os logótipos do menu iniciar e as imagens das contas ficam em **/usr/share/EdukasaunOS**.',
        'Cada programa de aprendizagem tem um só nível de ensino na categoria **Edukasaun**.',
        'Funciona com fluidez com 2 GB de memória; transparência e efeitos a partir de 4 GB.',
    ]),
    ('note', 'As imagens deste guia mostram a interface em inglês. O Eduka-Desktop também está traduzido em português, tétum e '
             'indonésio (Eduka-Settings → Idioma e hora).'),
]),
('login', 'Entrar e sair', [
    ('p', 'No ecrã de entrada escolha a sua conta (ou escreva o nome), escreva a palavra-passe e prima [[Enter]]. Os computadores com '
          'leitor de impressões digitais também aceitam um dedo, se isso foi ligado em Eduka-Settings → Utilizadores e entrada → Impressão digital.'),
    ('p', 'O ecrã de entrada só oferece a sessão **Eduka-Desktop**; ela inicia o LXQt com o Eduka-Panel e o Eduka-Desktop. A primeira '
          'entrada de uma conta nova configura o fundo, o tema, o teclado e a escala de ecrã recomendada.'),
    ('img', 'login-screen', 'O ecrã de entrada: entrar, o relógio, a sua imagem com a data, a sessão e os botões de energia; à '
                            'direita a disposição do teclado e a acessibilidade.'),
    ('p', 'O ecrã de entrada fala o idioma do computador. O seu próprio idioma escolhe-se em Eduka-Settings → **Idioma e '
          'arranque** e é usado a partir da próxima entrada (o Eduka-Desktop, o Eduka-Panel e o Eduka-Norra mudam logo).'),
    ('h3', 'As suas pastas'),
    ('p', 'Em cada entrada a sua pasta pessoal recebe as pastas **Desktop**, **Documents**, **Downloads**, **Music**, '
          '**Pictures**, **Videos**, **Templates** e **Public** quando falta alguma (os nomes são em inglês em todas as línguas). '
          'O gestor de ficheiros mostra Documents, Downloads, Music, Pictures e Videos em **Bookmarks** no painel lateral, e os '
          'programas guardam nelas (um navegador em Downloads, um programa de câmara em Pictures). Uma pasta que mudou para '
          'outro lugar fica onde a pôs.'),
    ('img', 'file-manager-folders', 'A pasta pessoal com as suas pastas; os marcadores no painel lateral do gestor de ficheiros.'),
    ('h3', 'O ecrã de saída'),
    ('p', 'Prima [[Ctrl+Alt+Delete]], ou use os botões em baixo no Centro de ações, para abrir o ecrã de saída. Um clique executa logo a '
          'ação: **Bloquear** (os programas ficam abertos e a sua palavra-passe desbloqueia o ecrã), **Terminar sessão**, **Suspender**, '
          '**Hibernar** (quando o computador o permite), **Reiniciar** ou **Desligar**. [[Esc]] fecha o ecrã sem fazer nada.'),
    ('img', 'leave', 'O ecrã de saída com o ambiente de trabalho desfocado por trás.'),
    ('tip', 'Guarde o seu trabalho antes de terminar a sessão, reiniciar ou desligar. [[Super+L]] bloqueia o ecrã rapidamente quando sai do computador.'),
]),
('menu', 'Eduka-Desktop: o menu iniciar', [
    ('p', 'Clique em **MENU**, à esquerda no painel, ou prima a tecla [[Super]] (a tecla com o logótipo do Windows), para abrir o '
          'Eduka-Desktop. Clique outra vez em MENU, prima outra vez [[Super]] ou prima [[Esc]] para o fechar. O menu também abre com um '
          'só clique quando o Centro de ações ou outra janela do painel está aberta.'),
    ('img', 'menu', 'O Eduka-Desktop com a categoria Tudo (All) na vista Grelha, oito favoritos à direita e o botão Software em '
                    'baixo.'),
    ('h3', 'Categorias'),
    ('p', 'A coluna da esquerda lista as categorias. **Edukasaun** reúne os programas para aprender, ciência e jogos; as outras seguem '
          'os grupos habituais: Acessórios, Gráficos, Internet, Escritório, Programação, Som e vídeo, Ferramentas do sistema, Acesso '
          'universal e Preferências. **Tudo** mostra todos os programas. Uma categoria sem nenhum programa (por exemplo '
          '**Edukasaun** ou Programação num computador novo) não é mostrada; aparece logo que um programa dela é instalado, '
          'também com o apt, um ficheiro .deb ou o Flatpak, e desaparece de novo com o seu último programa. Em **Edukasaun** '
          'os programas estão ordenados por nível de ensino (ver abaixo).'),
    ('h3', 'Pesquisa'),
    ('p', 'Com o menu aberto, comece simplesmente a escrever. A pesquisa procura em todos os programas, seja qual for a categoria '
          'escolhida, e entende nomes, descrições e palavras-chave. [[Enter]] inicia o primeiro resultado. '
          'A pesquisa também mostra as **páginas do Eduka-Settings** correspondentes: escreva "sound", "mouse" ou '
          '"workspace" (ou as palavras na sua língua) e abra a definição diretamente.'),
    ('img', 'menu-search', 'Pesquisa de "sound": as páginas correspondentes do Eduka-Settings.'),
    ('h3', 'Níveis de ensino na categoria Edukasaun'),
    ('p', 'Os programas de aprendizagem de **Edukasaun** estão ordenados pelos níveis do sistema educativo de Timor-Leste (Lei de '
          'Bases da Educação, Lei n.º 14/2008). Cada nível tem o seu título com o número de programas; um programa que serve para '
          'vários níveis aparece em cada um deles.'),
    ('table', ['Nível', 'Anos'], [
        ['Pré-escolar', 'Educação pré-escolar, dos 3 aos 5 anos de idade'],
        ['1.º ciclo', 'Ensino básico, 1.º ao 4.º ano'],
        ['2.º ciclo', 'Ensino básico, 5.º e 6.º ano'],
        ['3.º ciclo', 'Ensino básico, 7.º ao 9.º ano'],
        ['Secundário', 'Ensino secundário, 10.º ao 12.º ano'],
        ['Ensino superior', 'Ensino superior e professores'],
        ['Todas as idades', 'Dicionários, quebra-cabeças e programas para todos'],
    ]),
    ('img', 'menu-levels', 'A categoria Edukasaun com os níveis de ensino.'),
    ('p', 'Os botões por cima dos programas (**Todos os níveis**, **Pré-escolar**, **1.º ciclo** …) mostram só um nível. Os '
          'programas instalados mais tarde são ordenados sozinhos a partir da sua descrição. Para mudar o nível de um programa, '
          'clique nele com o botão direito → **Nível de ensino** e marque os níveis; **Automático** devolve a escolha ao '
          'Eduka-Desktop.'),
    ('img', 'menu-class-level', 'Botão direito → Nível de ensino (Class level).'),
    ('h3', 'Grelha, Lista e favoritos'),
    ('ul', [
        '**Grelha** mostra mosaicos grandes; **Lista** mostra os nomes com uma descrição curta (boa para leitores de ecrã e ecrãs pequenos).',
        'A coluna **Favoritos**, à direita, guarda até oito programas que usa mais. Clique com o botão direito num programa → '
        '**Adicionar aos favoritos**. Um nome longo termina com "…"; pouse o ponteiro sobre ele para ler o nome inteiro.',
        '**Informação do sistema** mostra a versão do Edukasaun OS e do ambiente de trabalho.',
        'Os botões em baixo abrem o Gestor de ficheiros, o Terminal (os programas escolhidos em Eduka-Settings → Programas '
        'predefinidos), o **Software** (o Merkadu, para instalar programas; o botão aparece enquanto o Merkadu estiver '
        'instalado), o Eduka-Settings e o Sobre.',
        'Em ecrãs pequenos (menos de 900 píxeis de largura) o menu usa um formato mais estreito e mostra os favoritos como uma categoria.',
    ]),
    ('h3', 'O menu do botão direito de um programa'),
    ('ul', [
        '**Abrir** inicia o programa; **Executar com a placa gráfica dedicada** aparece em portáteis com duas placas gráficas.',
        '**Adicionar aos favoritos**, **Adicionar ao ambiente de trabalho** (um ícone no ambiente de trabalho) e **Fixar na barra de tarefas** (um botão no painel).',
        '**Adicionar ao Eduka-Quick** coloca o programa no lançador rápido redondo.',
        '**Abrir a pasta** mostra onde está o ficheiro do programa.',
        '**Nível de ensino** (programas da categoria Edukasaun) escolhe os níveis de ensino do programa.',
        '**Desinstalar…** remove o programa do computador (ver abaixo).',
    ]),
    ('h3', 'Desinstalar um programa'),
    ('p', 'Clique num programa com o botão direito → **Desinstalar…**. O Eduka-Desktop verifica primeiro o que seria removido e '
          'mostra-o; **Desinstalar** pede a palavra-passe de um administrador e remove o programa. Os seus ficheiros e definições '
          'ficam. Os programas Flatpak e Snap são removidos da mesma forma; um atalho criado por si só sai do menu.'),
    ('img', 'uninstall', 'Desinstalar: primeiro mostra o que vai ser removido.', 'half'),
    ('note', 'As partes do sistema não podem ser removidas aqui: a sessão, o gestor de janelas, o ecrã de entrada, o som, a rede, '
             'os controladores, o núcleo e o próprio Edukasaun Desktop Suite. Remover um programa como o editor de texto ou um '
             'leitor multimédia nunca retira o LXQt, por isso pode usar outro programa (Eduka-Settings → Programas predefinidos).'),
]),
('software', 'Merkadu: instalar e remover programas', [
    ('p', 'O **Merkadu** é o centro de software do Edukasaun OS. Procura, instala, atualiza e remove programas. Abra-o com o '
          'botão **Software** em baixo no Eduka-Desktop, na categoria Ferramentas do sistema, ou no Eduka-Settings: escreva '
          '"install" em **Procurar uma definição**. Para ver não é preciso palavra-passe; instalar, atualizar e remover pedem '
          'a palavra-passe de um administrador.'),
    ('table', ['Fonte', 'O que oferece'], [
        ['**Debian**', 'Os programas e pacotes do Debian 13. São verificados pelo Debian e atualizados com o sistema.'],
        ['**Flathub** (Flatpak)', 'Programas que o Debian não tem e versões mais recentes. Cada um funciona numa sandbox '
                                  '(isolado). O Flathub fica configurado quando o Merkadu é instalado.'],
        ['**Snap Store**', 'Snaps, depois de **Enable Snap Support** na página **Sources** (desligado no início).'],
    ]),
    ('img', 'merkadu', 'Merkadu: a página inicial (Home) com os destaques e as categorias à esquerda.'),
    ('h3', 'Encontrar um programa'),
    ('ul', [
        '**Home** mostra destaques, programas novos e atualizados, programas populares e as categorias.',
        'As **categorias** à esquerda (Accessories, Education, Games, Office, Science & Engineering …) mostram os programas de '
        'um assunto.',
        '**Search apps** no topo (ou [[Ctrl+F]]) procura em todas as fontes ao mesmo tempo. Pequenas etiquetas mostram de onde '
        'vem um programa: **Debian**, **Flatpak** ou **Snap**.',
    ]),
    ('h3', 'Instalar um programa'),
    ('p', 'Clique num programa para abrir a sua página: o que faz, imagens, versão, tamanho e licença. Quando várias fontes o '
          'têm, **Choose where to get it** mostra-as, por exemplo o **Debian package** (pacote do Debian) e a **Flatpak app**. '
          'Escolha uma e prima **Install**. O Merkadu pede a palavra-passe de um administrador e mostra o progresso; **Pause** '
          'e **Cancel** interrompem-no. O novo programa aparece logo no Eduka-Desktop, na sua categoria.'),
    ('img', 'merkadu-app', 'A página de um programa: o pacote do Debian ou a aplicação Flatpak.'),
    ('tip', 'Numa escola, o **pacote do Debian** é normalmente a melhor escolha: a transferência é menor e é atualizado com o '
            'sistema. Escolha a aplicação Flatpak quando o Debian não tem o programa ou quando é precisa uma versão mais recente.'),
    ('h3', 'Atualizações'),
    ('p', '**Updates** mostra as atualizações dos programas do Flathub e da Snap Store, com **Update All**. Por baixo, **System '
          'Updates** conta as atualizações do Debian: **Update the System…** marca-as todas e mostra a revisão: o que é '
          'atualizado, instalado ou removido, o tamanho da transferência e o espaço em disco. **Apply Changes** instala-as. As '
          'atualizações do sistema corrigem muitas vezes problemas de segurança; instale-as com regularidade.'),
    ('img', 'merkadu-updates', 'Updates: as atualizações do sistema com Update the System….'),
    ('h3', 'Programas instalados e como os remover'),
    ('ul', [
        '**Installed** mostra os programas instalados por categoria e por fonte.',
        '**Remove** na página de um programa remove-o, depois de uma pergunta. Clicar com o botão direito num programa no '
        'Eduka-Desktop → **Desinstalar…** faz o mesmo a partir do menu iniciar.',
        '**History** mostra o que foi instalado, atualizado e removido, dia a dia.',
    ]),
    ('h3', 'Para professores e administradores'),
    ('ul', [
        '**All Software** mostra todos os pacotes do Debian, também bibliotecas, tipos de letra e controladores, como o '
        'Synaptic: marque pacotes para instalar, atualizar ou remover e depois **Review and Apply…**.',
        '**Sources** mostra o estado do Debian, do Flathub e do Snap: **Set Up Flathub** quando o Flathub falta, **Enable '
        'Snap Support** para os snaps.',
        '**Storage** mostra o espaço que os programas Flatpak e Snap ocupam; **Clean Up** liberta o que já não é preciso.',
    ]),
    ('note', 'O Merkadu nunca remove o que o computador precisa para arrancar (os pacotes essenciais e o kernel em uso), e '
             'remover um programa nunca remove os seus próprios ficheiros.'),
]),
('sde-apps', 'Photo, Gallery, Xanara e Taca', [
    ('p', 'Quatro programas do SDE, o Selviana Desktop Environment, vêm com o Edukasaun Desktop Suite. Desde a primeira entrada, '
          'um duplo clique numa imagem abre o **Photo**, num documento PDF o **Xanara** e num ficheiro comprimido (ZIP, 7z, '
          'tar …) o **Taca**. Eduka-Settings → Programas predefinidos permite escolher outros programas.'),
    ('img', 'sde-apps', 'Gallery, Photo, Xanara e Taca.'),
    ('table', ['Programa', 'O que faz', 'Categoria'], [
        ['**Photo**', 'Mostra uma imagem com os seus detalhes (tamanho, câmara, data) e as outras imagens da pasta por baixo. '
                      'Edita: luz e cores, filtros, recortar, desenhar, efeitos. Faz colagens de muitas fotografias.',
         'Gráficos'],
        ['**Gallery**', 'Mostra as fotografias da pasta Pictures por mês, com favoritos, álbuns, lugares e capturas de ecrã. '
                        'Importa de uma câmara ou de um telemóvel, encontra fotografias repetidas, imprime e mostra '
                        'apresentações.', 'Gráficos'],
        ['**Xanara**', 'Lê e edita documentos PDF: realçar e notas, editar texto e imagens, páginas, formulários, preencher e '
                       'assinar, proteger com palavra-passe, converter, comprimir e reconhecer o texto de uma digitalização.',
         'Escritório'],
        ['**Taca**', 'Abre, cria e extrai ficheiros comprimidos: **Add**, **Extract To**, **Test**, **Find**, **Wizard** e '
                     '**Repair** (guarda o que ainda se consegue ler de um ficheiro comprimido danificado).', 'Acessórios'],
    ]),
    ('tip', 'Os quatro programas seguem o tema do Eduka-Desktop: claro ou escuro e a cor de destaque (Eduka-Settings → '
            'Aparência); com o tema Eduka-Low deixam de lado as animações e os efeitos transparentes, como o Eduka-Desktop.'),
    ('note', 'Os programas do SDE estão por agora só em inglês; ainda não têm outras línguas.'),
]),
('panel', 'Eduka-Panel', [
    ('p', 'O Eduka-Panel é a barra em baixo no ecrã. Da esquerda para a direita mostra o botão MENU, os programas fixados, as janelas '
          'abertas (a barra de tarefas), as áreas de trabalho, os ícones de estado e o relógio.'),
    ('h3', 'Barra de tarefas'),
    ('p', 'Cada janela aberta tem um botão. Um clique mostra a janela, um segundo clique minimiza-a. Com várias áreas de trabalho, a barra '
          'de tarefas mostra as janelas da área atual. Clique com o botão direito no botão de uma janela para mais opções:'),
    ('ul', [
        '**Ativar**, **Minimizar**, **Maximizar** ou **Restaurar**, e **Fechar**.',
        '**Adicionar aos favoritos** e **Fixar na barra de tarefas** (o programa mantém o botão quando é fechado).',
        '**Forçar fecho**: fecha um programa de imediato, também quando já não responde (ver o capítulo "Programas que deixam de responder").',
    ]),
    ('img', 'task-menu', 'O menu do botão direito de uma janela na barra de tarefas.', 'half'),
    ('h3', 'Áreas de trabalho'),
    ('p', 'Os números **1 2** são as áreas de trabalho virtuais (duas para começar): ambientes separados para tarefas diferentes, por exemplo uma aula na '
          'área 1 e o navegador na área 2. Clique num número, deslize sobre os números ou prima [[Ctrl+Super+Left]] e '
          '[[Ctrl+Super+Right]]. O número de áreas de trabalho define-se em Eduka-Settings → Janelas e áreas de trabalho. Clique '
          'nos números com o botão direito para **adicionar**, **mudar o nome** ou **remover** uma área de trabalho.'),
    ('img', 'workspace-menu', 'Botão direito nas áreas de trabalho: adicionar, mudar o nome ou remover.', 'half'),
    ('h3', 'Ícones de estado'),
    ('table', ['Ícone', 'Clique', 'Botão direito ou mais'], [
        ['Unidades amovíveis', 'Lista as pens USB e cartões; ejete-os em segurança.', 'Abrir a unidade no gestor de ficheiros.'],
        ['Rede', 'Redes Wi-Fi e ligação por cabo; a palavra-passe ou o código QR de um Wi-Fi.', 'Eduka-Settings → Wi-Fi e rede.'],
        ['Bluetooth', 'Ligar ou desligar, emparelhar um dispositivo (só quando o computador tem Bluetooth).', 'Eduka-Settings → Bluetooth; Enviar ficheiros (com o Blueman).'],
        ['Som', 'Volume com − e + (a laranja acima de 100 %), dispositivo de saída, o volume de cada programa que toca som e o interruptor Som nítido; diz porquê quando não há som.', 'Deslize para mudar o volume.'],
        ['Bateria', 'Carga, tempo restante e modo de energia (portáteis).', 'Eduka-Settings → Energia e bateria.'],
        ['Notificações', 'As últimas mensagens; Não incomodar. Escondido enquanto o Eduka-Norra mostra as notificações.', 'Definições de notificações.'],
        ['Teclado (US, PT …)', 'Muda a disposição do teclado.', 'Definições do teclado.'],
        ['Relógio', 'A hora com os segundos; abre o Centro de ações.', 'Segundos ligados ou desligados, estilo e definições do relógio.'],
    ]),
    ('img', 'sound-popup', 'A janela do som: o volume (laranja acima de 100 %), saída, os programas que tocam som, Som nítido e definições de som.', 'half'),
    ('tip', 'Enquanto o ecrã é gravado aparece no painel um pequeno botão vermelho **REC**; clique nele para parar.'),
    ('h3', 'Wi-Fi com palavra-passe ou código QR'),
    ('p', 'Clique no ícone da rede e depois num Wi-Fi. Uma rede com palavra-passe mostra um campo: escreva-a e prima **Ligar**, '
          'ou clique em **Ler antes o código QR** (Scan its QR code instead). Abre-se uma pequena janela com a imagem da câmara '
          'no canto inferior direito, por cima das outras janelas; segure à frente dela o código QR do router, de um cartaz '
          'ou de um telemóvel que partilha o seu Wi-Fi, e o computador liga-se logo. O Eduka-Panel continua a funcionar quando '
          'a janela fecha. **Ler o código QR '
          'de um Wi-Fi…** no fim da lista faz o mesmo para qualquer rede. Quando o código é de outra rede que não a que clicou, '
          'o Eduka-Panel pergunta primeiro. (Enquanto o Eduka-Norra mostra o Wi-Fi e o Bluetooth, o ícone da rede está no '
          'Eduka-Norra.)'),
    ('img2', [('panel-wifi-qr', 'O Wi-Fi do Eduka-Panel: a palavra-passe ou o código QR com a câmara. O relógio mostra '
                                'os segundos.'),
              ('wifi-qr-camera', 'A pequena janela da câmara no canto: procura o código QR sozinha.')]),
    ('h3', 'Posição e aspeto do painel'),
    ('p', 'Clique com o botão direito numa parte vazia do painel para o mudar para outro lado do ecrã, para mudar as pontas (ovais, '
          'arredondadas ou quadradas) e para abrir as definições do painel. O Eduka-Panel mantém o seu lugar por cima das janelas '
          'maximizadas; só os programas em ecrã inteiro (vídeos, jogos, apresentações) o tapam.'),
    ('h3', 'Ocultar o painel'),
    ('p', 'Eduka-Settings → Eduka-Panel → **Modo de apresentação** (Display mode) tem três escolhas. **Mostrar sempre** mantém o '
          'painel no ecrã. **Ocultar sempre** dá o ecrã inteiro aos programas: pouse o ponteiro na margem do ecrã onde o painel '
          'fica e ele volta; desaparece de novo quando o ponteiro sai. **Ocultar de forma inteligente** mostra o painel enquanto '
          'nenhuma janela cobre o seu lugar e oculta-o quando uma janela o cobre.'),
    ('img', 'settings-panel-mode', 'Eduka-Settings → Eduka-Panel: Posição e Modo de apresentação.'),
]),
('action-center', 'O Centro de ações', [
    ('p', 'Clique no relógio do painel (ou prima [[Super+A]]) para abrir o Centro de ações. Clique outra vez no relógio, prima [[Esc]] '
          'ou clique fora para o fechar.'),
    ('img', 'action-center', 'O Centro de ações (Action Center).', 'half'),
    ('ul', [
        '**Cartão do relógio**: a hora, uma saudação e a data, com o tempo de hoje. Clique nele para o globo e os fusos horários; '
        'clique com o botão direito para o estilo do relógio (digital, analógico, com segundos …).',
        '**Sincronizar a hora** (em cima à esquerda): acerta o relógio e o fuso horário pela internet.',
        '**Mosaicos**: Rede, Bluetooth, Modo avião, Ecrã (modos do projetor), Não incomodar e Definições. Clique com o botão direito '
        'num mosaico para abrir as suas definições.',
        '**Música e vídeo**: enquanto um programa toca, aparecem em cima anterior, reproduzir/pausa e seguinte.',
        '**Calendário e agenda**: escolha um dia e prima **+ Agenda** para escrever uma nota ou um lembrete com hora. Os '
        'feriados nacionais estão a vermelho e os dias comemorativos marcados, como no Eduka-Norra; a agenda diz o feriado do '
        'dia e o próximo.',
        'Barras de **volume e brilho** com **−** e **+**; a seta ao lado do volume escolhe o dispositivo de saída.',
        '**Bloquear, Terminar sessão, Reiniciar, Desligar** em baixo.',
        '**Avisos**: um sismo, tsunami, ciclone, cheia, vulcão ou mau tempo perto do computador aparece no cartão do relógio com '
        'uma animação que pulsa, a sua fonte e a hora; clique nele para o marcar como lido. Com o Eduka-Norra desligado, uma '
        'notificação permanece até ser lida e o relógio do painel pisca.',
        'A pega em cima torna o Centro de ações maior ou menor; a seta em cima à direita liga o modo compacto.',
        'Tudo cabe sem barra de deslocamento; em ecrãs pequenos os cartões aproximam-se. As notificações e os avisos de '
        'atualização ficam atrás do sino do painel, ou no Eduka-Norra enquanto está ligado; o Centro de ações não mostra nenhum.',
    ]),
]),
('quick', 'Eduka-Quick', [
    ('p', 'Prima [[Super+Q]] para abrir o Eduka-Quick onde está o ponteiro do rato. Mostra num círculo os programas que usa mais. '
          'Aponte para uma fatia e clique, ou prima o número que ela mostra ([[1]] a [[9]]). Só um clique numa fatia (ou [[Enter]] '
          'ou um número) inicia um programa: [[Esc]], [[Super+Q]] outra vez ou um clique fora ou no centro fecham o Eduka-Quick sem '
          'iniciar nada.'),
    ('img', 'quick', 'O Eduka-Quick, o lançador rápido redondo.', 'half'),
    ('ul', [
        'A fatia **Edukasaun** reúne todos os programas de aprendizagem; com muitos programas mostra um grupo por nível de ensino.',
        'Mantenha o botão do rato premido no centro transparente e arraste para mover o Eduka-Quick; da próxima vez abre aí.',
        'Clique com o botão direito num programa no Eduka-Desktop → **Adicionar ao Eduka-Quick** para o acrescentar.',
        'Eduka-Settings → Eduka-Quick escolhe o número de fatias (4 a 12), o aspeto e os programas.',
    ]),
    ('img', 'quick-edukasaun', 'A fatia Edukasaun do Eduka-Quick: todos os programas de aprendizagem.', 'third'),
]),
('notch', 'Eduka-Norra', [
    ('p', 'O **Eduka-Norra** (Notch Overlay for Responsive Regions & Activities; chamava-se Eduka-Notch antes da versão 1.2.7) é '
          'a pequena pílula no meio da margem de cima do ecrã. Fechado, mostra a hora à esquerda e a data (ou o tempo) à '
          'direita, uma pequena onda enquanto a música toca, a canção (ou a linha da sua letra) a passar pelo meio e a contagem '
          'decrescente de um temporizador ativo. Sem nada a tocar, passam lá, uma a uma, as novidades do dia: um aviso, '
          'notificações novas, o próximo evento, tarefa e feriado, o tempo e uma saudação. As teclas de volume e de microfone '
          'aparecem nele por um momento.'),
    ('img', 'notch-closed', 'O Eduka-Norra fechado: a música a passar dentro da pílula (em cima) e, sem nada a tocar, o tempo '
                            'entre as novidades do dia (em baixo).'),
    ('p', 'O Eduka-Norra fica **atrás dos programas**: um programa que se abre, ou uma janela grande, tapa-o. Pouse o ponteiro na '
          'margem de cima, por cima dele, e ele vem para a frente; uma notificação também o traz para a frente por um momento. '
          'Eduka-Settings → Eduka-Norra → **Programas** (Programs) mantém-no sempre à frente. Segue o tema do Eduka-Desktop e pode '
          'ser **transparente** (Look → See-through).'),
    ('img', 'settings-notch-look', 'Eduka-Settings → Eduka-Norra → Aspeto: Transparência, animações, a bandeira e o endereço de internet.'),
    ('p', 'Pouse o ponteiro na pílula, clique nela ou prima [[Super+Alt+N]] para o abrir. Os separadores em cima são os módulos; um '
          'clique num separador mostra-o e, quando há mais separadores do que espaço, as setas nas duas pontas deslocam a fila. O '
          'alfinete mantém-no aberto, a roda dentada abre as definições, [[Esc]] ou um clique noutro sítio fecha-o. Um duplo '
          'clique direito recolhe-o numa pega fina; um clique trá-lo de volta. Afasta-se enquanto um vídeo ou uma apresentação '
          'ocupa o ecrã.'),
    ('img', 'notch-open', 'O Eduka-Norra aberto com o painel geral: a meteorologia em movimento atrás do relógio (um dia de '
                          'sol em Díli), o próximo feriado, a hora de outros lugares com + e −, a bandeira, interruptores '
                          'rápidos e os oito favoritos do Eduka-Desktop.'),
    ('p', 'Atrás do relógio do **painel geral** (Dashboard) a meteorologia de hoje move-se como no Centro de ações: um sol com '
          'raios que giram, a lua e as estrelas à noite, nuvens, chuva, neve, nevoeiro ou relâmpagos. Em baixo no relógio estão '
          'a temperatura e, à esquerda, a **bandeira** do país (Eduka-Settings → Eduka-Norra → Aspeto → **O endereço de '
          'internet ao lado da bandeira** acrescenta o endereço de internet da ligação). Por baixo da data está a **hora de '
          'outros lugares**: primeiro Díli; **+** acrescenta um lugar de uma lista (escreva parte do nome; a lista mostra a '
          'hora e a diferença para aqui), **−** retira um (escolha qual), três no máximo. Ocupam duas linhas; com três lugares, '
          'a última linha mostra os outros dois à vez. Os **Favoritos** são os favoritos do Eduka-Desktop, até oito, dois por '
          'linha: **+** acrescenta um e um clique direito retira-o, também no Eduka-Desktop.'),
    ('h3', 'Os separadores'),
    ('p', 'Os separadores vêm por esta ordem: **Painel geral**, **Calendário**, **Aplicações** (Apps), **Pastas** (Folders), '
          '**Notas**, **Pomodoro e temporizador**, **Prateleira** (Shelf & drop), **Wi-Fi e Bluetooth**, **Música e letras** e '
          '**Fé** (Faith), depois os separadores de informação, IA e outros e, no fim, **Controlo**, que abre o Eduka-Settings '
          '(a roda dentada na ponta direita abre as definições do Eduka-Norra; o separador Definições das versões anteriores '
          'fazia o mesmo e já não existe). Só os separadores importantes estão ligados desde o início: Painel geral, '
          'Calendário, Aplicações, Pastas, Notas, Wi-Fi e Bluetooth, Música e letras, Notificações, Meteorologia e Controlo. '
          'Ligue os outros em Eduka-Settings → Eduka-Norra → **Módulos** quando forem precisos.'),
    ('img', 'settings-notch-modules', 'Eduka-Settings → Eduka-Norra → Módulos: os separadores ligados desde o início (a '
                                      'Meteorologia está mais abaixo, em Informação).'),
    ('table', ['Grupo', 'Separadores'], [
        ['Principal', '**Painel geral**, **Calendário** (a agenda do Centro de ações e calendários da escola), **Aplicações**, '
                      '**Pastas**, **Notas** com cartões, **Pomodoro e temporizador** (temporizador de aula, Pomodoro, '
                      'cronómetro), **Prateleira** (largue ficheiros no entalhe; zip, fotos, vídeos e PDF mais pequenos), '
                      '**Wi-Fi e Bluetooth**, **Música e letras**, **Notificações** e **Controlo**.'],
        ['Fé', '**Fé**: as religiões escolhidas no Eduka-Settings (nenhuma no início).'],
        ['Informação', '**Sistema** (processador, memória, disco, rede), **Meteorologia** (as próximas horas ou sete dias), '
                       '**Relógio mundial** com planeador de reuniões, **Moeda**, **Progresso do dia** com a hora de dormir.'],
        ['IA e código', '**Tradução** (Google Translate, Microsoft Bing Translator, DeepL ou LibreTranslate), **Conversa com '
                        'IA** (Claude, ChatGPT, Gemini, Microsoft Copilot, DeepSeek, Grok, um servidor da API da OpenAI ou '
                        'Ollama), **Uso de IA** (AI usage), **Claude Code**, **GitHub**.'],
        ['Mais', '**Marcadores**, **Saúde** (água, pausas, descanso dos olhos, respiração), **Receber de um telemóvel**, '
                 '**Edukasaun** (os programas de aprendizagem por nível de ensino), **Tarefas**, **Teleponto**, **Rádio**, '
                 '**Buddy**, **Tempo de ecrã**, **Quando o PC fica sozinho**, **Texto do ecrã**.'],
    ]),
    ('img', 'notch-modules', 'Alguns separadores: Calendário, Notas (uma lição com cartões de estudo), Meteorologia e Tradução.'),
    ('tip', 'As tarefas entendem palavras do dia a dia em inglês, tétum, português e indonésio: "TPC de matemática amanhã 14h", '
            '"aban tuku 10", "besok jam 2 siang" ou "Ler todos os dias". Nas notas, linhas como "pergunta :: resposta" tornam-se '
            'cartões. Cada nota é um ficheiro próprio na pasta .config/eduka-norra/notes da sua pasta pessoal.'),
    ('h3', 'Aplicações e Pastas'),
    ('p', '**Aplicações** (Apps) mostra só os programas que escolhe para o Eduka-Norra (os favoritos do Eduka-Desktop estão '
          'no painel geral). **Adicionar uma aplicação** (Add an app) escolhe um de uma lista; no Eduka-Desktop clique com o '
          'botão direito num programa e no gestor de ficheiros num ficheiro de programa (.desktop): **Adicionar a aplicação ao '
          'Eduka-Norra**. Um clique abre o programa; um clique direito abre-o ou retira-o do Eduka-Norra. **Pastas** '
          '(Folders) abre a pasta pessoal, Ambiente de trabalho, Documentos, Transferências, Imagens, Música, Vídeos, o Lixo e as '
          'pens USB ligadas, cada uma com um clique, no seu gestor de ficheiros.'),
    ('img2', [('notch-apps', 'Aplicações: os programas escolhidos para o Eduka-Norra; + Adicionar uma aplicação acrescenta um.'),
              ('notch-folders', 'Pastas: as pastas da conta e o Lixo.')]),
    ('h3', 'Notificações a cores'),
    ('p', 'Enquanto o Eduka-Norra está ligado com o seu separador **Notificações**, todas as notificações aparecem nele, por '
          'baixo da pílula, e nunca no canto do ecrã; o sino sai do Eduka-Panel e o separador Notificações mostra as não lidas '
          'com um número vermelho. Cada uma tem a cor do seu programa numa faixa com um brilho suave: WhatsApp verde, Gmail vermelho, '
          'Telegram azul, Slack beringela, Discord violeta, Signal e Outlook azuis, o calendário laranja, uma religião a sua '
          'própria cor e o sistema cinzento claro. Os botões da mensagem (**Responder**, **Marcar como lida** …) também lá estão. '
          'Um clique abre o programa ou a lista de notificações; todas ficam no separador Notificações. Desligue o Eduka-Norra '
          '(ou o seu separador Notificações) e as notificações voltam ao Eduka-Panel. Eduka-Settings → Eduka-Norra → '
          '**Notificações e teclas** define quanto tempo ficam e desliga as cores.'),
    ('img', 'notch-notifications', 'Três notificações no Eduka-Norra: WhatsApp com os seus botões, Gmail e Telegram.', 'half'),
    ('h3', 'Wi-Fi, a ligação e códigos QR'),
    ('p', 'O separador **Wi-Fi e Bluetooth** começa com o país, a cidade, o endereço de internet e o endereço deste computador na '
          'rede da escola; o botão de copiar põe o endereço na área de transferência. Por baixo está a ligação neste momento: o '
          'sinal em dBm e em barras (−50 é muito bom, −70 razoável, abaixo de −80 lento), a velocidade de descarga e de envio, e '
          'se o computador está **ligado**, **limitado** (uma rede sem internet) ou **desligado**. Enquanto o Eduka-Norra mostra '
          'o Wi-Fi e o Bluetooth, o Eduka-Panel deixa de mostrar os seus dois ícones; Eduka-Settings → Eduka-Norra → '
          'Notificações e teclas → **Wi-Fi e Bluetooth também no Eduka-Panel** mantém-nos lá.'),
    ('img', 'notch-network', 'Wi-Fi e Bluetooth: a bandeira, os endereços, o sinal e a velocidade, as redes e o Bluetooth.'),
    ('p', 'O botão da câmara abre a mesma pequena janela da câmara no canto e lê o **código QR de uma rede Wi-Fi** (num '
          'router, num cartaz ou num telemóvel que partilha o seu '
          'Wi-Fi); também se pode abrir a imagem de um código, e **Escrever…** (Type it in…) recebe à mão o nome, a segurança '
          '(WPA/WPA2, WPA3, WEP ou aberta) e a palavra-passe, também para uma rede oculta. Antes de ligar escolhe se a rede fica '
          'guardada. O botão QR mostra o código do Wi-Fi que este computador usa, e um telemóvel entra apontando a câmara para '
          'ele. Os mesmos botões estão em Eduka-Settings → Rede e Bluetooth → **Ligação** (Connection).'),
    ('img', 'wifi-qr', 'Partilhar este Wi-Fi com um telemóvel: o código QR da rede.', 'half'),
    ('h3', 'Meteorologia, música, letras, cumprimentos e feriados'),
    ('p', '**Meteorologia** (ligada desde o início) mostra as próximas horas (o céu, a temperatura e a probabilidade de '
          'chuva) ou, com **Dias** (Days), '
          'até sete dias; numa noite limpa aparece a lua. O **Relógio mundial** mostra um sol ou uma lua em cada lugar: dia ou '
          'noite lá.'),
    ('img', 'notch-weather', 'Meteorologia: as próximas horas com a probabilidade de chuva.'),
    ('p', '**Música e letras** mostra a música de qualquer leitor (VLC, Rhythmbox, Audacious, Spotify, Firefox ou Chromium com o '
          'YouTube …); com dois leitores, uma lista escolhe aquele que os botões controlam, e sem leitor os que estão instalados '
          'podem ser abertos daqui. Com **Letras sincronizadas** ligadas (Eduka-Settings → Eduka-Norra → Features), as linhas '
          'acompanham a música; **−0.5 s** e **+0.5 s** deslocam-nas quando um vídeo começa com uma introdução. As letras vêm de '
          'um servidor Lyrica da escola (o endereço em Features), do LRCLIB ou, quando estes não as têm, do **NetEase Cloud '
          'Music**, que conhece muitas canções da Ásia (Features pode desligá-lo). Cada linha chega quando é cantada, também '
          'depois de uma pausa ou de um salto na música e com leitores que respondem tarde ou não dizem onde estão na música; '
          'numa pausa curta fica a linha anterior. Sem internet, ou quando um servidor não responde, a letra é pedida de novo '
          'pouco depois.'),
    ('img', 'notch-music', 'Música e letras: o leitor, a música e a linha que está a ser cantada.'),
    ('p', 'De manhã, ao meio-dia, à tarde e à noite, o Eduka-Norra **cumprimenta** com a data e a meteorologia, na língua do '
          'Eduka-Desktop. O seu **calendário** marca a vermelho os feriados nacionais do país (Timor-Leste está incluído, os outros '
          'países vêm da internet) e conta os dias até ao próximo. Hoje tem uma marca redonda, o dia em que clica recebe um '
          'anel e os dias com um evento têm um ponto; o calendário segue o aspeto e a transparência do Eduka-Norra.'),
    ('img', 'notch-calendar', 'O calendário do Eduka-Norra com os feriados de Timor-Leste.'),
    ('p', 'Os **avisos** de sismos, tsunamis, tempestades e mau tempo perto do computador aparecem no Eduka-Norra, com a fonte e a '
          'hora (ligam-se e desligam-se em Eduka-Settings → Relógio e meteorologia). A notificação de um aviso tem ondas à volta '
          'da imagem; até ser lido, a margem do notch fechado pulsa a vermelho ou laranja com um **!**, e o painel geral mostra o '
          'aviso atrás do relógio. Um clique marca-o como lido.'),
    ('img', 'notch-alert', 'A notificação de um aviso no Eduka-Norra: um sismo a 60 km.', 'half'),
    ('img', 'notch-dashboard-alert', 'O aviso atrás do relógio do painel geral até ser lido.'),
    ('p', 'Os sismos pequenos só contam **perto deste computador** (o que as pessoas podem sentir aqui) e os avisos de '
          'tsunami só para esta região. Os sismos de magnitude 7 ou mais e os maiores desastres do **mundo inteiro** (alertas '
          'vermelhos do GDACS: ciclones, cheias, vulcões, incêndios florestais, tsunamis) chegam como **notícias**: "No mundo: '
          '…", num azul calmo com um **i** em vez de um **!** vermelho ou laranja, uma vez por acontecimento, em silêncio com '
          'Não incomodar e por cima de um programa em ecrã inteiro. Eduka-Settings → Eduka-Panel → Relógio e meteorologia → '
          '**Também os grandes sismos e desastres do mundo inteiro (como notícias)** desliga as notícias do mundo; os avisos '
          'perto deste lugar ficam.'),
    ('img', 'notch-world', 'Notícias do mundo no Eduka-Norra: um grande sismo longe daqui, a azul com um i.', 'half'),
    ('img', 'settings-clock', 'Eduka-Settings → Eduka-Panel → Relógio e meteorologia: a meteorologia, os avisos e as notícias '
                              'do mundo.'),
    ('note', 'De onde vêm os dados: a meteorologia do **Open-Meteo** e, quando este não responde, do **MET Norway**; os sismos '
             'do **BMKG**, do **USGS** e do **EMSC** (um sismo comunicado por vários aparece uma só vez); os tsunamis e outras '
             'catástrofes do **GDACS**.'),
    ('h3', 'Notícias de educação'),
    ('p', 'Uma vez por dia, alguns minutos depois do arranque e a partir das 7 horas, o Eduka-Norra fala de um **inventor**, '
          'de uma **descoberta** ou **invenção**, do **clima**, do **espaço**, da **saúde**, da **educação** ou de um **dia '
          'mundial** da UNESCO e das Nações Unidas: numa notificação de três linhas e durante todo o dia no texto que corre no '
          'notch fechado. As notícias estão escritas no Eduka em inglês, português, indonésio e tétum, por isso não é precisa '
          'internet e nada é enviado, e todos os computadores de uma turma mostram o mesmo no mesmo dia. Espera enquanto um '
          'programa ocupa o ecrã inteiro ou o Não incomodar está ligado. Um clique procura o assunto na Wikipédia na língua do '
          'ambiente de trabalho (português para o tétum). Eduka-Settings → Eduka-Norra → Funções → **Dia, país e avisos** → '
          '**Notícias de educação uma vez por dia** desliga-as.'),
    ('img', 'notch-edu', 'Notícias de educação: sabia que, com um telescópio simples, se veem as quatro grandes luas de Júpiter?', 'half'),
    ('h3', 'Fé'),
    ('p', 'No início o Eduka-Norra não mostra nenhuma religião. Em Eduka-Settings → Eduka-Norra → **Religião** (Religion), marque '
          'uma ou várias: Católica, Protestante, Islão, Hindu, Budista, Judaica, Sikh, Bahá\'í, Jainista, Xintoísmo, Taoísmo, '
          'Costumes locais (Adat) ou Sem religião. O separador **Fé** (Faith) tem então um botão para cada uma, na sua cor, com '
          'três partes:'),
    ('ul', [
        '**O calendário e o culto do dia**: a data no seu calendário (hégira, hebraico, o calendário lunar chinês, o tempo do '
        'ano litúrgico, o ano Saka e o Pawukon de Bali …), o próximo dia santo e as horas do dia: as cinco orações com o Imsak e '
        'a direção da qibla, o Angelus e a missa, a Puja Trisandhya, o Shabat e mais. Os dias que seguem a observação da lua '
        'estão marcados com ≈: podem diferir um dia da data anunciada.',
        '**Versículo do dia** e **Orações**: de traduções de uso livre ou na língua original; com internet também na língua do '
        'ambiente de trabalho, a partir de serviços abertos (pode ser desligado).',
        '**Dias santos**: as próximas festas e dias de jejum, com os dias que faltam.',
    ]),
    ('img2', [('notch-faith', 'Islão: a data da hégira, as horas de oração, a qibla e a Al-Fatiha.'),
              ('notch-faith-days', 'Católica: o Advento, o Angelus e as próximas festas.')]),
    ('p', 'O separador **Religião** do Eduka-Settings escolhe também o modo de cálculo das horas de oração (Kemenag, o método da '
          'Indonésia, ou outros oito), a escola do Asr e uma correção da data da hégira, os lembretes alguns minutos antes e à '
          'hora (com o toque ou com o seu próprio chamamento à oração), a hora do seu próprio culto, dias próprios e o endereço '
          'iCalendar da sua paróquia, mesquita ou templo. Tudo é calculado no computador, também sem internet.'),
    ('img', 'settings-notch-faith', 'Eduka-Settings → Eduka-Norra → Religião com católica e islão escolhidas.'),
    ('h3', 'IA e código'),
    ('p', 'A **Tradução** envia o texto para um tradutor, não para uma IA: escolha **Google Translate**, **Microsoft Bing '
          'Translator**, **DeepL** ou **LibreTranslate** (um servidor da escola) no topo do separador e o idioma à direita; '
          '[[Ctrl+Enter]] traduz. **No navegador** abre a página do tradutor com o texto e **Copiar** leva a tradução. O Google '
          'Translate conhece o tétum; o DeepL precisa de uma chave da escola.'),
    ('img', 'notch-translate', 'Tradução com o Google Translate: de inglês para tétum.'),
    ('p', 'A **Conversa com IA** responde com a IA escolhida em baixo no separador: **Claude**, **ChatGPT**, **Gemini**, '
          '**Microsoft Copilot**, **DeepSeek**, **Grok**, um **servidor** da escola que fala a API da OpenAI, ou o **Ollama** '
          '(sem internet). Sem uma chave da escola o botão diz **No navegador**: a pergunta abre-se na página de conversa dessa '
          'IA no navegador (inicie lá a sessão) e fica também na área de transferência. O Microsoft Copilot abre sempre lá. Com '
          'uma chave, as respostas chegam ao Eduka-Norra.'),
    ('img', 'notch-ai', 'Conversa com IA: sem chave a pergunta abre-se na página de conversa da IA, no navegador.'),
    ('p', '**Uso de IA** '
          'mostra quanto o Claude Code e o Codex foram usados nas últimas horas, hoje e esta semana, lido dos seus próprios '
          'ficheiros neste computador. O **Claude Code** mostra as suas perguntas, pedidos de permissão e trabalho terminado como '
          'notificações depois de **Ligar o Claude Code** nesse separador. O **GitHub** lista os pull requests que esperam a sua '
          'revisão (com um token só de leitura).'),
    ('h3', 'Ficheiros do telemóvel'),
    ('p', 'Em **Receber de um telemóvel** prima **Receber**: aparecem um código QR e um endereço. Um telemóvel na mesma rede Wi-Fi '
          'abre-o, escolhe fotos, vídeos ou ficheiros (ou escreve um texto) e envia; chegam à prateleira e a Transferências → '
          'Eduka-Norra. O endereço tem uma palavra secreta, só os telemóveis da rede da escola são atendidos e a receção para '
          'sozinha após 15 minutos sem uso.'),
    ('h3', 'O Buddy e as zonas de encaixe'),
    ('p', 'O **Buddy** é um pequeno gato, cão ou mocho ao lado do entalhe: os olhos seguem o ponteiro, abana ao ritmo da música e '
          'dormita quando o computador fica sozinho. Arraste-o para onde quiser; um duplo clique abre o Eduka-Norra, um clique '
          'direito esconde-o. Com as **zonas de encaixe** ligadas, arraste uma janela pelo título até ao entalhe: aparecem metades, '
          'terços, quartos e o ecrã inteiro; largue a janela num deles e ela ocupa esse lugar.'),
    ('img', 'notch-snap', 'Zonas de encaixe: uma janela arrastada para o entalhe vai para a metade direita.'),
    ('h3', 'O Eduka-Norra no Centro de ações e no Eduka-Settings'),
    ('p', 'O pequeno botão ao lado do botão de sincronizar a hora, no topo do Centro de ações, mostra ou esconde o Eduka-Norra; '
          'um clique direito nele abre as definições. **Eduka-Settings → Eduka-Norra** tem cinco separadores: **Eduka-Norra** '
          '(ligar ou desligar, estilo, lugar, tamanho, abrir e esconder, o entalhe fechado, notificações, cópia de segurança), '
          '**Módulos** (ligue o que precisa), **Funções** (letras, rádio, calendários, lembretes, notícias de educação, '
          'relógio mundial, moeda, '
          'temporizadores, saúde, ausência, conversa com IA, tradução, ficheiros do telemóvel, meteorologia), **Religião** e '
          '**Buddy e mais** (Buddy, zonas de encaixe e doca).'),
    ('img2', [('action-center-notch', 'O botão do Eduka-Norra no Centro de ações.'), ('settings-notch', 'Eduka-Settings → Eduka-Norra.')]),
    ('img', 'settings-notch-translate', 'Eduka-Settings → Eduka-Norra → Funções → Tradução: chaves da escola (só o DeepL '
                                        'precisa de uma) e o servidor LibreTranslate.'),
    ('note', 'O estilo "O tema do Eduka-Desktop" segue o tema do ambiente de trabalho (claro, escuro, Liquid Glass, Transparan). '
             'O Eduka-Norra começa desligado; o interruptor Ligado/Desligado no topo de cada separador de Eduka-Settings → '
             'Eduka-Norra liga-o. A ideia vem do Poni de Alim AJ (poni.web.id).'),
    ('warn', 'A tradução e a conversa com IA só enviam o que lá se escreve, para o tradutor ou a IA que escolheu. As chaves da '
             'escola (Funções → Conversa com IA e Tradução) ficam em ficheiros que só a sua conta pode ler.'),
]),
('notifications', 'Notificações', [
    ('p', 'Os programas mostram mensagens curtas em baixo à direita, por cima do relógio. Desaparecem sozinhas passados alguns '
          'segundos; o ícone das notificações no painel guarda as últimas. Clique nele para as ler outra vez ou para as apagar. '
          'Enquanto o Eduka-Norra está ligado, todas as mensagens aparecem lá, na cor do seu programa, e o sino sai do painel '
          '(veja Eduka-Norra); desligue o Eduka-Norra e as mensagens voltam ao painel.'),
    ('p', 'Quando o Eduka Update System encontra atualizações, uma notificação diz quantas há; **Abrir** inicia o Eduka Update '
          'System. Chega uma vez para cada novo número de atualizações.'),
    ('img', 'recording-saved', 'Uma notificação: a gravação do ecrã foi guardada.', 'half'),
    ('p', '**Não incomodar** (no Centro de ações e na lista de notificações) deixa as mensagens em silêncio; só as urgentes continuam a '
          'aparecer. Eduka-Settings → Eduka-Panel → Notificações define quanto tempo as mensagens ficam e se são guardadas.'),
]),
('settings', 'Eduka-Settings', [
    ('p', 'O Eduka-Settings é o único lugar para todas as definições do Edukasaun Desktop Suite. Abra-o a partir do menu (botão '
          '**Definições**), com [[Super+I]], ou com o botão direito num mosaico do Centro de ações ou num ícone de estado do painel. '
          'A primeira página, **Todas as definições**, mostra cada definição como um mosaico com uma descrição curta; **Procurar uma '
          'definição**, no topo da barra lateral, pesquisa em todas. A barra lateral tem quatro grupos; as páginas sobre o mesmo '
          'assunto partilham uma entrada com separadores em cima.'),
    ('img', 'settings-overview', 'Todas as definições (All Settings), a primeira página do Eduka-Settings.'),
    ('p', 'No topo de **Todas as definições**, **Este computador** (This computer) mostra a marca e o modelo, o processador, a '
          'memória, o armazenamento, os gráficos, o ecrã, a bateria e o sistema. **Copiar detalhes** copia-os, para um professor, '
          'uma oficina de reparação ou um fórum. Uma página desliza com a roda do rato sem mudar pelo caminho uma caixa de escolha '
          'ou um controlo deslizante; clique primeiro num controlo para o mudar com a roda.'),
    ('p', 'A maior parte das alterações é usada logo. **Aplicar** ([[Ctrl+S]]) aplica tudo e mantém a janela aberta; **Guardar e fechar** '
          'aplica e fecha. As definições do computador inteiro (outras contas, ecrã de entrada, Controlo parental, impressões '
          'digitais) pedem a palavra-passe de um administrador. **Repor as predefinições do Eduka-Desktop…** (Desempenho e '
          'manutenção → Manutenção) repõe as predefinições Edukasaun do Eduka-Desktop e do Eduka-Panel; os favoritos, os programas '
          'fixados e o ecrã de entrada mantêm-se.'),
    ('table', ['Grupo', 'Páginas'], [
        ['PERSONALIZAR', 'Aparência (Tema, Tipos de letra, Efeitos) · Fundo e ambiente de trabalho (Fundo, Ícones do ambiente de '
                         'trabalho)'],
        ['EDUKA DESKTOP', 'Eduka-Desktop · Eduka-Quick · Eduka-Panel (Painel, Relógio e meteorologia, Notificações) · Janelas e áreas '
                          'de trabalho (Janelas, Áreas de trabalho e cantos, Capturas e gravação)'],
        ['REDE E DISPOSITIVOS', 'Rede e Bluetooth (Wi-Fi e rede, Bluetooth) · Ecrã e energia (Ecrã, Energia e bateria) · Som (Som, '
                                'Som nítido, Qualidade e correções) · Teclado (Teclado, Atalhos) · Rato e toque (Rato, Touchpad, '
                                'Ecrã tátil) · Impressoras'],
        ['SISTEMA', 'Utilizadores e entrada (Utilizadores, Ecrã de entrada, Impressão digital) · Idioma e hora · Programas '
                    'predefinidos · Acessibilidade · Controlo parental (Controlo parental, Privacidade) · Desempenho e manutenção'],
    ]),
    ('p', 'No fim de Todas as definições, **Ferramentas avançadas** lista as ferramentas do LXQt e do Debian que estão instaladas '
          '(programas de arranque, método de introdução, ligações de rede, gestor de Bluetooth, configuração de impressoras, discos, '
          'firewall, fontes de software). Não são precisas no dia a dia e ficam escondidas no menu.'),
]),
('network', 'Rede, Bluetooth, energia, impressoras e programas predefinidos', [
    ('p', 'Estas páginas do Eduka-Settings substituem as ferramentas separadas do LXQt e do GNOME, para que todas as definições '
          'fiquem num só lugar.'),
    ('h3', 'Wi-Fi e rede'),
    ('ul', [
        'A linha de cima mostra a ligação, o seu endereço, o interruptor do Wi-Fi e o **Modo de avião**.',
        '**Redes Wi-Fi**: escolha uma rede e prima **Ligar**; uma rede com cadeado pede a palavra-passe uma vez. **Procurar de '
        'novo** procura redes; **Rede oculta…** liga a uma rede que não mostra o nome.',
        'Uma palavra-passe errada ou alterada é pedida de novo. Quando não aparece nenhuma rede, a página diz porquê (sem '
        'adaptador Wi-Fi, sem controlador ou firmware, desligado, não usado pelo NetworkManager) e oferece um botão quando '
        'ajuda: **Ligar o Wi-Fi**, **Usar este adaptador** ou **Controladores…**. A janela de rede do Eduka-Panel faz o mesmo.',
        '**Redes guardadas**: ligar automaticamente ou não, **Endereço…** para um endereço fixo (por exemplo para um servidor da '
        'escola) e **Esquecer**. Alterar uma rede guardada pode pedir a palavra-passe de um administrador.',
        '**Mais opções (VPN, proxy)…** abre a ferramenta de ligações de rede quando está instalada.',
    ]),
    ('img', 'settings-network', 'Rede e Bluetooth → Wi-Fi e rede.'),
    ('h3', 'Ligação'),
    ('p', 'O separador **Ligação** (Connection) mostra a ligação neste momento: ligado à internet, ligado sem internet '
          '(limitado) ou desligado, a rede e o seu sinal em dBm e em barras (−50 é muito bom, −70 razoável, abaixo de −80 lento) '
          'e a velocidade de descarga e de envio. **Wi-Fi com um código QR**: **Ler um código** com a câmara (ou abrir a imagem '
          'de um código), **Escrever…** à mão, ou **Mostrar o código deste Wi-Fi** para um telemóvel entrar. Escolhe se uma rede '
          'lida fica guardada. A leitura precisa do pacote zbar-tools; escrever à mão funciona sem ele.'),
    ('img', 'settings-connection', 'Rede e Bluetooth → Ligação: o sinal, a velocidade e o Wi-Fi com um código QR.'),
    ('h3', 'Bluetooth'),
    ('p', 'Ligue o Bluetooth, coloque o dispositivo em modo de emparelhamento (veja o manual), prima **Procurar dispositivos**, '
          'escolha-o e prima **Ligar**. Auscultadores, altifalantes, ratos, teclados e telemóveis aparecem como ligados, '
          'emparelhados ou encontrados; **Remover** esquece um dispositivo. Os dispositivos que mostram um código para escrever '
          'precisam do Gestor de Bluetooth (Blueman).'),
    ('img', 'settings-bluetooth', 'Rede e Bluetooth → Bluetooth.'),
    ('h3', 'Energia e bateria'),
    ('ul', [
        'Nos portáteis: a carga, o tempo restante ou até ficar cheia, e a saúde da bateria.',
        '**Modo de energia**: Poupança de energia (a bateria dura mais), Equilibrado ou Desempenho (quando o power-profiles-daemon '
        'está instalado).',
        '**Quando o computador não é usado**: desligar o ecrã, bloquear, suspender ou encerrar após alguns minutos, ligado à '
        'corrente e na bateria; não enquanto um vídeo ou uma apresentação ocupa o ecrã.',
        '**Ao fechar a tampa** (portáteis), o **botão de energia** e a **bateria quase vazia**: o que o computador faz.',
    ]),
    ('img', 'settings-power', 'Ecrã e energia → Energia e bateria (um computador de secretária sem bateria).'),
    ('h3', 'Impressoras'),
    ('p', 'A maioria das impressoras de rede e USB aparece sozinha. Escolha uma impressora para a tornar predefinida, imprimir uma '
          'página de teste ou cancelar os seus trabalhos. **Adicionar uma impressora…** abre a configuração de impressoras (ou a '
          'página do CUPS no navegador web).'),
    ('img', 'settings-printers', 'Impressoras.'),
    ('h3', 'Programas predefinidos'),
    ('p', 'Escolha que programa abre páginas web, correio eletrónico, pastas, ficheiros de texto, imagens, vídeos, música, '
          'documentos PDF e ficheiros comprimidos (ZIP, 7z, tar …), e que terminal abre com [[Ctrl+Alt+T]]. Pode escolher '
          'qualquer programa instalado, por isso os programas que vêm com o LXQt podem ser removidos ou substituídos à vontade; '
          'quando um programa escolhido é desinstalado, é usado o seguinte que consegue abrir o ficheiro. Numa conta nova, o '
          'Photo abre as imagens, o Xanara os documentos PDF e o Taca os ficheiros comprimidos, a não ser que já tenha sido '
          'escolhido outro programa.'),
    ('img', 'settings-apps', 'Sistema → Programas predefinidos.'),
]),
('look', 'Aparência, fundo e tipos de letra', [
    ('p', '**Aparência → Tema** escolhe um de sete temas. Cada tema dá estilo aos programas Qt e LXQt, às caixas de diálogo, aos '
          'menus e às molduras das janelas; os programas GTK usam o seu aspeto padrão claro ou escuro.'),
    ('table', ['Tema', 'Para'], [
        ['**Eduka-Pastel** (predefinido)', 'O azul suave do logótipo do Edukasaun OS; claro e amigável para a escola.'],
        ['Eduka-Default-Theme', 'Um aspeto calmo e claro com destaques coloridos.'],
        ['**Eduka-Low-Theme**', 'Computadores muito antigos ou lentos: sem transparência, sem efeitos, a menor memória.'],
        ['Liquid Glass', 'Vidro leitoso com contornos claros (precisa de compositor e de 4 GB de memória).'],
        ['Edukasaun-Dark', 'Um tema escuro para a noite ou salas com projetores.'],
        ['Eduka-Transparan', 'Painéis e menus transparentes.'],
        ['Eduka-MultiColor', 'Uma cor diferente para cada categoria, mosaico e botão do painel.'],
    ]),
    ('img', 'settings-appearance', 'Aparência → Tema.'),
    ('ul', [
        '**Cor de destaque**: a cor dos botões, interruptores e destaques.',
        '**Vidro fosco**: um desfoque atrás do Eduka-Panel, do Eduka-Desktop e das suas janelas (precisa de gráficos 3D; desligado no VirtualBox).',
        '**Ambiente de trabalho desfocado atrás do ecrã de saída**: funciona em qualquer computador.',
        '**Tipos de letra**: as letras do ambiente de trabalho, dos documentos e dos títulos das janelas, o tamanho e a suavização.',
        '**Efeitos**: animações e o compositor (Automático serve para a maioria dos computadores).',
        '**Fundo e ambiente de trabalho**: imagens de /usr/share/background/Edukasaun ou suas, uma apresentação de imagens, e os ícones do ambiente de trabalho.',
    ]),
    ('note', 'As imagens do sistema estão em /usr/share/EdukasaunOS: Backgrounds (fundos), SDDM Wallpaper (o ecrã de entrada), '
             'Eduka-Menu (o botão iniciar e os logótipos) e Avatar (imagens das contas). O Eduka-Settings mostra cada pasta na sua página.'),
]),
('desktop-panel', 'Definições do Eduka-Desktop, Eduka-Quick e Eduka-Panel', [
    ('p', '**Eduka-Desktop**: o tamanho do menu, Grelha ou Lista, as categorias mostradas, as cores dos mosaicos e as ajudas de acessibilidade.'),
    ('img', 'settings-desktop', 'Eduka-Settings → Eduka-Desktop.'),
    ('p', '**Eduka-Panel → Painel**: a altura e a posição do painel, o texto do botão MENU, os programas fixados e a barra de tarefas. '
          '**Relógio**: relógio digital ou analógico, segundos, a data e o tempo. **Notificações**: quanto tempo ficam as mensagens, '
          'Não incomodar e o histórico.'),
    ('img', 'settings-panel', 'Eduka-Settings → Eduka-Panel → Painel.'),
]),
('windows', 'Janelas, áreas de trabalho e captura do ecrã', [
    ('p', '**Janelas e áreas de trabalho** tem três separadores.'),
    ('h3', 'Janelas'),
    ('ul', [
        '**Foco**: "Clique numa janela para trabalhar nela" (como no Windows), ou "a janela debaixo do ponteiro recebe o teclado" '
        '(o foco segue o rato; a janela não sobe).',
        '**Colar com o botão do meio**: selecione texto e clique com o botão do meio do rato (ou toque com três dedos) para o colar.',
        '**Histórico da área de transferência**: [[Super+V]] lista os textos que copiou. Fica só na memória, nunca no disco; as '
        'palavras-passe copiadas de um gestor de palavras-passe não são guardadas.',
        '**Programas que não respondem**: propor forçar o fecho de um programa que não responde há 1, 2 ou 5 minutos.',
        '**Gestor de janelas**: Openbox (recomendado, o mais leve), xfwm4 (com o seu próprio compositor), KWin, Marco ou Compiz '
        '(efeitos 3D, instalado à parte). '
        'A escolha é usada a partir da próxima entrada.',
    ]),
    ('img', 'settings-windows', 'Janelas e áreas de trabalho → Janelas.'),
    ('img', 'clipboard', 'O histórico da área de transferência ([[Super+V]]): clique num texto para o copiar outra vez.', 'half'),
    ('h3', 'Áreas de trabalho e cantos'),
    ('p', 'Escolha o número de áreas de trabalho (1 a 8), se o painel as mostra e se a barra de tarefas mostra só as janelas da área '
          'atual. **Cantos ativos**: empurre o ponteiro para um canto do ecrã para abrir o Eduka-Desktop, mostrar o ambiente de '
          'trabalho, abrir o Centro de ações ou o Eduka-Quick, mudar de área de trabalho, mostrar as notificações ou bloquear o ecrã. '
          'Nada acontece enquanto um botão do rato estiver premido. Os cantos ativos funcionam na sessão X11.'),
    ('img', 'settings-workspaces', 'Janelas e áreas de trabalho → Áreas de trabalho e cantos.'),
    ('h3', 'Capturas e gravação'),
    ('ul', [
        '[[Print]]: o ecrã inteiro · [[Alt+Print]]: a janela ativa · [[Super+Shift+S]]: uma parte do ecrã · [[Super+Print]]: '
        'guardada logo em Imagens/Screenshots.',
        '[[Super+Alt+R]] inicia uma **gravação do ecrã** e para-a outra vez; o botão vermelho REC do painel também a para.',
        'É gravado o som do computador e, se quiser, o microfone. Os vídeos são ficheiros MP4 em Vídeos/Screen recordings; tocam em '
        'qualquer computador e telemóvel.',
        '"Fluidez" (15, 25 ou 30 imagens por segundo) e "Tamanho" (ficheiro pequeno até melhor imagem) servem computadores antigos e novos.',
    ]),
    ('img', 'recording', 'Durante a gravação: o botão vermelho REC com o tempo no Eduka-Panel.'),
    ('img', 'settings-capture', 'Janelas e áreas de trabalho → Capturas e gravação.'),
]),
('hang', 'Programas que deixam de responder', [
    ('p', 'Por vezes um programa bloqueia: a janela fica, mas já não reage. O Eduka-Panel dá por isso. Quando um programa não responde '
          'há dois minutos (o tempo pode ser mudado), uma pequena janela pergunta o que fazer:'),
    ('img', 'hang-dialog', 'Um programa não está a responder: Esperar ou Forçar fecho.', 'half'),
    ('ul', [
        '**Esperar**: o programa recebe mais tempo; muitos programas voltam a responder depois de uma tarefa longa.',
        '**Forçar fecho**: o programa é fechado de imediato. O trabalho não guardado nesse programa perde-se.',
    ]),
    ('p', 'Também pode fechar um programa bloqueado: prima [[Ctrl+Alt+Esc]] para a janela ativa, ou clique com o botão direito no seu '
          'botão da barra de tarefas → **Forçar fecho**. O Eduka pergunta primeiro. Os programas que mantêm o ambiente de trabalho a '
          'funcionar (o painel, o gestor de janelas, os ícones do ambiente de trabalho) nunca são fechados.'),
    ('img', 'force-close', 'Forçar fecho depois de [[Ctrl+Alt+Esc]].', 'half'),
]),
('display', 'Ecrã e gráficos', [
    ('p', 'A página **Ecrã** mostra que tipo de computador o Eduka-Desktop encontrou (portátil, computador de secretária, tablet ou '
          'máquina virtual) e o tamanho do ecrã.'),
    ('ul', [
        '**Escala**: 100, 110, 125, 150, 175 ou 200 %, ou **Tamanho à escolha** em passos de 5 % com o controlo '
        'deslizante, **−** e **+** (ou a roda do rato depois de clicar no controlo): torna o texto, os ícones, os painéis e as '
        'janelas maiores ao mesmo tempo. A escala recomendada está marcada. Uma nova escala é usada de imediato: '
        'o Eduka-Panel, o Eduka-Desktop, os ícones do ambiente de trabalho, as barras de título e os botões das janelas e o '
        'Eduka-Settings reiniciam com ela; os programas abertos mantêm o seu tamanho até serem reiniciados e, depois de '
        'terminar a sessão, todos os programas a seguem, também o Firefox, o Chromium e os programas GTK. Abaixo de 100 % '
        'não é oferecido, porque cortava as janelas; para '
        'letras mais pequenas use **Tipos de letra → Fator de escala do texto** (Fonts → Text scaling factor).',
        '**Ecrãs, projetores e televisores**: ver abaixo.',
        '**Gráficos**: as placas gráficas e os seus controladores, com conselhos quando falta um controlador ou o seu firmware. Em '
        'portáteis com duas placas, os jogos e programas que o pedem iniciam na placa dedicada; qualquer programa pode ser iniciado '
        'nela a partir do seu menu do botão direito no Eduka-Desktop.',
    ]),
    ('img', 'settings-display-scale', 'Ecrã → Escala: 100 a 200 %; um clique num tamanho usa-o de imediato.'),
    ('img', 'window-buttons', 'A barra de título de uma janela a 100 % (em cima) e a 150 % (em baixo): os botões minimizar, '
                              'maximizar e fechar crescem com a escala.'),
    ('h3', 'Projetores, televisores e segundos monitores'),
    ('p', 'Quando se liga um projetor, uma televisão ou um segundo monitor, o Eduka-Panel pergunta o que mostrar: **Só este ecrã**, '
          '**Duplicar** (a mesma imagem nos dois ecrãs, para as aulas), **Estender** (um grande ambiente de trabalho nos dois '
          'ecrãs) ou **Só o segundo ecrã**. Clique numa escolha ou prima o seu número. [[Super+P]] e o botão **Ecrã** do Centro '
          'de ações abrem a mesma escolha a qualquer momento; a escolha fica guardada para esse ecrã.'),
    ('img', 'screen-chooser', 'Foi ligado um segundo ecrã: o que deve ser mostrado?'),
    ('p', 'Uma nova imagem só fica quando prime **Manter** dentro de 15 segundos, assim um ecrã que não a consegue mostrar nunca '
          'fica escuro. Quando se desliga o cabo, o ambiente de trabalho volta ao ecrã do próprio computador.'),
    ('p', '**Eduka-Settings → Ecrã** mostra os ecrãs ligados com cabo: **Detetar ecrãs**, as quatro escolhas, onde fica o segundo '
          'ecrã e, para cada ecrã, a resolução, a frequência, a rotação e o ecrã principal (o ecrã do Eduka-Panel). Para o som de '
          'uma televisão ou projetor, escolha a sua saída HDMI em **Som**.'),
    ('img', 'settings-display', 'Eduka-Settings → Ecrã: os ecrãs, Duplicar, Estender e a resolução.'),
]),
('sound', 'Som', [
    ('p', 'Os problemas de som são frequentes nos computadores com Linux, por isso o Eduka-Settings tem uma página **Som** completa com '
          'três separadores. Funciona com PipeWire e com PulseAudio.'),
    ('h3', 'Som'),
    ('ul', [
        '**Altifalantes e auscultadores**: escolha a saída (altifalantes integrados, auscultadores, HDMI para projetor ou televisor, '
        'Bluetooth, USB) e a ligação; ajuste o volume; **Testar esquerda**, **Testar ambos** e **Testar direita** tocam um som curto em cada lado.',
        '**Volume máximo**: Normal (100 %), até 125 %, até 150 % (o padrão, como no pavucontrol) ou até 200 %. Acima de 100 % é '
        'o próprio computador que aumenta o som: a marca na barra é 100 % e a parte acima fica laranja. O painel, o Centro de '
        'ações, o Eduka-Norra e as teclas de volume sobem até lá.',
        '**Programas**: cada programa que toca som agora, com o seu próprio volume (um vídeo baixo pode ficar mais alto do que o '
        'resto), silenciar e os altifalantes onde toca.',
        '**Microfone**: o dispositivo de entrada, a ligação e o nível.',
        '**Placa de som**: o perfil de cada placa. Um perfil com HDMI envia o som para um projetor; para auscultadores Bluetooth '
        '"High Fidelity Playback (A2DP)" soa melhor, "Headset" é para chamadas com o microfone.',
    ]),
    ('img', 'settings-sound', 'Som: os altifalantes, o volume máximo e o volume de cada programa.'),
    ('h3', 'Som nítido'),
    ('p', 'O **EasyEffects** melhora o som de todos os programas. É um programa à parte: prima uma vez **Instalar o EasyEffects…** e '
          'depois escolha um som. Para altifalantes e auscultadores: Desligado, **Voz nítida** (aulas, vídeos e chamadas), Música, '
          'Volume uniforme, Altifalantes de portátil, Loudness, Auscultadores e Graves (os quatro últimos são predefinições de '
          'JackHack96). Para o microfone: **Microfone nítido** (menos ruído de fundo para aulas online e gravações). O interruptor '
          '"Som nítido" na janela do som do painel liga-o ou desliga-o rapidamente.'),
    ('img', 'settings-clear-sound', 'Som nítido com o EasyEffects.'),
    ('h3', 'Qualidade e correções'),
    ('ul', [
        '**Tocar a música à sua própria taxa** (44,1 ou 48 kHz) em vez de a converter.',
        '**Manter a placa de som acordada**: sem cortar o primeiro segundo e sem estalos; os projetores mantêm o som.',
        '**Memória de som maior**: sem estalidos em computadores antigos ou ocupados (um pouco de atraso).',
        '**Melhor qualidade de conversão** (usa mais tempo do processador).',
        '**Aplicar e reiniciar o som** usa as escolhas; **Repor as definições de som** retira-as outra vez.',
        '**Verificar o meu som** procura os problemas habituais (sem som, volume muito baixo, sem dispositivo, Bluetooth em modo de '
        'chamada, firmware em falta) e propõe uma correção com um clique para cada um.',
    ]),
    ('img', 'settings-sound-quality', 'Qualidade e correções com o resultado de "Verificar o meu som".'),
    ('tip', 'O projetor não tem som? Escolha a saída HDMI no separador Som, ou o perfil HDMI da placa, e prima "Testar ambos".'),
]),
('keyboard', 'Teclado e atalhos', [
    ('p', '**Teclado**: as disposições (por exemplo US, português, indonésio), a tecla que muda entre elas, a repetição das teclas e o '
          'Num Lock ("Automático" liga-o nos computadores de secretária e desliga-o nos portáteis). O painel mostra a disposição atual.'),
    ('img', 'settings-keyboard', 'Teclado.'),
    ('p', '**Atalhos** lista todos os atalhos do LXQt e do Eduka juntos. Desmarque uma linha para libertar a sua tecla. Uma tecla que o '
          'LXQt, o utilizador ou o gestor de janelas já usam nunca recebe uma segunda função.'),
    ('table', ['Teclas', 'O que fazem'], [
        ['[[Super]]', 'Abrir ou fechar o Eduka-Desktop'],
        ['[[Super+Q]]', 'Eduka-Quick'],
        ['[[Super+S]]', 'Procurar programas e ficheiros'],
        ['[[Super+R]] ou [[Alt+F2]]', 'Executar um comando'],
        ['[[Super+V]]', 'Histórico da área de transferência'],
        ['[[Super+E]]', 'Gestor de ficheiros'],
        ['[[Super+I]]', 'Eduka-Settings'],
        ['[[Super+A]]', 'Centro de ações'],
        ['[[Super+N]]', 'Notificações'],
        ['[[Super+D]]', 'Mostrar o ambiente de trabalho (outra vez: as janelas voltam)'],
        ['[[Super+M]] / [[Super+Shift+M]]', 'Minimizar todas as janelas / trazê-las de volta'],
        ['[[Super+Up]] / [[Super+Down]]', 'Maximizar / restaurar a janela'],
        ['[[Super+Left]] / [[Super+Right]]', 'Janela na metade esquerda / direita do ecrã'],
        ['[[Super+Shift+Left]] / [[Super+Shift+Right]]', 'Janela para o ecrã da esquerda / direita'],
        ['[[Ctrl+Super+Left]] / [[Ctrl+Super+Right]]', 'Área de trabalho anterior / seguinte'],
        ['[[Alt+Tab]]', 'Mudar de janela'],
        ['[[Alt+F4]]', 'Fechar a janela'],
        ['[[Ctrl+Alt+Esc]]', 'Forçar o fecho do programa da janela ativa'],
        ['[[Ctrl+Shift+Esc]]', 'Gestor de tarefas'],
        ['[[Ctrl+Alt+T]]', 'Terminal'],
        ['[[Super+L]]', 'Bloquear o ecrã'],
        ['[[Ctrl+Alt+Delete]]', 'Ecrã de saída: bloquear, terminar sessão, suspender, reiniciar, desligar'],
        ['[[Print]] / [[Alt+Print]]', 'Captura do ecrã / da janela'],
        ['[[Super+Shift+S]]', 'Captura de uma área'],
        ['[[Super+Print]]', 'Captura guardada logo'],
        ['[[Super+Alt+R]]', 'Iniciar ou parar uma gravação do ecrã'],
        ['[[Super+P]]', 'Ecrãs e projetor'],
        ['[[Super+.]]', 'Emoji e símbolos'],
        ['[[Super+Space]]', 'Disposição de teclado seguinte'],
        ['[[Super+U]]', 'Definições de acessibilidade'],
        ['[[Ctrl+Super+Enter]]', 'Leitor de ecrã ligado ou desligado'],
        ['[[Ctrl+Super+O]]', 'Teclado no ecrã ligado ou desligado'],
        ['[[Super+=]]', 'Lupa'],
    ]),
    ('img', 'settings-shortcuts', 'Teclado → Atalhos.'),
]),
('mouse', 'Rato, touchpad, ecrã tátil e caneta', [
    ('ul', [
        '**Rato**: velocidade do ponteiro, botões para canhotos, velocidade do duplo clique e a roda.',
        '**Touchpad**: ligado ou desligado, tocar para clicar (um dedo esquerdo, dois dedos direito), deslocamento natural, desligar '
        'ao escrever, **tocar e arrastar** (toque, volte a pousar o dedo e mova-o) e **bloqueio de arrasto** (levantar o dedo não '
        'larga o que arrasta; toque para largar). As definições feitas sem touchpad ficam guardadas para quando houver um.',
        '**Ecrã tátil**: o ecrã a que o toque pertence, a rotação, o deslocamento suave com o dedo, os gestos com três e quatro dedos '
        'e o teclado no ecrã.',
        '**Mesa digitalizadora** (separador Ecrã tátil): com um projetor ou um segundo monitor a caneta desenha num só ecrã, para que '
        'os círculos fiquem redondos.',
    ]),
    ('img', 'settings-touchpad', 'Rato e toque → Touchpad com tocar e arrastar.'),
    ('img', 'settings-touchscreen', 'Rato e toque → Ecrã tátil e mesa digitalizadora.'),
]),
('system', 'Utilizadores, idioma, acessibilidade e controlo parental', [
    ('h3', 'Utilizadores'),
    ('p', 'Acrescente e remova contas, mude nomes, palavras-passe e imagens, e escolha quem é administrador. Faça uma conta por '
          'professor (Administrador) e por aluno ou turma (Normal). Mantenha pelo menos duas contas de administrador na escola.'),
    ('img', 'settings-users', 'Utilizadores.'),
    ('h3', 'Idioma e hora'),
    ('p', '**Idioma e arranque**: a língua do Eduka-Desktop e dos outros programas e os programas que iniciam depois da entrada. '
          'A lista tem todos os idiomas instalados no computador, cada um com o seu próprio nome (também o tétum, quando o seu '
          'pacote de idioma do Debian estiver instalado). O Eduka-Desktop, o Eduka-Panel e o Eduka-Norra mudam logo; o '
          'Eduka-Settings oferece depois terminar a sessão, para que os outros programas também mudem. O ecrã de entrada não tem '
          'menu de idiomas: fala o idioma do computador. **Data e hora**: o fuso horário, a hora pela rede e o relógio.'),
    ('img', 'settings-language', 'Idioma e arranque: o idioma da sua conta.'),
    ('h3', 'Acessibilidade'),
    ('ul', [
        '**Visão**: contraste forte, texto grande, um ponteiro maior, menos movimento, a lupa e o teclado no ecrã.',
        '**Audição**: o estado da rede, do som e dos alertas como texto no Eduka-Panel, e som mono (os dois ouvidos e os dois altifalantes tocam tudo).',
        '**Leitor de ecrã**: o Orca lê o ecrã em voz alta; escolha e experimente a voz.',
    ]),
    ('img', 'settings-accessibility', 'Acessibilidade → Visão.'),
    ('h3', 'Controlo parental e privacidade'),
    ('p', 'O Controlo parental define um limite de tempo para este computador e o tempo permitido, com recomendações por idade '
          '(crianças pequenas, escola primária, adolescentes, uma aula de informática, trabalhos de casa). O Eduka-Panel mostra um '
          'lembrete amigável para descansar os olhos e mexer-se, também sem limite de tempo, e uma mensagem antes de o computador se '
          'desligar. As alterações pedem a palavra-passe de um administrador. **Privacidade** apaga os ficheiros recentes, as '
          'miniaturas e o lixo.'),
    ('img', 'settings-parental', 'Controlo parental.'),
    ('h3', 'Ecrã de entrada e impressão digital'),
    ('p', 'Utilizadores e entrada → **Ecrã de entrada**: o aspeto do ecrã de entrada SDDM e a entrada automática (pede sempre a '
          'palavra-passe de um administrador). **Impressão digital**: acrescente um dedo e depois ligue "Usar a impressão digital".'),
]),
('maintenance', 'Desempenho, manutenção, controladores e firmware', [
    ('ul', [
        '**Reconstruir a lista de aplicações**: depois de instalar ou remover programas.',
        '**Recarregar o Eduka-Desktop** e **Reiniciar o Eduka-Panel**: quando o menu ou o painel parecem errados ou deixam de responder.',
        '**Reparar o tema e a sessão do LXQt**: quando o LXQt pede um gestor de janelas ou o tema parece errado; as definições antigas ficam guardadas como cópia.',
        '**Controladores e firmware**: lista os dispositivos Wi-Fi, de rede, de som, gráficos e Bluetooth que ainda não têm '
        'controlador, com o pacote de firmware a instalar ("Instalar o firmware em falta…"). Reinicie o computador depois.',
        '**Repor as predefinições do Eduka-Desktop…**: o tema, a transparência, o tamanho, a disposição e o botão do menu voltam '
        'às predefinições Edukasaun; os favoritos, os programas fixados e o ecrã de entrada mantêm-se.',
    ]),
    ('img', 'settings-maintenance', 'Desempenho e manutenção → Manutenção.'),
    ('h3', 'Desempenho'),
    ('p', 'O Edukasaun Desktop Suite funciona em computadores de 2010 até hoje. **Desempenho** mostra o que este computador '
          'aguenta: com menos de 4 GB de memória, um só thread de CPU ou sem controlador gráfico é **Leve** — o ambiente de '
          'trabalho fica opaco e calmo, sem compositor nem animações, e funciona com fluidez com 2 GB. A partir de 4 GB com '
          'controlador gráfico é **Completo**: a transparência, o vidro e os efeitos são permitidos. "Automático" serve para a '
          'maioria dos computadores; uma escola pode escolher Leve ou Completo à mão.'),
    ('ul', [
        'A memória em uso e os programas que usam mais memória (**Fechar programa**).',
        '**Poupança de memória** e um aviso antes de a memória acabar.',
        'O **zram** (memória comprimida) e o **earlyoom** mantêm fluidos os computadores com 2 a 4 GB de memória.',
    ]),
    ('img', 'settings-memory', 'Desempenho e manutenção → Desempenho.'),
]),
('old-pc', 'Computadores antigos, Wayland e Compiz', [
    ('h3', 'Computadores antigos e lentos'),
    ('ul', [
        'O Desempenho mostra sozinho **Leve** em computadores com menos de 4 GB de memória: sem compositor, transparência nem animações.',
        'Escolha o **Eduka-Low-Theme** (Aparência → Tema): plano e opaco.',
        'Mantenha o **Openbox**, o gestor de janelas do Edukasaun Desktop Suite (Janelas e áreas de trabalho → Janelas), e o '
        'compositor em Automático.',
        'Ligue o zram e o earlyoom (Desempenho e manutenção → Desempenho); deixe o Som nítido desligado em computadores com 2 GB de memória.',
        'Grave o ecrã com "15 imagens por segundo" e "Ficheiro pequeno".',
    ]),
    ('h3', 'Wayland'),
    ('p', 'A sessão habitual na escola é X11. A sessão Wayland do LXQt é para testes: o Eduka-Desktop e o Eduka-Panel funcionam aí '
          'através do XWayland, e o Eduka-Settings também escreve as definições do touchpad, do rato, do teclado, do foco, do botão '
          'do meio e das áreas de trabalho no compositor Wayland (labwc ou KWin). Os cantos ativos e o Forçar fecho automático só '
          'funcionam em X11.'),
    ('h3', 'Compiz'),
    ('p', 'O Compiz acrescenta efeitos 3D (janelas ondulantes, o cubo, [[Super+W]] mostra todas as janelas lado a lado). É instalado à '
          'parte ("Instalar o Compiz (efeitos 3D)…" na página Janelas) e precisa de verdadeiros gráficos 3D. Se o Compiz não puder '
          'iniciar, o xfwm4 ou o Openbox assumem sozinhos, por isso as janelas têm sempre molduras.'),
]),
('help', 'Problemas e ajuda', [
    ('table', ['Problema', 'O que fazer'], [
        ['Sem som', 'Clique no altifalante do painel: diz porquê não há som. Som → escolha a saída certa e prima "Testar ambos"; Qualidade e correções → "Verificar o meu som".'],
        ['Som com estalidos', 'Qualidade e correções → "Memória de som maior" e "Manter a placa de som acordada", depois "Aplicar e reiniciar o som".'],
        ['O projetor não tem som', 'Escolha a saída HDMI ou o perfil HDMI da placa.'],
        ['O Wi-Fi não funciona', 'Clique no ícone de rede e na rede e escreva a palavra-passe. Nenhuma rede na lista: a janela diz porquê e oferece um botão (Ligar o Wi-Fi, Usar este adaptador, Controladores…); Manutenção → Controladores e firmware indica o firmware a instalar; depois reinicie.'],
        ['Um programa bloqueou', 'Espere, ou [[Ctrl+Alt+Esc]] → Forçar fecho.'],
        ['Remover um programa', 'Clique nele com o botão direito no Eduka-Desktop → Desinstalar…'],
        ['O menu ou o painel parecem errados', 'Manutenção → Recarregar o Eduka-Desktop / Reiniciar o Eduka-Panel.'],
        ['Está tudo pequeno ou grande demais', 'Ecrã → Escala (usada de imediato); letras mais pequenas: Tipos de letra → Fator de escala do texto.'],
        ['O menu, o painel ou o Centro de ações aparecem cortados depois de entrar', 'Atualize o Edukasaun Desktop Suite para 1.2.3: uma escala abaixo de 100 % volta a 100 % (saia e entre uma vez).'],
        ['O som está muito baixo', 'Eduka-Settings → Som → Volume máximo: até 150 % ou 200 %, depois suba o volume para lá da marca; para um programa baixo, o seu próprio volume em Programas.'],
        ['Faltam Documents, Music ou Pictures', 'Saia e entre: as pastas da sua conta são criadas de novo em cada entrada.'],
        ['O computador está lento', 'Desempenho: Leve, Eduka-Low-Theme, zram e earlyoom (capítulo "Computadores antigos").'],
        ['Esqueceu a palavra-passe', 'Um administrador muda-a em Utilizadores; com a entrada por impressão digital pode definir uma nova depois de entrar com o dedo.'],
    ]),
    ('p', 'Sobre o Edukasaun Desktop Suite (menu → Sobre, ou Manutenção → Sobre o Edukasaun Desktop Suite) mostra a versão, as '
          'novidades, os agradecimentos às pessoas e organizações que apoiaram o Edukasaun OS — WAWATA BIEN, Lda, Puru Timor, '
          'Likisahost e a Fundasaun Desenvolvimento Software Livre (FDSL) — e os créditos dos projetos que usa. Um clique num nome '
          'abre a sua página. Sítio web: www.edukasaunos.tl.'),
    ('img2', [('about', 'Sobre o Edukasaun Desktop Suite.'), ('about-thanks', 'Agradecimentos e créditos.')]),
]),
]
