# Matadalan ba utilizadór Edukasaun Desktop Suite: Tetun (Tetun Prasa, ortografia INL).
# Estrutura hanesan content_en.py; naran interface tuir tradusaun Tetun Eduka-Desktop nian
# (imajen sira hatudu interface iha lian inglés).
HTML_LANG = 'tet'
FILE_SUFFIX = 'Tetun'
TITLE = 'Edukasaun Desktop Suite — Matadalan ba Utilizadór'
SUBTITLE = 'Versaun {version} · Eduka-Desktop, Eduka-Panel, Eduka-Quick, Eduka-Norra no Eduka-Settings'
COVER_META = ('Desktop husi **Edukasaun OS**, halo ba eskola sira, iha sesaun LXQt Debian nian. '
              'Imajen sira: interface iha lian inglés, tema Eduka-Pastel, ekran 1366 × 768. Versaun {version}, Dezembru 2026.')
FOOTER = 'Edukasaun Desktop Suite — Matadalan ba Utilizadór (Tetun)'
TOC_INTRO = ('Parte hotu-hotu husi desktop: menu hahú, panel, Sentru Asaun, konfigurasaun, Merkadu, Photo, Gallery, Xanara, Taca no buat foun sira iha versaun 1.1.30, 1.2.1, 1.2.2, 1.2.3, 1.2.7, 1.2.8, 1.2.10 no 1.2.20. '
             'Imajen sira hatudu interface iha lian inglés; naran inglés hakerek iha parénteze.')
LABELS = {'contents': 'Konteúdu', 'tip': 'Sujestaun', 'note': 'Nota', 'warn': 'Importante'}

SECTIONS = [
('intro', 'Bemvindu ba Edukasaun Desktop', [
    ('p', '**Edukasaun Desktop Suite** mak desktop husi Edukasaun OS. Ami halo nia ba eskola sira: estudante, manorin no eskritóriu '
          'eskola nian simu desktop ida ne\'ebé klaru no amigavel, ne\'ebé la\'o di\'ak iha laptop foun no mós iha komputadór tuan. '
          'Nia la\'o iha sesaun **LXQt** Debian nian, tan ne\'e nia kmaan no lais; LXQt fó sesaun, jestór arkivu (PCManFM-Qt), '
          'terminál no ferramenta barak, no Eduka aumenta nia menu hahú, panel no konfigurasaun rasik.'),
    ('h3', 'Parte sira husi suite'),
    ('table', ['Parte', 'Saida mak nia halo'], [
        ['**Eduka-Desktop**', 'Menu hahú: programa hotu tuir kategoria, kaixa buka, favoritu no informasaun sistema.'],
        ['**Eduka-Panel**', 'Barra iha okos: butaun MENU, barra tarefa, área servisu, ikone estadu, notifikasaun no relójiu.'],
        ['**Sentru Asaun**', 'Loke husi relójiu: kalendáriu no ajenda, interruptór lais, volume, brillu no butaun sesaun.'],
        ['**Eduka-Quick**', 'Lansadór lais kabuar no transparente ba programa ne\'ebé ita uza barak liu ([[Super+Q]]).'],
        ['**Eduka-Norra**', 'Pílula ki\'ik ida iha ekran nia leten ho oras, múzika, notifikasaun ho kór, Wi-Fi no tab liu 30 '
                            '([[Super+Alt+N]]); naran Eduka-Notch molok versaun 1.2.7.'],
        ['**Eduka-Settings**', 'Fatin ida de\'it ba konfigurasaun hotu: aparénsia, panel, janela, rede, Bluetooth, enerjia, impresora, ekran, son, tekladu, mouse, utilizadór no seluk tan.'],
        ['**Merkadu**', 'Sentru software: buka, instala, atualiza no hasai programa (dezde 1.2.20, hamutuk ho Photo, Gallery, '
                        'Xanara no Taca).'],
    ]),
    ('img', 'desktop', 'Desktop hafoin tama: ikone sira iha karuk, Eduka-Panel iha okos.'),
    ('h3', 'Buat foun iha 1.2.20'),
    ('ul', [
        '**Merkadu, sentru software**: programa husi Debian, Flathub no Snap Store iha janela ida, atu buka, instala, '
        'atualiza no hasai; butaun foun **Software** iha Eduka-Desktop loke nia.',
        '**Photo, Gallery, Xanara no Taca**: programa ida atu haree no edita imajen, biblioteka foto, programa ida atu lee no '
        'edita PDF no jestór arkivu kompresadu. Hahú husi tama dahuluk, sira loke imajen, dokumentu PDF no arkivu '
        'kompremidu (ZIP, 7z, tar …).',
        'Programa lima ne\'e mai husi **SDE**, Selviana Desktop Environment. Uluk sira halai de\'it iha Debian testing; '
        'agora sira halo ona ba **Debian 13 (stable)**, baze Edukasaun OS nian.',
        '**Merkadu mós atualiza sistema**: **Update the System…** hatudu atualizasaun hotu Debian nian no saida mak sei muda '
        'molok instala.',
        '**Arkivu kompresadu (Archives)** mak liña foun iha Eduka-Settings → Programa padraun.',
        '**Fonte barak liu ba avizu no tempu**: rai-nakdoko mós husi **EMSC**, Sentru Sizmolójiku Europeu-Mediteraneu '
        '(rai-nakdoko ida ne\'ebé fonte barak relata, hatudu dala ida de\'it), no tempu husi **MET Norway** bainhira '
        'Open-Meteo la hatán.',
        '**Instalasaun foun iha Debian 13** la lori tan desktop KDE Plasma hamutuk ho ekran tama, no **VLC** toka vídeo kedas.',
        '**Barra tarefa fó naran loos ba janela hotu**: mensajen ida husi sesaun LXQt uluk mosu ho naran programa seluk.',
    ]),
    ('h3', 'Buat foun iha 1.2.10'),
    ('ul', [
        '**Favoritu ualu** (uluk lima) iha Eduka-Desktop, Eduka-Quick no iha Eduka-Norra nia dashboard; naran naruk remata '
        'ho "…".',
        '**Eduka-Norra**: dashboard hatudu loos Eduka-Desktop nia favoritu sira, tab **Aplikasaun** (Apps) de\'it programa '
        'sira ne\'ebé ita hili ba Eduka-Norra. **Oras husi fatin seluk** iha dashboard: Dili uluk, **+** aumenta fatin ida no '
        '**−** hasai ida.',
        '**La iha ona tab Konfigurasaun** (Settings) iha Eduka-Norra (roda loke Eduka-Settings; **Kontrolu** hela), no '
        '**Tempu** (Weather) moris fali husi hahú.',
        '**Notísia edukasaun** dala ida loron ida: inventór ida, deskoberta ida, klima, espasu, saúde ka loron mundiál ida, '
        'iha inglés, portugés, indonéziu no tetun, la ho internet (bele hamate).',
        '**Avizu besik no dook**: rai-nakdoko ki\'ik no avizu tsunami konta besik komputadór ida-ne\'e; rai-nakdoko boot no '
        'dezastre sira iha mundu tomak mai nu\'udar notísia ho kór azúl.',
        '**Liriku la\'o nafatin no tuir oras**, mós ho leitór ne\'ebé hatán tarde.',
        '**Eskala ekran to\'o programa hotu** (mós Firefox, Chromium no programa GTK), no **janela nia butaun** (minimiza, '
        'maximiza, taka) moos no sai boot tuir eskala.',
        '**Kódigu QR Wi-Fi**: kámara loke iha janela ki\'ik ida iha kantu, no taka nia nunka taka Eduka-Panel.',
        '**Kategoria sira ne\'ebé la iha programa subar** to\'o programa ida husi kategoria ne\'e instala, ho dalan saida '
        'de\'it.',
    ]),
    ('h3', 'Buat foun iha 1.2.8'),
    ('ul', [
        '**Notifikasaun iha fatin ida de\'it**: iha Eduka-Panel bainhira Eduka-Norra mate, iha Eduka-Norra bainhira nia moris '
        '(sinu sai husi panel no tab Notifikasaun hatudu númeru mean). Avizu atualizasaun mós mai hanesan notifikasaun.',
        '**Wi-Fi ho kámara iha Eduka-Panel**: hili **Uza nia kódigu QR**, hatudu Wi-Fi nia kódigu QR no komputadór liga.',
        '**Klik iha Eduka-Norra servisu fali**: pasta, file, ligasaun no programa loke.',
        '**Tradusaun husi tradutór**: Google Translate, Microsoft Bing Translator, DeepL ka LibreTranslate eskola nian.',
        '**Hili ita-nia IA**: Claude, ChatGPT, Gemini, Microsoft Copilot, DeepSeek, Grok, servidór eskola nian ka Ollama; la '
        'ho xave, IA ne\'e nia pájina konversa loke iha navegadór.',
        '**Tab importante sira de\'it iha hahú** iha Eduka-Norra; bateria mosu de\'it iha Eduka-Panel.',
        '**Kalendáriu Sentru Asaun nian** marka feriadu ho kór mean no loron komemorativu, hanesan Eduka-Norra.',
        '**Panel nia relójiu hatudu segundu.**',
        '**Ekran tama la iha ona menu lian**: hili ita-nia lian iha Eduka-Settings → Lian no Hahú.',
    ]),
    ('h3', 'Buat foun iha 1.2.7'),
    ('ul', [
        '**Eduka-Notch agora naran Eduka-Norra**: pílula hanesan iha ekran nia leten, ho naran foun; nia konfigurasaun no nota '
        'sira hela.',
        '**Tab sira ho orden foun**: Dashboard, Kalendáriu, Aplikasaun, Pasta sira, Nota, Wi-Fi no Bluetooth, Múzika no liriku … '
        'Kontrolu no Konfigurasaun. Sira ne\'ebé importante moris; sira seluk bele liga.',
        '**Aplikasaun no Pasta sira**: ita-nia programa sira (mós ho "Aumenta aplikasaun ba Eduka-Norra" iha Eduka-Desktop no '
        'jestór arkivu) no ita-nia pasta sira, ho klik ida.',
        '**Fiar**: relijiaun no fiar sanulu-resin-tolu atu hili (iha hahú la iha ida), ida-idak ho nia kalendáriu, oras '
        'orasaun, versíkulu loron nian, orasaun no hanoin-fali.',
        '**Notifikasaun ho nia programa nia kór** (WhatsApp, Gmail, Telegram …) ho nia butaun sira, nunka dala rua.',
        '**Koneksaun agora** (sinál, velosidade, liga ka limitadu) no **Wi-Fi ho kódigu QR**: lee nia, ka hatudu ba telemóvel.',
        '**Liriku husi NetEase Cloud Music** mós; kantiga ho títulu iha letra Ázia nian hetan ona.',
        '**Lian hotu ne\'ebé instaladu** iha Eduka-Settings, uza kedas.',
    ]),
    ('h3', 'Buat foun iha 1.2.3'),
    ('ul', [
        '**Desktop tomak hafoin tama**: eskala ekran ki\'ik liu 100 % fila fali ba 100 %. Eskala ne\'e koa menu hahú, panel no '
        'Sentru Asaun, mós hafoin sai no hili lian. Atu letra ki\'ik liu, uza Eduka-Settings → Fonte sira (Fonts).',
        '**Ita-nia pasta sira**: Documents, Downloads, Music, Pictures, Videos, Templates no Public iha ita-nia pasta uma, no jestór '
        'arkivu hatudu sira iha nia painel sorin.',
        '**Eduka-Notch nia kalendáriu la metan tan**: ohin iha marka kabuar, feriadu mean no loron ho eventu iha pontu ida.',
        '**Tempu no avizu ne\'ebé book iha Eduka-Notch**, hanesan iha Sentru Asaun; tab sira mosu neineik.',
        '**Bandeira no enderesu internet** iha Eduka-Notch: iha dashboard, iha pájina Wi-Fi no Bluetooth no iha nia menu.',
        '**Kantiga la\'o iha Eduka-Notch nia laran**: kantiga, ka nia liña liriku nian, la\'o iha notch taka nia laran, no '
        'bainhira buat ida la toka, notísia loron nian la\'o iha ne\'ebá.',
        '**Son makas liu**: to\'o 150 % (200 % se hili) iha fatin hotu ne\'ebé hadi\'a volume, no programa ida-idak ne\'ebé '
        'toka son iha nia volume rasik.',
        '**Liriku ho tempu loos**: liriku nia liña ida-idak mai bainhira kanta, mós hafoin pauza, no hetan kantiga barak liu.',
        '**Ikone panel bele lee** ho tema ikone hotu, no logo Edukasaun OS iha fastfetch no neofetch.',
    ]),
    ('h3', 'Buat foun iha 1.2.2'),
    ('ul', [
        '**Eduka-Panel bele subar**: **Hatudu nafatin** (Always show), **Subar nafatin** (Always hide) ka **Subar matenek** '
        '(Smart hide) iha Eduka-Settings → Eduka-Panel → Modu hatudu. Bainhira subar, programa sira uza ekran tomak; tau kursór '
        'iha ekran nia ninin no panel mosu fali.',
        '**Naroman servisu iha LXQt**: slider no xave naroman laptop nian muda ekran kedas no hatudu nia valór.',
        '**Eskala ekran kedas**: tamañu foun uza la presiza sai husi sesaun.',
        '**Liu suave**: panel simu klik kedas no Eduka-Desktop loke lalais, mós dala uluk.',
        '**Komputadór ida-ne\'e** iha Eduka-Settings nia pájina dahuluk: modelu, prosesadór, memória, armazenamentu, grafiku, ekran '
        'no bateria, ho **Kopia detalle**.',
        '**Eduka-Notch**: tuir tema la ho kaixa nakukun, bele haree liu, hela iha programa sira nia kotuk no mai oin iha ekran nia '
        'ninin leten, hatudu nasaun nia **bandeira**, **kumprimenta** iha dadeer, loraik, lokraik no kalan, no marka **feriadu '
        'nasionál** iha nia kalendáriu.',
        '**Múzika**: bele hili leitór múzika saida de\'it iha Eduka-Notch, no **liriku tuir kantiga**.',
        '**Avizu** ba rai-nakdoko, tsunami, anin-boot no tempu aat besik komputadór: iha Eduka-Notch, ka iha relójiu Sentru Asaun '
        'nian ho notifikasaun ida ne\'ebé hela nafatin.',
    ]),
    ('h3', 'Buat foun iha 1.2.1'),
    ('ul', [
        '**Wi-Fi no son la\'o kedas**: driver no firmware husi kartaun Wi-Fi, son, Bluetooth no gráfiku, PipeWire no '
        'NetworkManager mai hamutuk ho Edukasaun Desktop Suite.',
        '**Son**: volume mós la\'o ho PipeWire mesak; bainhira la iha son, janela son hatete tanba saida no '
        '**Haree ha\'u-nia son** buka kauza.',
        '**Wi-Fi**: liafuan-xave sala ka muda bele hakerek fali kedas; bainhira la iha rede ida mosu, hatudu kauza ho butaun ida '
        'ne\'ebé ajuda.',
        '**Janela mihis liu** iha Eduka-Panel, ho **−** no **+** iha volume no naroman nia sorin.',
        '**Eskala ekran**: mós 85 % no 95 %, no tamañu saida de\'it husi 75 to\'o 200 % ho **Tamañu tuir hakarak**.',
        '**Área servisu rua** atu hahú; klik liman-loos númeru sira atu aumenta tan.',
        '**Eduka-Notch hahú mate**: liga nia bainhira presiza ho **xave Moris/Mate** iha tab ida-idak nia leten iha '
        'Eduka-Settings → Eduka-Notch, ka ho nia butaun iha Sentru Asaun.',
        '**Eduka-Quick** servisu dezde tama dala uluk no iha sistema live: hanehan [[Super+Q]].',
        'Desktop hatudu **Pasta uma, Lixu no Komputadór**; Network la hatudu tan, no Komputadór no Lixu loke la ho erru '
        '"Operation not supported".',
        'Ferramenta LXQt sira no programa komputadór eskola nian (Firefox ESR, Thunderbird, LibreOffice, GIMP, Transmission, '
        'Audacious, GParted) mai hamutuk, no ida-idak bele desinstala fali.',
    ]),
    ('h3', 'Buat foun iha 1.1.30'),
    ('ul', [
        '**Tama kedas ba desktop**: Openbox, jestór janela Edukasaun Desktop Suite nian, mai hamutuk ho nia, hanesan jestór arkivu '
        'LXQt no ekran tama SDDM ho tema Edukasaun. Hafoin ekran tama no iha sistema live, desktop loke kedas; LXQt la husu tan '
        '"Welcome to LXQt – Please select your default Window Manager".',
    ]),
    ('h3', 'Buat foun iha 1.1.29'),
    ('ul', [
        "**Eduka-Notch**: pílula ki'ik ida iha ekran nia leten ho módulu 25: múzika no liriku, kalendáriu, tarefa, nota, kronómetru, saúde, koalia ho IA no tradusaun, file husi telemóvel no seluk tan.",
        'Iha Eduka-Notch nia sorin: **Buddy**, **Snap Zones** ba janela, teleprompter no hili kór.',
        "**Projetór, televizaun no monitór daruak**: bainhira liga kabu, hili Ekran ida-ne'e de'it, Duplika, Estende ka Ekran daruak de'it.",
        'Wallpaper, imajen ekran tama, logo menu hahú no imajen konta hela iha **/usr/share/EdukasaunOS**.',
        "Programa aprende ida-idak iha nivel klase ida de'it iha kategoria **Edukasaun**.",
        "La'o di'ak iha komputadór ho memória 2 GB; transparénsia no efeitu husi 4 GB.",
    ]),
    ('note', 'Imajen sira iha matadalan ne\'e hatudu interface iha lian inglés. Eduka-Desktop mós iha tradusaun ba Tetun, Portugés '
             'no Indonézia (Eduka-Settings → Lian no Oras).'),
]),
('login', 'Tama no sai', [
    ('p', 'Iha ekran tama, hili ita-nia konta (ka hakerek naran), hakerek liafuan-xave no hanehan [[Enter]]. Komputadór ne\'ebé iha '
          'leitór impresaun dijitál mós bele simu liman-fuan, se ita liga ida-ne\'e iha Eduka-Settings → Utilizadór no tama → Impresaun dijitál.'),
    ('p', 'Ekran tama oferese de\'it sesaun **Eduka-Desktop**; nia hahú LXQt ho Eduka-Panel no Eduka-Desktop. Bainhira konta foun tama '
          'dala uluk, nia prepara wallpaper, tema, tekladu no eskala ekran ne\'ebé rekomenda.'),
    ('img', 'login-screen', 'Ekran tama: tama, relójiu, ita-nia imajen ho data, sesaun no butaun enerjia; iha loos tekladu nia '
                            'lay-out no asesibilidade.'),
    ('p', 'Ekran tama koalia komputadór nia lian. Ita-nia lian rasik hili iha Eduka-Settings → **Lian no Hahú** no uza husi '
          'ita tama tuir mai (Eduka-Desktop, Eduka-Panel no Eduka-Norra muda kedas).'),
    ('h3', 'Ita-nia pasta sira'),
    ('p', 'Bainhira ita tama, ita-nia pasta uma hetan pasta **Desktop**, **Documents**, **Downloads**, **Music**, **Pictures**, '
          '**Videos**, **Templates** no **Public** se ida falta. Jestór arkivu hatudu Documents, Downloads, Music, Pictures no '
          'Videos iha **Bookmarks** iha nia painel sorin, no programa sira rai iha sira (browser iha Downloads, programa kámara '
          'iha Pictures). Pasta ida ne\'ebé ita muda ba fatin seluk hela iha fatin ne\'ebá.'),
    ('img', 'file-manager-folders', 'Pasta uma ho nia pasta sira; bookmark sira iha jestór arkivu nia painel sorin.'),
    ('h3', 'Ekran sai'),
    ('p', 'Hanehan [[Ctrl+Alt+Delete]], ka uza butaun sira iha okos Sentru Asaun nian, atu loke ekran sai. Klik ida halo kedas asaun: '
          '**Xave** (ita-nia programa sira kontinua loke no ita-nia liafuan-xave loke fali ekran), **Sai**, **Toba**, **Iberna** '
          '(bainhira komputadór bele), **Hahú fali** ka **Hamate**. [[Esc]] taka ekran la halo buat ida.'),
    ('img', 'leave', 'Ekran sai ho desktop kabuar iha kotuk.'),
    ('tip', 'Rai uluk ita-nia servisu antes sai, hahú fali ka hamate. [[Super+L]] taka ekran ho xave lalais bainhira ita husik komputadór.'),
]),
('menu', 'Eduka-Desktop: menu hahú', [
    ('p', 'Klik **MENU** iha panel nia rohan karuk, ka hanehan tekla [[Super]] (tekla ho logo Windows), atu loke Eduka-Desktop. Klik '
          'fali MENU, hanehan fali [[Super]] ka hanehan [[Esc]] atu taka. Menu mós loke ho klik ida de\'it bainhira Sentru Asaun ka '
          'janela ki\'ik seluk husi panel loke hela.'),
    ('img', 'menu', 'Eduka-Desktop ho kategoria Hotu (All) iha vista Grade, favoritu ualu iha loos no butaun Software iha '
                    'okos.'),
    ('h3', 'Kategoria sira'),
    ('p', 'Koluna iha karuk hatudu kategoria sira. **Edukasaun** halibur programa ba aprende, siénsia no jogu; sira seluk tuir grupu '
          'baibain: Asesóriu, Grafiku, Internet, Eskritóriu, Programasaun, Son no Vídeu, Ferramenta sistema, Asesu universál no '
          'Preferénsia. **Hotu** hatudu programa hotu. Kategoria ida ne\'ebé la iha programa (hanesan **Edukasaun** ka '
          'Programasaun iha komputadór foun) la mosu; nia mosu kedas bainhira programa ida husi nia instala, mós ho apt, file '
          '.deb ka Flatpak, no lakon fali ho nia programa ikus. Iha **Edukasaun**, programa sira tuir nivel klase '
          '(haree okos).'),
    ('h3', 'Buka'),
    ('p', 'Bainhira menu loke, hahú de\'it hakerek. Buka iha programa hotu, kategoria saida de\'it mak ita hili, no nia komprende naran, '
          'deskrisaun no liafuan-xave. [[Enter]] hahú rezultadu dahuluk. Buka mós hatudu **pájina sira '
          'Eduka-Settings nian** ne\'ebé hanesan: hakerek "sound", "mouse" ka "workspace" no loke kedas konfigurasaun.'),
    ('img', 'menu-search', 'Buka "sound": pájina sira Eduka-Settings nian ne\'ebé hanesan.'),
    ('h3', 'Nivel klase iha kategoria Edukasaun'),
    ('p', 'Programa aprende sira iha **Edukasaun** tuir nivel sistema eskola Timor-Leste nian (Lei de Bases da Educação, Lei '
          'n.º 14/2008). Nivel ida-idak iha nia títulu rasik ho númeru programa; programa ne\'ebé di\'ak ba nivel barak mosu iha '
          'nivel ida-idak.'),
    ('table', ['Nivel', 'Klase'], [
        ['Pré-eskolár', 'Edukasaun pré-eskolár, tinan 3 to 5'],
        ['Siklu 1', 'Ensinu báziku, ano 1 to 4'],
        ['Siklu 2', 'Ensinu báziku, ano 5 no 6'],
        ['Siklu 3', 'Ensinu báziku, ano 7 to 9'],
        ['Sekundáriu', 'Ensinu sekundáriu, ano 10 to 12'],
        ['Ensinu superiór', 'Ensinu superiór no mestre sira'],
        ['Idade hotu', 'Disionáriu, puzzle no programa ba ema hotu'],
    ]),
    ('img', 'menu-levels', 'Kategoria Edukasaun ho nivel klase sira.'),
    ('p', 'Butaun sira iha programa nia leten (**Nivel hotu**, **Pré-eskolár**, **Siklu 1** …) hatudu nivel ida de\'it. Programa '
          'ne\'ebé instala depois tuir rasik nivel husi nia deskrisaun. Atu muda programa ida nia nivel, klik liman-loos nia → '
          '**Nivel klase** no marka nivel sira; **Automátiku** fó fali hili ba Eduka-Desktop.'),
    ('img', 'menu-class-level', 'Klik liman-loos → Nivel klase (Class level).'),
    ('h3', 'Grade, Lista no favoritu'),
    ('ul', [
        '**Grade** hatudu kaixa boot; **Lista** hatudu naran ho deskrisaun badak (di\'ak ba leitór ekran no ekran ki\'ik).',
        'Koluna **Favoritu** iha loos rai to\'o programa ualu ne\'ebé ita uza barak liu. Klik liman-loos programa ida → '
        '**Aumenta ba Favoritu**. Naran naruk remata ho "…"; tau kursór iha nia leten atu lee naran tomak.',
        '**Informasaun sistema** hatudu versaun Edukasaun OS no desktop nian.',
        'Butaun sira iha okos loke Jestór arkivu, Terminál (programa ne\'ebé hili iha Eduka-Settings → Programa padraun), '
        '**Software** (Merkadu, atu instala programa; butaun mosu bainhira Merkadu instala ona), Eduka-Settings no Kona-ba.',
        'Iha ekran ki\'ik (luan menus 900 píxel) menu uza formatu ki\'ik liu no hatudu favoritu hanesan kategoria ida.',
    ]),
    ('h3', 'Menu klik liman-loos programa nian'),
    ('ul', [
        '**Loke** hahú programa; **Halai ho kartaun gráfiku dedikadu** mosu iha laptop ne\'ebé iha kartaun gráfiku rua.',
        '**Aumenta ba Favoritu**, **Aumenta ba desktop** (ikone ida iha desktop) no **Fiksa iha barra tarefa** (butaun ida iha panel).',
        '**Aumenta ba Eduka-Quick** tau programa iha lansadór lais kabuar.',
        '**Loke pasta ne\'ebé iha** hatudu fatin arkivu programa nian.',
        '**Nivel klase** (programa kategoria Edukasaun nian) hili nivel eskola ba programa.',
        '**Desinstala…** hasai programa husi komputadór (haree okos).',
    ]),
    ('h3', 'Desinstala programa ida'),
    ('p', 'Klik liman-loos programa ida → **Desinstala…**. Eduka-Desktop haree uluk saida mak sei hasai no hatudu nia; **Desinstala** '
          'husu liafuan-xave administradór no hasai programa. Ita-nia arkivu no konfigurasaun rasik sei hela. Programa Flatpak no '
          'Snap hasai ho dalan hanesan; atallu ne\'ebé ita halo rasik sai de\'it husi menu.'),
    ('img', 'uninstall', 'Desinstala: uluk hatudu saida mak sei hasai.', 'half'),
    ('note', 'Parte sistema nian labele hasai iha ne\'e: sesaun desktop, jestór janela, ekran tama, son, rede, driver, kernel no '
             'Edukasaun Desktop Suite rasik. Hasai programa hanesan editór testu ka toka múzika nunka hasai LXQt, entaun bele uza '
             'programa seluk (Eduka-Settings → Programa padraun).'),
]),
('software', 'Merkadu: instala no hasai programa', [
    ('p', '**Merkadu** mak sentru software Edukasaun OS nian. Nia buka, instala, atualiza no hasai programa. Loke nia ho '
          'butaun **Software** iha Eduka-Desktop nia okos, husi kategoria Ferramenta sistema, ka iha Eduka-Settings: hakerek '
          '"install" iha **Buka konfigurasaun ida**. Atu haree de\'it la presiza liafuan-xave; instala, atualiza no hasai '
          'husu liafuan-xave administradór.'),
    ('table', ['Fonte', 'Saida mak nia oferese'], [
        ['**Debian**', 'Programa no pakote sira Debian 13 nian. Debian kontrola sira, no sira atualiza hamutuk ho sistema.'],
        ['**Flathub** (Flatpak)', 'Programa ne\'ebé Debian la iha no versaun foun liu. Ida-idak halai iha sandbox (fatin '
                                  'taka). Flathub prepara ona bainhira Merkadu instala.'],
        ['**Snap Store**', 'Snap sira, hafoin **Enable Snap Support** iha pájina **Sources** (mate iha hahú).'],
    ]),
    ('img', 'merkadu', 'Merkadu: pájina Home ho destake sira no kategoria iha karuk.'),
    ('h3', 'Buka programa ida'),
    ('ul', [
        '**Home** hatudu destake, programa foun no atualiza ona, programa populár no kategoria sira.',
        '**Kategoria** sira iha karuk (Accessories, Education, Games, Office, Science & Engineering …) hatudu programa husi '
        'asuntu ida.',
        '**Search apps** iha leten (ka [[Ctrl+F]]) buka iha fonte hotu dala ida. Etiketa ki\'ik hatudu programa mai husi '
        'ne\'ebé: **Debian**, **Flatpak** ka **Snap**.',
    ]),
    ('h3', 'Instala programa ida'),
    ('p', 'Klik programa ida atu loke nia pájina: saida mak nia halo, imajen, versaun, tamañu no lisensa. Bainhira fonte barak '
          'iha nia, **Choose where to get it** hatudu sira, ezemplu **Debian package** no **Flatpak app**. Hili ida no klik '
          '**Install**. Merkadu husu liafuan-xave administradór no hatudu progresu; **Pause** no **Cancel** para nia. Programa '
          'foun mosu kedas iha Eduka-Desktop, iha nia kategoria.'),
    ('img', 'merkadu-app', 'Programa ida nia pájina: pakote Debian ka aplikasaun Flatpak.'),
    ('tip', 'Iha eskola, **pakote Debian** baibain mak hili di\'ak liu: download ki\'ik liu no nia atualiza hamutuk ho '
            'sistema. Hili aplikasaun Flatpak bainhira Debian la iha programa ne\'e ka presiza versaun foun liu.'),
    ('h3', 'Atualizasaun'),
    ('p', '**Updates** hatudu atualizasaun ba programa sira husi Flathub no Snap Store, ho **Update All**. Iha sira nia okos, '
          '**System Updates** konta atualizasaun Debian nian: **Update the System…** marka sira hotu no hatudu revizaun: '
          'saida mak atualiza, instala ka hasai, tamañu download no fatin iha disku. **Apply Changes** instala sira. '
          'Atualizasaun sistema nian dala barak hadi\'a problema seguransa, entaun instala sira beibeik.'),
    ('img', 'merkadu-updates', 'Updates: atualizasaun sistema nian ho Update the System….'),
    ('h3', 'Programa ne\'ebé instala ona no hasai sira'),
    ('ul', [
        '**Installed** hatudu programa ne\'ebé instala ona tuir kategoria no tuir fonte.',
        '**Remove** iha programa ida nia pájina hasai nia, hafoin pergunta ida. Klik liman-loos programa ida iha '
        'Eduka-Desktop → **Desinstala…** halo hanesan husi menu hahú.',
        '**History** hatudu saida mak instala, atualiza no hasai, loron ba loron.',
    ]),
    ('h3', 'Ba manorin no administradór'),
    ('ul', [
        '**All Software** hatudu pakote hotu Debian nian, mós biblioteka, fonte letra no driver, hanesan Synaptic: marka '
        'pakote atu instala, atualiza ka hasai, depois **Review and Apply…**.',
        '**Sources** hatudu Debian, Flathub no Snap nia estadu: **Set Up Flathub** bainhira Flathub falta, **Enable Snap '
        'Support** ba snap.',
        '**Storage** hatudu fatin ne\'ebé programa Flatpak no Snap uza; **Clean Up** hamamuk buat ne\'ebé la presiza ona.',
    ]),
    ('note', 'Merkadu nunka hasai buat ne\'ebé komputadór presiza atu hahú (pakote esensiál sira no kernel ne\'ebé halai '
             'hela), no hasai programa ida nunka hasai ita-nia arkivu rasik.'),
]),
('sde-apps', 'Photo, Gallery, Xanara no Taca', [
    ('p', 'Programa haat husi SDE, Selviana Desktop Environment, mai hamutuk ho Edukasaun Desktop Suite. Hahú husi tama '
          'dahuluk, klik dala rua iha imajen ida loke **Photo**, iha dokumentu PDF ida **Xanara** no iha arkivu kompresadu '
          'ida (ZIP, 7z, tar …) **Taca**. Eduka-Settings → Programa padraun bele hili programa seluk.'),
    ('img', 'sde-apps', 'Gallery, Photo, Xanara no Taca.'),
    ('table', ['Programa', 'Saida mak nia halo', 'Kategoria'], [
        ['**Photo**', 'Hatudu imajen ida ho nia detalle (tamañu, kámara, data) no imajen seluk husi pasta iha okos. Edita: '
                      'naroman no kór, filtru, ko\'a, dezeña, efeitu. Halo kolajen husi foto barak.', 'Grafiku'],
        ['**Gallery**', 'Hatudu foto sira husi pasta Pictures tuir fulan, ho favoritu, álbun, fatin no kaptura ekran. '
                        'Hatama husi kámara ka telemóvel, buka foto duplikadu, imprime no hatudu slideshow.', 'Grafiku'],
        ['**Xanara**', 'Lee no edita dokumentu PDF: marka no nota, edita testu no imajen, pájina, formuláriu, prense no '
                       'asina, proteje ho liafuan-xave, konverte, kompriime no rekoñese testu husi eskaneamentu.',
         'Eskritóriu'],
        ['**Taca**', 'Loke, halo no hasai arkivu kompresadu: **Add**, **Extract To**, **Test**, **Find**, **Wizard** no '
                     '**Repair** (rai buat ne\'ebé sei bele lee husi arkivu ida ne\'ebé aat).', 'Asesóriu'],
    ]),
    ('tip', 'Programa haat ne\'e tuir Eduka-Desktop nia tema: naroman ka nakukun no kór destake (Eduka-Settings → '
            'Aparénsia); ho tema Eduka-Low sira la uza animasaun no efeitu transparente, hanesan Eduka-Desktop.'),
    ('note', 'Programa SDE nian ko\'alia inglés de\'it agora; sira seidauk iha lian seluk.'),
]),
('panel', 'Eduka-Panel', [
    ('p', 'Eduka-Panel mak barra iha ekran nia okos. Husi karuk ba loos nia hatudu butaun MENU, programa ne\'ebé fiksa, janela ne\'ebé '
          'loke (barra tarefa), área servisu, ikone estadu no relójiu.'),
    ('h3', 'Barra tarefa'),
    ('p', 'Janela loke ida-idak iha butaun ida. Klik ida hatudu janela, klik daruak halo nia ki\'ik (minimiza). Ho área servisu barak, '
          'barra tarefa hatudu janela husi área servisu agora nian. Klik liman-loos butaun janela ida atu hetan buat barak liu:'),
    ('ul', [
        '**Ativa**, **Halo ki\'ik**, **Halo boot** ka **Restaura**, no **Taka**.',
        '**Aumenta ba Favoritu** no **Fiksa iha barra tarefa** (programa kontinua iha butaun bainhira taka).',
        '**Taka ho forsa**: taka kedas programa ida, mós bainhira nia la responde ona (haree kapítulu "Programa ne\'ebé para responde").',
    ]),
    ('img', 'task-menu', 'Menu klik liman-loos janela nian iha barra tarefa.', 'half'),
    ('h3', 'Área servisu'),
    ('p', 'Númeru **1 2** mak área servisu virtuál (rua atu hahú): desktop ketak ba knaar oioin, ezemplu lisaun ida iha área 1 no navegadór iha '
          'área 2. Klik númeru ida, rola iha númeru sira nia leten, ka hanehan [[Ctrl+Super+Left]] no [[Ctrl+Super+Right]]. Númeru '
          'área servisu hili iha Eduka-Settings → Janela no área servisu. Klik liman-loos númeru sira atu **aumenta**, **muda '
          'naran** ka **hasai** área servisu ida.'),
    ('img', 'workspace-menu', 'Klik liman-loos área servisu: aumenta, muda naran ka hasai.', 'half'),
    ('h3', 'Ikone estadu'),
    ('table', ['Ikone', 'Klik', 'Klik liman-loos ka seluk tan'], [
        ['Disku ne\'ebé hasai', 'Hatudu USB no kartaun; hasai sira ho seguru.', 'Loke disku iha jestór arkivu.'],
        ['Rede', 'Rede Wi-Fi no ligasaun ho kabu; liafuan-xave ka Wi-Fi nia kódigu QR.', 'Eduka-Settings → Wi-Fi no rede.'],
        ['Bluetooth', 'Liga ka hamate, liga ekipamentu ida (de\'it bainhira komputadór iha Bluetooth).', 'Eduka-Settings → Bluetooth; Haruka arkivu (ho Blueman).'],
        ['Son', 'Volume ho − no + (kór laranja liu 100 %), ekipamentu saída, volume programa ida-idak ne\'ebé toka son no interruptór Son moos; hatete tanba saida bainhira la iha son.', 'Rola atu muda volume.'],
        ['Bateria', 'Karga, tempu ne\'ebé hela no modu enerjia (laptop).', 'Eduka-Settings → Enerjia no bateria.'],
        ['Notifikasaun', 'Mensajen ikus sira; Keta disturba. Subar bainhira Eduka-Norra hatudu notifikasaun sira.', 'Konfigurasaun notifikasaun.'],
        ['Tekladu (US, PT …)', 'Muda tekladu nia lay-out.', 'Konfigurasaun tekladu.'],
        ['Relójiu', 'Oras ho segundu; loke Sentru Asaun.', 'Segundu moris ka mate, estilu no konfigurasaun relójiu.'],
    ]),
    ('img', 'sound-popup', 'Janela son: volume (laranja liu 100 %), saída, programa sira ne\'ebé toka son, Son moos no konfigurasaun son.', 'half'),
    ('tip', 'Bainhira ita grava ekran, butaun mean ki\'ik **REC** mosu iha panel; klik nia atu hapara.'),
    ('h3', 'Wi-Fi ho liafuan-xave ka kódigu QR'),
    ('p', 'Klik ikone rede no depois Wi-Fi ida. Rede ho liafuan-xave hatudu fatin ida atu hakerek: hakerek nia no hanehan '
          '**Liga** (Connect), ka klik **Uza nia kódigu QR** (Scan its QR code instead). Janela ki\'ik ida ho kámara nia '
          'imajen loke iha kantu okos loos, iha janela seluk nia leten; kaer router nia kódigu QR, poster ka telemóvel ne\'ebé '
          'fahe nia Wi-Fi iha kámara nia oin, no komputadór liga kedas. Eduka-Panel la\'o nafatin bainhira janela ne\'e taka. **Lee kódigu QR Wi-Fi '
          'nian…** iha lista nia okos halo hanesan ba rede saida de\'it. Bainhira kódigu ne\'e husi rede seluk duké ida ne\'ebé '
          'ita klik, Eduka-Panel husu uluk. (Bainhira Eduka-Norra hatudu Wi-Fi no Bluetooth, ikone rede iha Eduka-Norra.)'),
    ('img2', [('panel-wifi-qr', 'Eduka-Panel nia Wi-Fi: liafuan-xave ka kódigu QR ho kámara. Relójiu hatudu segundu.'),
              ('wifi-qr-camera', 'Janela kámara ki\'ik iha kantu: nia buka kódigu QR rasik.')]),
    ('h3', 'Panel nia fatin no aparénsia'),
    ('p', 'Klik liman-loos iha parte mamuk panel nian atu muda nia ba ekran nia sorin seluk, atu muda nia rohan (ovál, kabuar ka '
          'kuadradu) no atu loke konfigurasaun panel. Eduka-Panel hela iha nia fatin iha janela boot (maximiza) sira nia leten; '
          'de\'it programa iha ekran tomak (vídeo, jogu, aprezentasaun) mak taka nia.'),
    ('h3', 'Subar panel'),
    ('p', 'Eduka-Settings → Eduka-Panel → **Modu hatudu** (Display mode) iha hili tolu. **Hatudu nafatin** husik panel iha ekran. '
          '**Subar nafatin** fó ekran tomak ba programa sira: tau kursór iha ekran nia ninin ne\'ebé panel hela no nia mosu fali; '
          'nia lakon fali bainhira kursór sai. **Subar matenek** hatudu panel durante janela ida la taka nia fatin no subar nia '
          'bainhira janela ida taka.'),
    ('img', 'settings-panel-mode', 'Eduka-Settings → Eduka-Panel: Pozisaun no Modu hatudu.'),
]),
('action-center', 'Sentru Asaun', [
    ('p', 'Klik relójiu iha panel (ka hanehan [[Super+A]]) atu loke Sentru Asaun. Klik fali relójiu, hanehan [[Esc]] ka klik iha li\'ur '
          'atu taka.'),
    ('img', 'action-center', 'Sentru Asaun (Action Center).', 'half'),
    ('ul', [
        '**Kartaun relójiu**: oras, kumprimentu no data, ho tempu (klima) ohin nian. Klik nia ba globu mundu no zona oras; klik '
        'liman-loos ba estilu relójiu (dijitál, analójiku, ho segundu …).',
        '**Sinkroniza oras** (leten karuk): hadi\'a relójiu no zona oras husi internet.',
        '**Kaixa sira**: Rede, Bluetooth, Modu aviaun, Ekran (modu projetór), Keta disturba no Konfigurasaun. Klik liman-loos kaixa '
        'ida atu loke nia konfigurasaun.',
        '**Múzika no vídeo**: bainhira programa ida toka hela, molok, toka/pauza no tuir mai mosu iha leten.',
        '**Kalendáriu no ajenda**: hili loron ida no hanehan **+ Ajenda** atu hakerek nota ka lembrete ho oras. Feriadu '
        'nasionál ho kór mean no loron komemorativu iha marka, hanesan iha Eduka-Norra; ajenda hatete loron nia feriadu no '
        'feriadu tuir mai.',
        '**Volume no brillu** ho **−** no **+**; seta iha volume nia sorin hili ekipamentu saída.',
        '**Xave, Sai, Hahú fali, Hamate** iha okos.',
        '**Avizu**: rai-nakdoko, tsunami, siklone, inundasaun, vulkaun ka tempu aat besik komputadór mosu iha kartaun relójiu ho '
        'animasaun ne\'ebé mamuk-nakonu, nia fonte no nia oras; klik nia atu marka lee ona. Bainhira Eduka-Norra mate, notifikasaun '
        'ida hela to\'o ema lee no relójiu iha panel lakan-lakan.',
        'Kabun iha leten halo Sentru Asaun boot liu ka ki\'ik liu; seta iha leten loos liga modu kompaktu.',
        'Buat hotu tama la ho barra rola; iha ekran ki\'ik kartaun sira besik malu. Notifikasaun no avizu atualizasaun hein '
        'iha panel nia sinu kotuk, ka iha Eduka-Norra bainhira nia moris; Sentru Asaun la hatudu ida.',
    ]),
]),
('quick', 'Eduka-Quick', [
    ('p', 'Hanehan [[Super+Q]] atu loke Eduka-Quick iha fatin ne\'ebé pontiru mouse iha. Nia hatudu iha sírkulu ida programa ne\'ebé '
          'ita uza barak liu. Aponta ba pedasuk ida no klik, ka hanehan númeru ne\'ebé nia hatudu ([[1]] to [[9]]). Klik iha pedasuk '
          'ida de\'it (ka [[Enter]] ka númeru) mak loke programa: [[Esc]], [[Super+Q]] dala ida tan ka klik iha li\'ur ka iha klaran '
          'taka Eduka-Quick la loke buat ida.'),
    ('img', 'quick', 'Eduka-Quick, lansadór lais kabuar.', 'half'),
    ('ul', [
        'Pedasuk **Edukasaun** iha programa aprende hotu; bainhira programa barak, nia hatudu grupu ida ba nivel klase ida-idak.',
        'Hanehan butaun mouse iha klaran transparente no dada atu muda Eduka-Quick; dala seluk nia loke iha ne\'ebá.',
        'Klik liman-loos programa ida iha Eduka-Desktop → **Aumenta ba Eduka-Quick** atu aumenta nia.',
        'Eduka-Settings → Eduka-Quick hili númeru pedasuk (4 to 12), aparénsia no programa sira.',
    ]),
    ('img', 'quick-edukasaun', 'Pedasuk Edukasaun iha Eduka-Quick: programa aprende hotu.', 'third'),
]),
('notch', 'Eduka-Norra', [
    ('p', '**Eduka-Norra** (Notch Overlay for Responsive Regions & Activities; naran Eduka-Notch molok versaun 1.2.7) mak pílula '
          'ki\'ik iha ekran nia leten, iha klaran. Bainhira taka, nia hatudu oras iha karuk no data (ka tempu) iha loos, onda '
          'ki\'ik bainhira múzika toka, kantiga (ka nia liña liriku nian) ne\'ebé la\'o iha klaran no konta tun kronómetru '
          'ne\'ebé la\'o hela. Bainhira buat ida la toka, notísia loron nian la\'o iha ne\'ebá ida-idak: avizu, notifikasaun '
          'foun, eventu, servisu no feriadu tuir mai, tempu no kumprimentu. Tekla volume no mikrofone sai iha nia laran ba '
          'momentu ida.'),
    ('img', 'notch-closed', 'Eduka-Norra taka: kantiga la\'o iha pílula nia laran (leten) no, bainhira buat ida la toka, '
                            'tempu husi notísia loron nian (okos).'),
    ('p', 'Eduka-Norra hela **iha programa sira nia kotuk**: programa ida ne\'ebé loke, ka janela boot ida, taka nia. Tau kursór '
          'iha ninin leten, nia leten, no nia mai oin; notifikasaun ida mós lori nia ba oin ba momentu ida. Eduka-Settings → '
          'Eduka-Norra → **Programa** (Programs) bele husik nia iha oin nafatin. Nia tuir Eduka-Desktop nia tema no bele **haree '
          'liu** (Look → See-through).'),
    ('img', 'settings-notch-look', 'Eduka-Settings → Eduka-Norra → Aparénsia: Haree liu, animasaun, bandeira no enderesu internet.'),
    ('p', 'Tau kursór iha pílula, klik nia ka hanehan [[Super+Alt+N]] atu loke. Tab sira iha leten mak módulu; klik tab ida atu '
          'hatudu, no bainhira tab barak liu fatin, seta iha rohan rua muda liña tab nian. Pin husik nia loke, roda loke nia '
          'konfigurasaun, [[Esc]] ka klik iha fatin seluk taka nia. Klik liman-loos dala rua subar nia sai kaer-fatin ki\'ik; klik '
          'ida lori fali. Nia hakat ba sorin bainhira vídeo ka aprezentasaun nakonu ekran.'),
    ('img', 'notch-open', 'Eduka-Norra loke ho Dashboard: tempu ne\'ebé book iha relójiu nia kotuk (kalan ida ho fulan), '
                          'feriadu tuir mai, oras husi fatin seluk ho + no −, bandeira, botaun lalais no Eduka-Desktop nia '
                          'favoritu ualu.'),
    ('p', 'Iha **Dashboard** nia relójiu kotuk, tempu ohin nian book hanesan iha Sentru Asaun: loro ho nia raiu ne\'ebé dulas, '
          'fulan no fitun iha kalan, kalohan, udan, salju, mahu ka rai-lakan. Iha relójiu nia okos iha temperatura no, iha '
          'karuk, nasaun nia **bandeira** (Eduka-Settings → Eduka-Norra → Aparénsia → **Enderesu internet iha bandeira nia '
          'sorin** aumenta koneksaun nia enderesu internet). Iha data nia okos iha **oras husi fatin seluk**: Dili uluk; '
          '**+** aumenta fatin ida husi lista (hakerek parte ida husi nia naran; lista hatudu nia oras no diferensa ho iha '
          'ne\'e), **−** hasai ida (hili ida ne\'ebé), to\'o tolu. Sira uza liña rua; ho fatin tolu, liña ikus hatudu fatin rua '
          'seluk troka malu. **Favoritu** mak Eduka-Desktop nia favoritu sira, to\'o ualu, rua iha liña ida: **+** aumenta ida '
          'no klik liman-loos hasai nia, iha Eduka-Desktop mós.'),
    ('h3', 'Tab sira'),
    ('p', 'Tab sira mai tuir orden ida-ne\'e: **Dashboard**, **Kalendáriu**, **Aplikasaun** (Apps), **Pasta sira** (Folders), '
          '**Nota**, **Pomodoro no kronómetru**, **Prateleira** (Shelf & drop), **Wi-Fi no Bluetooth**, **Múzika no liriku** no '
          '**Fiar** (Faith), depois tab informasaun, IA no seluk tan nian, no iha rohan **Kontrolu**, ne\'ebé loke '
          'Eduka-Settings (roda iha rohan loos loke Eduka-Norra nia konfigurasaun; tab Konfigurasaun husi versaun uluk halo '
          'hanesan no la iha ona). Tab importante sira de\'it mak moris husi hahú: Dashboard, Kalendáriu, Aplikasaun, Pasta '
          'sira, Nota, Wi-Fi no Bluetooth, Múzika no liriku, Notifikasaun, Tempu no Kontrolu. Liga sira seluk iha '
          'Eduka-Settings → Eduka-Norra → **Módulu** bainhira presiza.'),
    ('img', 'settings-notch-modules', 'Eduka-Settings → Eduka-Norra → Módulu: tab sira ne\'ebé moris husi hahú (Tempu iha '
                                      'okos liu, iha Informasaun).'),
    ('table', ['Grupu', 'Tab'], [
        ['Prinsipál', '**Dashboard**, **Kalendáriu** (ajenda Sentru Asaun no kalendáriu eskola), **Aplikasaun**, **Pasta sira**, '
                      '**Nota** ho kartaun, **Pomodoro no kronómetru** (kronómetru klase, Pomodoro), **Prateleira** (soe file '
                      'ba notch; zip, foto, vídeo no PDF ki\'ik liu), **Wi-Fi no Bluetooth**, **Múzika no liriku**, '
                      '**Notifikasaun** no **Kontrolu**.'],
        ['Fiar', '**Fiar**: relijiaun sira ne\'ebé hili iha Eduka-Settings (iha hahú la iha ida).'],
        ['Informasaun', '**Sistema** (prosesadór, memória, diskú, rede), **Tempu** (oras tuir mai ka loron hitu), **Relójiu '
                        'mundu** ho planu enkontru, **Osan**, **Progresu loron** ho oras atu toba.'],
        ['IA no kódigu', '**Tradusaun** (Google Translate, Microsoft Bing Translator, DeepL ka LibreTranslate), **Koalia ho IA** '
                         '(Claude, ChatGPT, Gemini, Microsoft Copilot, DeepSeek, Grok, servidór API OpenAI ka Ollama), **Uzu IA** '
                         '(AI usage), **Claude Code**, **GitHub**.'],
        ['Seluk tan', '**Marka**, **Saúde** (bee, deskansa, matan, dada iis), **Simu husi telemóvel**, **Edukasaun** (programa '
                      'aprendizajen tuir nivel klase), **Tarefa**, **Teleprompter**, **Rádiu**, **Buddy**, **Tempu ekran**, '
                      '**Bainhira husik PC mesak**, **Testu husi ekran**.'],
    ]),
    ('img', 'notch-modules', 'Tab balun: Kalendáriu, Relójiu mundu (loro ka fulan: loron ka kalan iha ne\'ebá), Nota, Progresu '
                             'loron, Sistema no Tradusaun.'),
    ('tip', 'Tarefa komprende liafuan loroloron iha Inglés, Tetun, Portugés no Indonézia: "aban tuku 10", "Maths homework '
            'tomorrow 2pm", "besok jam 2 siang" ka "lee kada loron". Iha Nota, liña hanesan "pergunta :: resposta" sai kartaun. '
            'Nota ida-idak mak file ida rasik iha pasta .config/eduka-norra/notes iha ita-nia pasta uma.'),
    ('h3', 'Aplikasaun no Pasta sira'),
    ('p', '**Aplikasaun** (Apps) hatudu de\'it programa sira ne\'ebé ita hili ba Eduka-Norra (Eduka-Desktop nia favoritu '
          'sira iha Dashboard). **Aumenta aplikasaun ida** (Add an app) hili ida husi lista; iha Eduka-Desktop klik '
          'liman-loos iha programa ida, no iha jestór arkivu iha file programa (.desktop): **Aumenta aplikasaun ba '
          'Eduka-Norra**. Klik ida loke programa; klik liman-loos loke nia ka hasai nia husi Eduka-Norra. **Pasta sira** (Folders) loke pasta uma, '
          'Desktop, Documents, Downloads, Pictures, Music, Videos, Lixu no USB ne\'ebé tau hela, ida-idak ho klik ida, iha '
          'ita-nia jestór arkivu.'),
    ('img2', [('notch-apps', 'Aplikasaun: programa sira ne\'ebé hili ba Eduka-Norra; + Aumenta aplikasaun ida aumenta ida.'),
              ('notch-folders', 'Pasta sira: konta nia pasta sira no Lixu.')]),
    ('h3', 'Notifikasaun ho kór'),
    ('p', 'Bainhira Eduka-Norra moris ho nia tab **Notifikasaun**, notifikasaun hotu mosu iha nia laran, iha pílula nia okos, '
          'no nunka iha ekran nia kantu; sinu sai husi Eduka-Panel no tab Notifikasaun hatudu sira ne\'ebé seidauk lee ho '
          'númeru mean. Ida-idak iha nia programa nia kór hanesan liña ida ho naroman maman: WhatsApp verde, Gmail mean, Telegram azul, '
          'Slack beringela, Discord violeta, Signal no Outlook azul, kalendáriu laranja, relijiaun ida nia kór rasik no sistema '
          'sinzentu naroman. Mensajen nia butaun sira (**Responde**, **Marka lee ona** …) mós iha ne\'ebá. Klik ida loke programa '
          'ka lista notifikasaun; sira hotu hela iha tab Notifikasaun. Hamate Eduka-Norra (ka nia tab Notifikasaun) no '
          'notifikasaun sira fila fali ba Eduka-Panel. Eduka-Settings → Eduka-Norra → **Notifikasaun no tekla** hili tempu hira '
          'sira hela no hamate kór sira.'),
    ('img', 'notch-notifications', 'Notifikasaun tolu iha Eduka-Norra: WhatsApp ho nia butaun sira, Gmail no Telegram.', 'half'),
    ('h3', 'Wi-Fi, koneksaun no kódigu QR'),
    ('p', 'Tab **Wi-Fi no Bluetooth** hahú ho nasaun, sidade, enderesu internet no komputadór ida-ne\'e nia enderesu iha rede '
          'eskola nian; butaun kopia tau enderesu iha clipboard. Iha sira-nia okos iha koneksaun agora: sinál iha dBm no iha barra '
          '(−50 di\'ak tebes, −70 naton, okos −80 neineik), velosidade download no upload, no se komputadór **liga**, '
          '**limitadu** (rede ida la ho internet) ka **la liga**. Bainhira Eduka-Norra hatudu Wi-Fi no Bluetooth, Eduka-Panel la '
          'hatudu nia ikone rua rasik; Eduka-Settings → Eduka-Norra → Notifikasaun no tekla → **Wi-Fi no Bluetooth mós iha '
          'Eduka-Panel** husik sira iha ne\'ebá.'),
    ('img', 'notch-network', 'Wi-Fi no Bluetooth: bandeira, enderesu sira, sinál no velosidade, rede sira no Bluetooth.'),
    ('p', 'Butaun kámara loke janela kámara ki\'ik hanesan iha kantu no lee **kódigu QR Wi-Fi nian** (iha router, iha '
          'poster ka iha telemóvel ne\'ebé fahe nia Wi-Fi); bele mós '
          'loke imajen kódigu ida, no **Hakerek…** (Type it in…) simu ho liman naran, seguransa (WPA/WPA2, WPA3, WEP ka nakloke) '
          'no liafuan-xave, mós ba rede subar ida. Molok liga, ita hili se rai rede ne\'e ka lae. Butaun QR hatudu kódigu Wi-Fi '
          'ne\'ebé komputadór ida-ne\'e uza, no telemóvel ida tama ho nia kámara haree ba kódigu ne\'e. Butaun hanesan iha '
          'Eduka-Settings → Rede no Bluetooth → **Koneksaun** (Connection).'),
    ('img', 'wifi-qr', 'Fahe Wi-Fi ida-ne\'e ho telemóvel: rede nia kódigu QR.', 'half'),
    ('h3', 'Tempu, múzika, liriku, kumprimentu no feriadu'),
    ('p', '**Tempu** (moris husi hahú) hatudu oras tuir mai (lalehan, temperatura no posibilidade udan) ka, ho **Loron '
          'sira** (Days), to\'o loron '
          'hitu; iha kalan ne\'ebé moos fulan mosu. **Relójiu mundu** hatudu loro ka fulan ba fatin ida-idak: loron ka kalan iha '
          'ne\'ebá.'),
    ('img', 'notch-weather', 'Tempu: oras tuir mai ho posibilidade udan.'),
    ('p', '**Múzika no liriku** hatudu kantiga husi leitór saida de\'it (VLC, Rhythmbox, Audacious, Spotify, Firefox ka Chromium '
          'ho YouTube …); ho leitór rua, lista ida hili ida ne\'ebé butaun sira kontrola, no se la iha leitór, bele hahú leitór '
          'sira ne\'ebé instaladu husi iha ne\'e. Bainhira **Liriku sinkronizadu** moris (Eduka-Settings → Eduka-Norra → Features), '
          'liña sira tuir kantiga; **−0.5 s** no **+0.5 s** muda sira bainhira vídeo hahú ho introdusaun. Liriku mai husi servidór '
          'Lyrica eskola nian (nia enderesu iha Features), husi LRCLIB ka, bainhira sira la iha, husi **NetEase Cloud Music**, '
          'ne\'ebé hatene kantiga Ázia nian barak (Features bele hamate nia). Liña ida-idak mai bainhira kanta, mós hafoin pauza '
          'ka salta iha kantiga no ho leitór ne\'ebé hatán tarde ka la hatete sira to\'o ne\'ebé iha kantiga; iha pauza badak '
          'liña molok hela. Se la iha internet, ka servidór ida la hatán, buka fali liriku uitoan tan.'),
    ('img', 'notch-music', 'Múzika no liriku: leitór, kantiga no liña ne\'ebé kanta hela.'),
    ('p', 'Iha dadeer, loraik, lokraik no kalan Eduka-Norra **kumprimenta** ho data no tempu, iha Eduka-Desktop nia lian. Nia '
          '**kalendáriu** marka nasaun nia feriadu nasionál ho kór mean (Timor-Leste tama ona, nasaun seluk mai husi internet) '
          'no konta loron to\'o feriadu tuir mai. Ohin iha marka kabuar, loron ne\'ebé ita klik hetan sírkulu ida no loron ho '
          'eventu iha pontu ida; kalendáriu tuir Eduka-Norra nia aparénsia no haree liu.'),
    ('img', 'notch-calendar', 'Eduka-Norra nia kalendáriu ho feriadu Timor-Leste nian.'),
    ('p', '**Avizu** ba rai-nakdoko, tsunami, anin-boot no tempu aat besik komputadór mosu iha Eduka-Norra, ho sira-nia fonte no '
          'oras (liga ka hamate iha Eduka-Settings → Relójiu no tempu). Avizu nia notifikasaun iha onda iha nia imajen nia '
          'sorin; to\'o ita lee, notch taka nia ninin pulsa mean ka laranja ho **!**, no dashboard hatudu avizu iha relójiu nia '
          'kotuk. Klik iha nia marka katak lee ona.'),
    ('img', 'notch-alert', 'Avizu nia notifikasaun iha Eduka-Norra: rai-nakdoko ida km 60 husi ne\'e.', 'half'),
    ('img', 'notch-dashboard-alert', 'Avizu iha dashboard nia relójiu kotuk to\'o ita lee.'),
    ('p', 'Rai-nakdoko ki\'ik konta de\'it **besik komputadór ida-ne\'e** (buat ne\'ebé ema bele sente iha ne\'e) no avizu '
          'tsunami de\'it ba rejiaun ida-ne\'e. Rai-nakdoko ho magnitude 7 ka liu no dezastre boot liu iha **mundu tomak** '
          '(alerta mean GDACS nian: siklone, inundasaun, vulkaun, ahi-han-ai, tsunami) mai nu\'udar **notísia**: "Iha mundu: '
          '…", ho kór azúl kalma no **i** duké **!** mean ka laranja, dala ida ba eventu ida, nonok ho Keta disturba no '
          'bainhira programa ida nakonu ekran. Eduka-Settings → Eduka-Panel → Relójiu no tempu → **Mós rai-nakdoko boot no '
          'dezastre sira iha mundu tomak (nu\'udar notísia)** hamate notísia mundu; avizu besik fatin ida-ne\'e hela.'),
    ('img', 'notch-world', 'Notísia mundu iha Eduka-Norra: rai-nakdoko boot ida dook, ho kór azúl no i.', 'half'),
    ('img', 'settings-clock', 'Eduka-Settings → Eduka-Panel → Relójiu no tempu: tempu, avizu no notísia mundu.'),
    ('note', 'Dadus mai husi ne\'ebé: tempu husi **Open-Meteo** no, bainhira nia la hatán, husi **MET Norway**; rai-nakdoko '
             'husi **BMKG**, **USGS** no **EMSC** (rai-nakdoko ida ne\'ebé sira barak relata, hatudu dala ida de\'it); tsunami '
             'no dezastre seluk husi **GDACS**.'),
    ('h3', 'Notísia edukasaun'),
    ('p', 'Dala ida loron ida, minutu balun hafoin hahú no husi tuku 7, Eduka-Norra konta kona-ba **inventór** ida, '
          '**deskoberta** ka **invensaun** ida, **klima**, **espasu**, **saúde**, **edukasaun** ka **loron mundiál** ida '
          'UNESCO no Nasoins Unidas nian: iha notifikasaun ida ho liña tolu no loron tomak iha testu ne\'ebé la\'o iha notch '
          'taka. Notísia sira hakerek ona iha Eduka iha inglés, portugés, indonéziu no tetun, tan ne\'e la presiza internet no '
          'la haruka buat ida, no komputadór hotu iha klase ida hatudu buat hanesan iha loron hanesan. Nia hein bainhira '
          'programa ida nakonu ekran ka Keta disturba moris. Klik ida buka asuntu ne\'e iha Wikipédia iha desktop nia lian '
          '(portugés ba tetun). Eduka-Settings → Eduka-Norra → Funsaun → **Loron, nasaun no avizu** → **Notísia edukasaun '
          'dala ida loron ida** hamate nia.'),
    ('img', 'notch-edu', 'Notísia edukasaun: iha loron ida-ne\'e iha 1815 Ada Lovelace moris.', 'half'),
    ('h3', 'Fiar'),
    ('p', 'Iha hahú Eduka-Norra la hatudu relijiaun ida. Iha Eduka-Settings → Eduka-Norra → **Relijiaun** (Religion), marka ida '
          'ka barak: Katólika, Protestante, Islaun, Hindu, Budista, Judaika, Sikh, Bahá\'í, Jainista, Xintoizmu, Taoizmu, Kostume '
          'lokál (Adat) ka La iha relijiaun. Tab **Fiar** (Faith) iha depois butaun ida ba ida-idak, ho nia kór rasik, ho parte '
          'tolu:'),
    ('ul', [
        '**Kalendáriu no adorasaun loron nian**: data iha nia kalendáriu (Hijri, ebraiku, kalendáriu fulan Xina nian, tempu '
        'tinan litúrjiku nian, tinan Saka no Pawukon Bali nian …), loron santu tuir mai no oras loron nian: orasaun lima ho Imsak '
        'no direisaun qibla, Anjelus no misa, Puja Trisandhya, Shabbat no seluk tan. Loron ne\'ebé tuir haree fulan iha marka ≈: '
        'sira bele diferente loron ida husi data ne\'ebé anunsia.',
        '**Versíkulu loron nian** no **Orasaun sira**: husi tradusaun ne\'ebé livre atu uza, ka iha lian orijinál; ho internet '
        'mós iha desktop nia lian, husi servisu nakloke (bele hamate).',
        '**Loron santu sira**: festa no loron jejun tuir mai, ho loron hira mak sei falta.',
    ]),
    ('img2', [('notch-faith', 'Islaun: data Hijri, oras orasaun, qibla no Al-Fatiha.'),
              ('notch-faith-days', 'Katólika: Adventu, Anjelus no festa tuir mai.')]),
    ('p', 'Tab **Relijiaun** iha Eduka-Settings mós hili **Métodu kálkulu** ba oras orasaun (Kemenag, Indonézia nia métodu, ka '
          'seluk ualu), eskola Asar nian no korresaun kalendáriu Hijri, hanoin-fali minutu balun molok no iha oras (ho sinu ka '
          'ho ita-nia bolu ba orasaun rasik), ita-nia misa ka kultu nia oras, loron rasik no enderesu iCalendar husi ita-nia '
          'parókia, mesquita ka templu. Buat hotu kalkula iha komputadór, mós la ho internet.'),
    ('img', 'settings-notch-faith', 'Eduka-Settings → Eduka-Norra → Relijiaun ho Katólika no Islaun hili ona.'),
    ('h3', 'IA no kódigu'),
    ('p', '**Tradusaun** haruka testu ba tradutór ida, la\'ós ba IA: hili **Google Translate**, **Microsoft Bing Translator**, '
          '**DeepL** ka **LibreTranslate** (servidór eskola nian) iha tab nia leten no lian iha loos; [[Ctrl+Enter]] tradús. '
          '**Iha navegadór** (In the browser) loke tradutór nia pájina ho testu, no **Kopia** (Copy) foti tradusaun. Google '
          'Translate koñese Tetun; DeepL presiza xave eskola nian.'),
    ('img', 'notch-translate', 'Tradusaun ho Google Translate: husi Inglés ba Tetun.'),
    ('p', '**Koalia ho IA** hatán ho IA ne\'ebé hili iha tab nia okos: **Claude**, **ChatGPT**, **Gemini**, **Microsoft '
          'Copilot**, **DeepSeek**, **Grok**, **servidór** eskola nian ne\'ebé koalia API OpenAI, ka **Ollama** (la ho '
          'internet). La ho xave eskola nian, butaun hatete **Iha navegadór**: pergunta loke iha IA ne\'e nia pájina konversa '
          'iha navegadór (tama iha ne\'ebá) no mós tama iha clipboard. Microsoft Copilot loke iha ne\'ebá nafatin. Ho xave, '
          'resposta sira mai iha Eduka-Norra.'),
    ('img', 'notch-ai', 'Koalia ho IA: lista IA sira; la ho xave pergunta loke iha navegadór.'),
    ('p', '**Uzu IA** hatudu Claude Code no Codex uza hira iha '
          'oras ikus, ohin no semana ida-ne\'e, lee husi sira-nia file rasik iha komputadór ida-ne\'e. **Claude Code** hatudu '
          'nia pergunta, nia pedidu ba permisaun no servisu ne\'ebé remata hanesan notifikasaun hafoin **Liga Claude Code** iha '
          'tab ne\'e. **GitHub** hatudu pull request sira ne\'ebé hein ita-nia revizaun (ho token ida ba lee de\'it).'),
    ('h3', 'File husi telemóvel'),
    ('p', 'Iha **Simu husi telemóvel** hanehan **Simu**: kódigu QR no enderesu sai. Telemóvel iha Wi-Fi hanesan loke nia, hili '
          'foto, vídeo ka file (ka hakerek testu) no haruka; sira to\'o iha prateleira no iha Downloads → Eduka-Norra. Enderesu '
          'iha liafuan segredu ida, telemóvel iha rede eskola de\'it mak hetan resposta, no simu para mesak depois minutu 15 la uza.'),
    ('h3', 'Buddy no Snap Zones'),
    ('p', '**Buddy** mak busa, asu ka kuku ki\'ik iha notch nia sorin: nia matan tuir kursór, nia nakdoko tuir múzika no dukur '
          'bainhira husik komputadór mesak. Dada nia ba fatin saida de\'it; klik dala rua loke Eduka-Norra, klik liman-loos subar nia. '
          'Ho **Snap Zones** moris, dada janela ida husi nia títulu ba notch: metade, terseira parte, kuartu no ekran tomak sai; soe '
          'janela ba ida no nia hola fatin ne\'e.'),
    ('img', 'notch-snap', 'Snap Zones: janela ne\'ebé dada ba notch bá metade loos.'),
    ('h3', 'Eduka-Norra iha Sentru Asaun no iha Eduka-Settings'),
    ('p', 'Botaun ki\'ik iha botaun sinkroniza oras nia sorin, iha Sentru Asaun nia leten, hatudu ka subar Eduka-Norra; klik '
          'liman-loos iha nia loke nia konfigurasaun. **Eduka-Settings → Eduka-Norra** iha tab lima: **Eduka-Norra** (liga ka '
          'hamate, estilu, fatin, tamañu, loke no subar, notch taka, notifikasaun, kópia seguransa), **Módulu** (liga saida mak '
          'ita presiza), **Funsaun** (liriku, rádiu, kalendáriu, hanoin-fali, notísia edukasaun, relójiu mundu, osan, '
          'kronómetru, saúde, Ausénsia, '
          'koalia ho IA, tradusaun, file husi telemóvel, tempu), **Relijiaun** no **Buddy no seluk** (Buddy, Snap Zones no '
          'Dock).'),
    ('img2', [('action-center-notch', 'Botaun Eduka-Norra iha Sentru Asaun.'), ('settings-notch', 'Eduka-Settings → Eduka-Norra.')]),
    ('img', 'settings-notch-translate', 'Eduka-Settings → Eduka-Norra → Funsaun → Tradusaun: xave eskola nian (DeepL de\'it '
                                        'mak presiza ida) no servidór LibreTranslate.'),
    ('note', 'Estilu "Tema Eduka-Desktop nian" tuir desktop nia tema (naroman, nakukun, Liquid Glass, Transparan). Eduka-Norra '
             'hahú mate; xave Moris/Mate iha tab ida-idak nia leten iha Eduka-Settings → Eduka-Norra liga nia. Ideia mai husi '
             'Poni husi Alim AJ (poni.web.id).'),
    ('warn', 'Tradusaun no koalia ho IA haruka de\'it saida mak hakerek iha ne\'ebá, ba tradutór ka IA ne\'ebé ita hili. Xave '
             'eskola nian (Funsaun → Koalia ho IA no Tradusaun) rai iha file ne\'ebé ita-nia konta de\'it mak bele lee.'),
]),
('notifications', 'Notifikasaun', [
    ('p', 'Programa sira hatudu mensajen badak iha okos loos, iha relójiu nia leten. Sira lakon rasik hafoin segundu balun; ikone '
          'notifikasaun iha panel rai mensajen ikus sira. Klik nia atu lee fali ka atu hamoos. Bainhira Eduka-Norra moris, '
          'mensajen hotu mosu iha ne\'ebá, ho sira-nia programa nia kór, no sinu sai husi panel (haree Eduka-Norra); hamate '
          'Eduka-Norra no mensajen sira fila fali ba panel.'),
    ('p', 'Bainhira Eduka Update System hetan atualizasaun, notifikasaun ida hatete hira mak iha; **Loke** (Open) hahú Eduka '
          'Update System. Nia mai dala ida ba númeru atualizasaun foun ida-idak.'),
    ('img', 'recording-saved', 'Notifikasaun ida: gravasaun ekran rai ona.', 'half'),
    ('p', '**Keta disturba** (iha Sentru Asaun no lista notifikasaun) halo mensajen sira nonok; de\'it mensajen urjente mak sei mosu. '
          'Eduka-Settings → Eduka-Panel → Notifikasaun hili tempu hira mensajen hela no se rai sira.'),
]),
('settings', 'Eduka-Settings', [
    ('p', 'Eduka-Settings mak fatin ida de\'it ba konfigurasaun hotu Edukasaun Desktop Suite nian. Loke nia husi menu (butaun '
          '**Konfigurasaun**), ho [[Super+I]], ka ho klik liman-loos iha kaixa ida Sentru Asaun nian ka ikone estadu ida panel nian. '
          'Pájina dahuluk, **Konfigurasaun hotu**, hatudu konfigurasaun ida-idak hanesan kaixa ho deskrisaun badak; **Buka '
          'konfigurasaun ida** iha barra sorin nia leten buka iha sira hotu. Barra sorin iha grupu haat; pájina kona-ba asuntu '
          'hanesan fahe entrada ida ho tab iha leten.'),
    ('img', 'settings-overview', 'Konfigurasaun hotu (All Settings), pájina dahuluk Eduka-Settings nian.'),
    ('p', 'Iha **Konfigurasaun hotu** nia leten, **Komputadór ida-ne\'e** (This computer) hatudu marka no modelu, prosesadór, '
          'memória, armazenamentu, grafiku, ekran, bateria no sistema. **Kopia detalle** kopia sira, ba profesór ida, fatin '
          'hadi\'a ida ka fórum ida. Pájina ida bele halo scroll ho roda rato la troka kaixa hili ka slider ruma iha dalan; klik '
          'kontrolu ida uluk atu muda nia ho roda.'),
    ('p', 'Mudansa barak liu uza kedas. **Aplika** ([[Ctrl+S]]) aplika buat hotu no janela kontinua loke; **Rai no Taka** aplika no '
          'taka. Konfigurasaun ba komputadór tomak (konta seluk, ekran tama, Kontrolu Inan-Aman, impresaun dijitál) husu liafuan-xave '
          'administradór nian. **Fila Eduka-Desktop ba padraun…** (Dezempeñu no manutensaun → Manutensaun) fila fali '
          'konfigurasaun padraun Edukasaun nian ba Eduka-Desktop no Eduka-Panel; favoritu, programa fiksa no ekran tama la muda.'),
    ('table', ['Grupu', 'Pájina sira'], [
        ['PERSONALIZA', 'Aparénsia (Tema, Fonte sira, Efeitu) · Wallpaper no desktop (Wallpaper, Ikone desktop)'],
        ['EDUKA DESKTOP', 'Eduka-Desktop · Eduka-Quick · Eduka-Panel (Panel, Relójiu no tempu, Notifikasaun) · Janela no área '
                          'servisu (Janela sira, Área servisu no kantu, Kaptura no grava)'],
        ['REDE NO EKIPAMENTU', 'Rede no Bluetooth (Wi-Fi no rede, Bluetooth) · Ekran no enerjia (Ekran, Enerjia no bateria) · '
                               'Son (Son, Son moos, Kualidade no hadi\'a) · Tekladu (Tekladu, Atallu) · Mouse & Toke (Mouse, '
                               'Touchpad, Ekran toke) · Impresora'],
        ['SISTEMA', 'Utilizadór no tama (Utilizadór sira, Ekran Tama, Impresaun dijitál) · Lian no Oras · Programa padraun · '
                    'Asesibilidade · Kontrolu Inan-Aman (Kontrolu Inan-Aman, Privasidade) · Dezempeñu no manutensaun'],
    ]),
    ('p', 'Iha Konfigurasaun hotu nia rohan, **Ferramenta avansadu** hatudu ferramenta LXQt no Debian nian ne\'ebé instala ona '
          '(programa hahú, métodu hakerek, ligasaun rede, jestór Bluetooth, konfigura impresora, diskus, firewall, fonte software). '
          'Servisu loroloron la presiza sira, no sira subar husi menu.'),
]),
('network', 'Rede, Bluetooth, enerjia, impresora no programa padraun', [
    ('p', 'Pájina sira-ne\'e Eduka-Settings nian troka ferramenta ketak LXQt no GNOME nian, entaun konfigurasaun hotu iha fatin ida.'),
    ('h3', 'Wi-Fi no rede'),
    ('ul', [
        'Liña leten hatudu ligasaun, nia enderesu, interruptór Wi-Fi no **Modu aviaun**.',
        '**Rede Wi-Fi**: hili rede ida no hanehan **Liga**; rede ho xave husu nia liafuan-xave dala ida. **Buka fali** buka rede; '
        '**Rede subar…** liga ba rede ne\'ebé la hatudu nia naran.',
        'Liafuan-xave sala ka muda husu fali. Bainhira la iha rede ida, pájina hatete tanba saida (la iha adaptadór Wi-Fi, la iha '
        'driver ka firmware, mate, NetworkManager la uza) no fó butaun ida bainhira ajuda: **Liga Wi-Fi**, **Uza adaptadór '
        'ne\'e** ka **Driver…**. Janela rede iha Eduka-Panel halo hanesan.',
        '**Rede ne\'ebé rai ona**: liga automátiku ka lae, **Enderesu…** ba enderesu fiksu (ezemplu ba servidór eskola nian) no '
        '**Haluha**. Muda rede ne\'ebé rai ona bele husu liafuan-xave administradór.',
        '**Opsaun barak liu (VPN, proxy)…** loke ferramenta ligasaun rede bainhira nia instala ona.',
    ]),
    ('img', 'settings-network', 'Rede no Bluetooth → Wi-Fi no rede.'),
    ('h3', 'Koneksaun'),
    ('p', 'Tab **Koneksaun** (Connection) hatudu koneksaun agora: liga ba internet, liga la ho internet (limitadu) ka la liga, '
          'rede no nia sinál iha dBm no iha barra (−50 di\'ak tebes, −70 naton, okos −80 neineik), no velosidade download no '
          'upload. **Wi-Fi ho kódigu QR**: **Lee kódigu ida** ho kámara (ka loke imajen kódigu ida), **Hakerek…** ho liman, ka '
          '**Hatudu kódigu Wi-Fi ida-ne\'e** atu telemóvel ida bele tama. Ita hili se rai rede ne\'ebé lee ona. Lee kódigu presiza '
          'pakote zbar-tools; hakerek ho liman la presiza.'),
    ('img', 'settings-connection', 'Rede no Bluetooth → Koneksaun: sinál, velosidade no Wi-Fi ho kódigu QR.'),
    ('h3', 'Bluetooth'),
    ('p', 'Liga Bluetooth, tau ekipamentu iha modu emparella (haree nia manuál), hanehan **Buka ekipamentu**, hili nia no hanehan '
          '**Liga**. Auskultadór, altifalante, mouse, tekladu no telemóvel mosu hanesan liga ona, emparella ona ka hetan; **Hasai** '
          'haluha ekipamentu ida. Ekipamentu ne\'ebé hatudu kódigu atu hakerek presiza Jestór Bluetooth (Blueman).'),
    ('img', 'settings-bluetooth', 'Rede no Bluetooth → Bluetooth.'),
    ('h3', 'Enerjia no bateria'),
    ('ul', [
        'Iha laptop: karga, tempu ne\'ebé hela ka to\'o nakonu, no saúde bateria.',
        '**Modu enerjia**: Poupa enerjia (bateria naruk liu), Ekilíbriu ka Dezempeñu (bainhira power-profiles-daemon instala ona).',
        '**Bainhira komputadór la uza**: hamate ekran, xave, toba ka hamate hafoin minutu balun, liga ba eletrisidade no uza '
        'bateria; la\'ós bainhira vídeo ka aprezentasaun nakonu ekran.',
        '**Taka tampa** (laptop), **butaun enerjia** no **bateria besik mamuk**: saida mak komputadór halo.',
    ]),
    ('img', 'settings-power', 'Ekran no enerjia → Enerjia no bateria (komputadór meza la ho bateria).'),
    ('h3', 'Impresora'),
    ('p', 'Impresora rede no USB barak mosu rasik. Hili impresora ida atu halo nia padraun, imprime pájina teste ka kansela nia '
          'servisu imprime. **Aumenta impresora ida…** loke konfigurasaun impresora (ka pájina CUPS iha navegadór web).'),
    ('img', 'settings-printers', 'Impresora.'),
    ('h3', 'Programa padraun'),
    ('p', 'Hili programa ida-ne\'ebé loke pájina web, korreiu eletróniku, pasta, arkivu testu, imajen, vídeo, múzika, '
          'dokumentu PDF no arkivu kompresadu (ZIP, 7z, tar …), no terminál ida-ne\'ebé loke ho [[Ctrl+Alt+T]]. Bele hili '
          'programa saida de\'it ne\'ebé instala ona, entaun programa sira ne\'ebé mai ho LXQt bele hasai ka troka livremente; '
          'bainhira programa ne\'ebé hili ona desinstala, programa tuir mai ne\'ebé bele loke arkivu mak sei uza. Iha konta '
          'foun, Photo loke imajen, Xanara dokumentu PDF no Taca arkivu kompresadu, se seidauk hili programa seluk.'),
    ('img', 'settings-apps', 'Sistema → Programa padraun.'),
]),
('look', 'Aparénsia, wallpaper no fonte', [
    ('p', '**Aparénsia → Tema** hili tema ida husi tema hitu. Tema ida-idak fó estilu ba programa Qt no LXQt, kaixa diálogu, menu '
          'no janela nia rohan; programa GTK uza sira-nia aparénsia padraun naroman ka nakukun.'),
    ('table', ['Tema', 'Ba'], [
        ['**Eduka-Pastel** (padraun)', 'Azul mamar husi logo Edukasaun OS; naroman no amigavel ba eskola.'],
        ['Eduka-Default-Theme', 'Aparénsia kalma no klaru ho kór oioin.'],
        ['**Eduka-Low-Theme**', 'Komputadór tuan tebes ka neineik: la iha transparénsia, la iha efeitu, uza memória uitoan liu.'],
        ['Liquid Glass', 'Vidru mutin ho rohan naroman (presiza kompozitór no memória 4 GB).'],
        ['Edukasaun-Dark', 'Tema nakukun ba kalan ka sala ho projetór.'],
        ['Eduka-Transparan', 'Panel no menu transparente.'],
        ['Eduka-MultiColor', 'Kór ketak ba kategoria, kaixa no butaun panel ida-idak.'],
    ]),
    ('img', 'settings-appearance', 'Aparénsia → Tema.'),
    ('ul', [
        '**Kór prinsipál**: kór butaun, interruptór no destake sira nian.',
        '**Vidru kabuar**: blur iha Eduka-Panel, Eduka-Desktop no sira-nia janela ki\'ik nia kotuk (presiza gráfiku 3D; mate iha VirtualBox).',
        '**Desktop kabuar iha ekran sai nia kotuk**: la\'o iha komputadór hotu.',
        '**Fonte sira**: letra ba desktop, dokumentu no títulu janela, nia medida no suave.',
        '**Efeitu**: animasaun no kompozitór (Automátiku di\'ak ba komputadór barak liu).',
        '**Wallpaper no desktop**: imajen husi /usr/share/background/Edukasaun ka ita-nia rasik, slideshow, no ikone sira iha desktop.',
    ]),
    ('note', 'Imajen sistema nian iha /usr/share/EdukasaunOS: Backgrounds (wallpaper), SDDM Wallpaper (ekran tama), Eduka-Menu '
             '(butaun hahú no logo) no Avatar (imajen konta). Eduka-Settings hatudu pasta ida-idak iha nia pájina.'),
]),
('desktop-panel', 'Konfigurasaun Eduka-Desktop, Eduka-Quick no Eduka-Panel', [
    ('p', '**Eduka-Desktop**: medida menu nian, Grade ka Lista, kategoria ne\'ebé hatudu, kór kaixa sira no ajuda asesibilidade.'),
    ('img', 'settings-desktop', 'Eduka-Settings → Eduka-Desktop.'),
    ('p', '**Eduka-Panel → Panel**: panel nia aas no fatin, testu butaun MENU, programa ne\'ebé fiksa no barra tarefa. **Relójiu**: '
          'relójiu dijitál ka analójiku, segundu, data no tempu (klima). **Notifikasaun**: tempu hira mensajen hela, Keta disturba no istória.'),
    ('img', 'settings-panel', 'Eduka-Settings → Eduka-Panel → Panel.'),
]),
('windows', 'Janela, área servisu no kaptura ekran', [
    ('p', '**Janela no área servisu** iha tab tolu.'),
    ('h3', 'Janela sira'),
    ('ul', [
        '**Fokus**: "Klik janela ida atu servisu iha laran" (hanesan Windows), ka "janela iha pontiru okos simu tekladu" (fokus tuir '
        'mouse; janela la sa\'e ba oin).',
        '**Kola ho klik klaran**: hili testu, depois klik butaun klaran mouse nian (ka baku ho liman-fuan tolu) atu kola.',
        '**Istória clipboard**: [[Super+V]] hatudu testu sira ne\'ebé ita kopia. Nia hela de\'it iha memória, nunka iha disku; '
        'liafuan-xave ne\'ebé kopia husi jestór liafuan-xave la rai.',
        '**Programa ne\'ebé la responde**: oferese taka ho forsa programa ida ne\'ebé la responde minutu 1, 2 ka 5 ona.',
        '**Jestór janela**: Openbox (rekomenda, kmaan liu hotu), xfwm4 (ho nia kompozitór rasik), KWin, Marco ka Compiz (efeitu '
        '3D, instala ketak). Hili ne\'e uza '
        'husi tama tuir mai.',
    ]),
    ('img', 'settings-windows', 'Janela no área servisu → Janela.'),
    ('img', 'clipboard', 'Istória clipboard ([[Super+V]]): klik testu ida atu kopia fali.', 'half'),
    ('h3', 'Área servisu no kantu'),
    ('p', 'Hili númeru área servisu (1 to 8), se panel hatudu sira no se barra tarefa hatudu de\'it janela husi área servisu agora nian. '
          '**Kantu ativu**: dudu pontiru ba ekran nia kantu ida atu loke Eduka-Desktop, hatudu desktop, loke Sentru Asaun ka '
          'Eduka-Quick, muda área servisu, hatudu notifikasaun ka taka ekran ho xave. La akontese buat ida bainhira ita hanehan hela '
          'butaun mouse. Kantu ativu la\'o iha sesaun X11.'),
    ('img', 'settings-workspaces', 'Janela no área servisu → Área servisu no kantu.'),
    ('h3', 'Kaptura no grava'),
    ('ul', [
        '[[Print]]: ekran tomak · [[Alt+Print]]: janela ativa · [[Super+Shift+S]]: ekran nia parte ida · [[Super+Print]]: rai kedas '
        'iha Imajen/Screenshots.',
        '[[Super+Alt+R]] hahú **grava ekran** no hapara fali; butaun mean REC iha panel mós hapara.',
        'Grava son komputadór nian no, se ita hakarak, mikrofone. Vídeo sira mak arkivu MP4 iha Vídeo/Screen recordings; sira bele '
        'toka iha komputadór no telemóvel hotu.',
        '"Suave" (imajen 15, 25 ka 30 iha segundu ida) no "Medida" (arkivu ki\'ik to imajen di\'ak liu) di\'ak ba komputadór tuan no foun.',
    ]),
    ('img', 'recording', 'Bainhira grava hela: butaun mean REC ho tempu iha Eduka-Panel.'),
    ('img', 'settings-capture', 'Janela no área servisu → Kaptura no grava.'),
]),
('hang', 'Programa ne\'ebé para responde', [
    ('p', 'Dala ruma programa ida para: nia janela hela maibé nia la reaje ona. Eduka-Panel nota ida-ne\'e. Bainhira programa ida la '
          'responde minutu rua ona (ita bele muda tempu ne\'e), janela ki\'ik ida husu saida mak atu halo:'),
    ('img', 'hang-dialog', 'Programa ida la responde: Hein ka Taka ho forsa.', 'half'),
    ('ul', [
        '**Hein**: programa simu tempu tan; programa barak responde fali hafoin knaar naruk ida.',
        '**Taka ho forsa**: programa taka kedas. Servisu ne\'ebé seidauk rai iha programa ne\'e sei lakon.',
    ]),
    ('p', 'Ita mós bele taka rasik programa ne\'ebé para: hanehan [[Ctrl+Alt+Esc]] ba janela ativa, ka klik liman-loos nia butaun iha '
          'barra tarefa → **Taka ho forsa**. Eduka husu uluk. Programa ne\'ebé halo desktop la\'o (panel, jestór janela, ikone desktop) '
          'nunka taka.'),
    ('img', 'force-close', 'Taka ho forsa hafoin [[Ctrl+Alt+Esc]].', 'half'),
]),
('display', 'Ekran no gráfiku', [
    ('p', 'Pájina **Ekran** hatudu komputadór oinsá mak Eduka-Desktop hetan (laptop, komputadór meza, tablet ka másina virtuál) no '
          'ekran nia medida.'),
    ('ul', [
        '**Eskala**: 100, 110, 125, 150, 175 ka 200 %, ka **Tamañu tuir hakarak** ho pasu 5 % ho slider, **−** no **+** '
        '(ka roda rato hafoin klik slider): halo testu, ikone, panel no janela boot liu hamutuk. Eskala ne\'ebé '
        'rekomenda iha marka. Eskala foun uza kedas: Eduka-Panel, Eduka-Desktop, ikone desktop, janela sira nia barra títulu '
        'no butaun, no Eduka-Settings hahú fali ho nia; programa sira ne\'ebé loke hela mantein sira-nia tamañu to\'o sira hahú '
        'fali, no hafoin sai husi sesaun programa hotu tuir, mós Firefox, Chromium no programa GTK sira. Ki\'ik liu 100 % la '
        'oferese, tanba nia koa '
        'janela sira; atu letra ki\'ik liu, uza **Fonte sira → Fatór eskala testu** (Fonts → Text scaling factor).',
        '**Ekran, projetór no televizaun**: haree iha okos.',
        '**Gráfiku**: kartaun gráfiku sira no sira-nia driver, ho konsellu bainhira driver ka nia firmware falta. Iha laptop ho kartaun '
        'rua, jogu no programa ne\'ebé husu, hahú iha kartaun dedikadu; programa saida de\'it bele hahú iha ne\'ebá husi nia menu klik '
        'liman-loos iha Eduka-Desktop.',
    ]),
    ('img', 'settings-display-scale', 'Ekran → Eskala: 100 to\'o 200 %; klik iha tamañu ida uza nia kedas.'),
    ('img', 'window-buttons', 'Janela nia barra títulu iha 100 % (leten) no iha 150 % (okos): butaun minimiza, maximiza no '
                              'taka sai boot tuir eskala.'),
    ('h3', 'Projetór, televizaun no monitór daruak'),
    ('p', 'Bainhira liga projetór, televizaun ka monitór daruak, Eduka-Panel husu saida mak atu hatudu: **Ekran ida-ne\'e de\'it**, '
          '**Duplika** (imajen hanesan iha ekran rua, ba lisaun), **Estende** (desktop boot ida iha ekran rua) ka **Ekran daruak '
          'de\'it**. Klik hili ida ka hanehan nia númeru. [[Super+P]] no botaun **Ekran** iha Sentru Asaun loke hili hanesan iha '
          'tempu saida de\'it; hili ne\'e rai ba ekran ne\'e.'),
    ('img', 'screen-chooser', 'Ekran daruak liga ona: saida mak atu hatudu?'),
    ('p', 'Imajen foun hela de\'it bainhira ita hanehan **Rai** iha segundu 15 nia laran, nune\'e ekran ne\'ebé la bele hatudu nia '
          'nunka hela nakukun. Bainhira hasai kabu, desktop fila fali ba komputadór nia ekran rasik.'),
    ('p', '**Eduka-Settings → Ekran** hatudu ekran sira ne\'ebé liga ho kabu: **Deteta ekran**, hili haat, ekran daruak nia fatin, '
          'no ba ekran ida-idak rezolusaun, frekuénsia, rotasaun no ekran prinsipál (ekran Eduka-Panel nian). Ba son televizaun '
          'ka projetór nian, hili nia saída HDMI iha **Son**.'),
    ('img', 'settings-display', 'Eduka-Settings → Ekran ho laptop no projetór.'),
]),
('sound', 'Son', [
    ('p', 'Problema son baibain akontese iha komputadór Linux, tan ne\'e Eduka-Settings iha pájina **Son** kompletu ho tab tolu. Nia '
          'la\'o ho PipeWire no ho PulseAudio.'),
    ('h3', 'Son'),
    ('ul', [
        '**Altifalante no auskultadór**: hili saída (altifalante integradu, auskultadór, HDMI ba projetór ka televizaun, Bluetooth, '
        'USB) no nia konektór; hadi\'a volume; **Teste karuk**, **Teste rua** no **Teste loos** toka son badak ida iha sorin ida-idak.',
        '**Volume aas liu**: Normál (100 %), to\'o 125 %, to\'o 150 % (padraun, hanesan iha pavucontrol) ka to\'o 200 %. Liu '
        '100 % komputadór rasik mak halo son makas liu: marka iha slider mak 100 % no parte iha nia leten kór laranja. Panel, '
        'Sentru Asaun, Eduka-Norra no butaun volume mós sa\'e to\'o ne\'ebá.',
        '**Programa sira**: programa ida-idak ne\'ebé toka son agora, ho nia volume rasik (vídeo kmaan bele makas liu sira '
        'seluk), nonok no altifalante ne\'ebé nia toka ba.',
        '**Mikrofone**: ekipamentu entrada, nia konektór no nia nivel.',
        '**Kartaun son**: perfíl kartaun ida-idak nian. Perfíl ho HDMI haruka son ba projetór; ba auskultadór Bluetooth '
        '"High Fidelity Playback (A2DP)" mak di\'ak liu, "Headset" ba telefone ho mikrofone.',
    ]),
    ('img', 'settings-sound', 'Son: altifalante, volume aas liu no volume programa ida-idak nian.'),
    ('h3', 'Son moos'),
    ('p', '**EasyEffects** hadi\'a son programa hotu nian. Nia programa ketak: hanehan **Instala EasyEffects…** dala ida, depois hili son '
          'ida. Ba altifalante no auskultadór: Mate, **Lian moos** (lisaun, vídeo no telefone), Múzika, Volume hanesan, Altifalante '
          'laptop, Loudness, Auskultadór no Baixu (haat ikus mak prekonfigurasaun husi JackHack96). Ba mikrofone: **Mikrofone moos** '
          '(barullu kotuk menus ba aula online no gravasaun). Interruptór "Son moos" iha janela son panel nian liga ka hamate lalais.'),
    ('img', 'settings-clear-sound', 'Son moos ho EasyEffects.'),
    ('h3', 'Kualidade no hadi\'a'),
    ('ul', [
        '**Toka múzika ho nia taxa rasik** (44.1 ka 48 kHz) duké konverte.',
        '**Kartaun son hela moris**: segundu dahuluk la kotu no la iha kraak; projetór kontinua ho son.',
        '**Buffer son boot liu**: la iha kraak iha komputadór tuan ka okupadu (tardi uitoan).',
        '**Kualidade konversaun di\'ak liu** (uza prosesadór barak liu).',
        '**Aplika no hahú fali son** uza hili sira; **Fila konfigurasaun son ba padraun** hasai fali sira.',
        '**Haree ha\'u-nia son** buka problema baibain (son nonok, volume kmaan tebes, la iha ekipamentu, Bluetooth iha modu telefone, '
        'firmware falta) no oferese hadi\'a ho klik ida ba ida-idak.',
    ]),
    ('img', 'settings-sound-quality', 'Kualidade no hadi\'a ho rezultadu "Haree ha\'u-nia son".'),
    ('tip', 'Projetór la iha son? Hili saída HDMI iha tab Son, ka perfíl HDMI kartaun nian, no hanehan "Teste rua".'),
]),
('keyboard', 'Tekladu no atallu', [
    ('p', '**Tekladu**: lay-out sira (ezemplu US, Portugés, Indonézia), tekla ne\'ebé muda entre sira, repete tekla no Num Lock '
          '("Automátiku" liga nia iha komputadór meza no hamate iha laptop). Panel hatudu lay-out agora nian.'),
    ('img', 'settings-keyboard', 'Tekladu.'),
    ('p', '**Atallu** hatudu atallu hotu LXQt no Eduka nian hamutuk. Hasai marka iha liña ida atu husik nia tekla livre. Tekla ne\'ebé '
          'LXQt, ita ka jestór janela uza ona, nunka simu knaar daruak.'),
    ('table', ['Tekla', 'Saida mak sira halo'], [
        ['[[Super]]', 'Loke ka taka Eduka-Desktop'],
        ['[[Super+Q]]', 'Eduka-Quick'],
        ['[[Super+S]]', 'Buka programa no arkivu'],
        ['[[Super+R]] ka [[Alt+F2]]', 'Halai komandu ida'],
        ['[[Super+V]]', 'Istória clipboard'],
        ['[[Super+E]]', 'Jestór arkivu'],
        ['[[Super+I]]', 'Eduka-Settings'],
        ['[[Super+A]]', 'Sentru Asaun'],
        ['[[Super+N]]', 'Notifikasaun'],
        ['[[Super+D]]', 'Hatudu desktop (dala seluk: janela sira fila mai)'],
        ['[[Super+M]] / [[Super+Shift+M]]', 'Halo ki\'ik janela hotu / lori fali sira'],
        ['[[Super+Up]] / [[Super+Down]]', 'Halo boot / restaura janela'],
        ['[[Super+Left]] / [[Super+Right]]', 'Janela iha ekran nia metade karuk / loos'],
        ['[[Super+Shift+Left]] / [[Super+Shift+Right]]', 'Janela ba ekran iha karuk / loos'],
        ['[[Ctrl+Super+Left]] / [[Ctrl+Super+Right]]', 'Área servisu molok / tuir mai'],
        ['[[Alt+Tab]]', 'Muda entre janela sira'],
        ['[[Alt+F4]]', 'Taka janela'],
        ['[[Ctrl+Alt+Esc]]', 'Taka ho forsa programa janela ativa nian'],
        ['[[Ctrl+Shift+Esc]]', 'Jestór tarefa'],
        ['[[Ctrl+Alt+T]]', 'Terminál'],
        ['[[Super+L]]', 'Taka ekran ho xave'],
        ['[[Ctrl+Alt+Delete]]', 'Ekran sai: xave, sai, toba, hahú fali, hamate'],
        ['[[Print]] / [[Alt+Print]]', 'Kaptura ekran / janela'],
        ['[[Super+Shift+S]]', 'Kaptura área ida'],
        ['[[Super+Print]]', 'Kaptura rai kedas'],
        ['[[Super+Alt+R]]', 'Hahú ka hapara grava ekran'],
        ['[[Super+P]]', 'Ekran no projetór'],
        ['[[Super+.]]', 'Emoji no símbolu'],
        ['[[Super+Space]]', 'Lay-out tekladu tuir mai'],
        ['[[Super+U]]', 'Konfigurasaun asesibilidade'],
        ['[[Ctrl+Super+Enter]]', 'Leitór ekran liga ka hamate'],
        ['[[Ctrl+Super+O]]', 'Tekladu iha ekran liga ka hamate'],
        ['[[Super+=]]', 'Lupa'],
    ]),
    ('img', 'settings-shortcuts', 'Tekladu → Atallu.'),
]),
('mouse', 'Mouse, touchpad, ekran toke no kaneta', [
    ('ul', [
        '**Mouse**: lalais pontiru nian, butaun ba liman-karuk, lalais klik dala rua no roda.',
        '**Touchpad**: liga ka hamate, baku atu klik (liman-fuan ida karuk, liman-fuan rua loos), rola naturál, hamate bainhira '
        'hakerek, **baku no dada** (baku, tau fali liman-fuan no book) no **xave dada** (hasa\'e liman-fuan la soe saida mak ita '
        'dada; baku atu soe). Konfigurasaun ne\'ebé halo la ho touchpad rai ba bainhira hetan ida.',
        '**Ekran toke**: ekran ne\'ebé toke pertense ba, rotasaun, rola suave ho liman-fuan, jestu ho liman-fuan tolu no haat no '
        'tekladu iha ekran.',
        '**Tablet kaneta** (tab Ekran toke): ho projetór ka monitór daruak, kaneta dezeña iha ekran ida de\'it, nune\'e sírkulu '
        'kontinua kabuar.',
    ]),
    ('img', 'settings-touchpad', 'Mouse & Toke → Touchpad ho baku no dada.'),
    ('img', 'settings-touchscreen', 'Mouse & Toke → Ekran toke no tablet kaneta.'),
]),
('system', 'Utilizadór, lian, asesibilidade no Kontrolu Inan-Aman', [
    ('h3', 'Utilizadór sira'),
    ('p', 'Aumenta no hasai konta, muda naran, liafuan-xave no imajen, no hili sé mak administradór. Halo konta ida ba manorin ida-idak '
          '(Administradór) no ba estudante ka klase ida-idak (Normál). Iha eskola, rai bebeik konta administradór rua ka liu.'),
    ('img', 'settings-users', 'Utilizadór sira.'),
    ('h3', 'Lian no Oras'),
    ('p', '**Lian no Hahú**: lian Eduka-Desktop no programa seluk nian no programa ne\'ebé hahú hafoin tama. Lista iha lian '
          'hotu ne\'ebé instaladu iha komputadór, ida-idak ho nia naran rasik (Tetun mós, bainhira nia pakote lian Debian nian '
          'instaladu ona). Eduka-Desktop, Eduka-Panel no Eduka-Norra muda kedas; depois Eduka-Settings oferese sai husi sesaun, '
          'atu programa seluk mós tuir. Ekran tama la iha menu lian: nia koalia komputadór nia lian. **Data no Oras**: zona '
          'oras, oras husi rede no relójiu.'),
    ('img', 'settings-language', 'Lian no Hahú: ita-nia konta nia lian.'),
    ('h3', 'Asesibilidade'),
    ('ul', [
        '**Haree**: kontraste forte, testu boot, pontiru boot liu, movimentu menus, lupa no tekladu iha ekran.',
        '**Rona**: estadu rede, son no alerta hanesan testu iha Eduka-Panel, no son mono (tilun rua no altifalante rua toka buat hotu).',
        '**Leitór ekran**: Orca lee ekran ho lian maka\'as; hili no koko lian.',
    ]),
    ('img', 'settings-accessibility', 'Asesibilidade → Haree.'),
    ('h3', 'Kontrolu Inan-Aman no privasidade'),
    ('p', 'Kontrolu Inan-Aman hili limite tempu ba komputadór ida-ne\'e no tempu ne\'ebé permite, ho rekomendasaun tuir idade (labarik '
          'ki\'ik, eskola primária, joven sira, lisaun komputadór, TPC). Eduka-Panel hatudu lembrete amigavel atu deskansa matan no '
          'book-an, mós la ho limite tempu, no mensajen ida antes komputadór hamate. Mudansa husu liafuan-xave administradór nian. '
          '**Privasidade** hamoos arkivu foin loke, imajen ki\'ik (thumbnail) no lixu.'),
    ('img', 'settings-parental', 'Kontrolu Inan-Aman.'),
    ('h3', 'Ekran tama no impresaun dijitál'),
    ('p', 'Utilizadór no tama → **Ekran Tama**: aparénsia ekran tama SDDM nian no tama automátiku (sempre husu liafuan-xave '
          'administradór nian). **Impresaun dijitál**: aumenta liman-fuan ida, depois liga "Uza impresaun dijitál".'),
]),
('maintenance', 'Dezempeñu, manutensaun, driver no firmware', [
    ('ul', [
        '**Harii fali lista aplikasaun**: hafoin instala ka hasai programa.',
        '**Karrega fali Eduka-Desktop** no **Hahú fali Eduka-Panel**: bainhira menu ka panel la hanesan loos ka para responde.',
        '**Hadi\'a tema no sesaun LXQt**: bainhira LXQt husu jestór janela ka tema la hanesan loos; konfigurasaun tuan rai hanesan kópia.',
        '**Driver no firmware**: hatudu ekipamentu Wi-Fi, rede, son, gráfiku no Bluetooth ne\'ebé seidauk iha driver, ho pakote '
        'firmware atu instala ("Instala firmware ne\'ebé falta…"). Depois hahú fali komputadór.',
        '**Fila Eduka-Desktop ba padraun…**: tema, transparénsia, medida, lay-out no butaun menu fila ba padraun Edukasaun nian; '
        'favoritu, programa fiksa no ekran tama la muda.',
    ]),
    ('img', 'settings-maintenance', 'Dezempeñu no manutensaun → Manutensaun.'),
    ('h3', 'Dezempeñu'),
    ('p', 'Edukasaun Desktop Suite la\'o iha komputadór husi tinan 2010 to\'o ohin. **Dezempeñu** hatudu saida mak komputadór '
          'ida-ne\'e bele lori: ho memória menus 4 GB, thread CPU ida ka la iha driver gráfiku, nia **Kmaan** — desktop la '
          'transparente no hakmatek, la ho kompozitór no animasaun, no la\'o di\'ak ho 2 GB. Husi 4 GB ho driver gráfiku nia '
          '**Kompletu**: bele uza transparénsia, vidru no efeitu. "Automátiku" di\'ak ba komputadór barak liu; eskola ida bele '
          'hili rasik Kmaan ka Kompletu.'),
    ('ul', [
        'Memória ne\'ebé uza hela no programa ne\'ebé uza memória barak liu (**Taka programa**).',
        '**Poupa memória** no avizu antes memória nakonu.',
        '**zram** (memória kompresadu) no **earlyoom** halo komputadór ho memória 2 to 4 GB la\'o di\'ak.',
    ]),
    ('img', 'settings-memory', 'Dezempeñu no manutensaun → Dezempeñu.'),
]),
('old-pc', 'Komputadór tuan, Wayland no Compiz', [
    ('h3', 'Komputadór tuan no neineik'),
    ('ul', [
        'Dezempeñu hatudu rasik **Kmaan** iha komputadór ho memória menus 4 GB: la iha kompozitór, transparénsia no animasaun.',
        'Hili **Eduka-Low-Theme** (Aparénsia → Tema): rata no la transparente.',
        'Husik **Openbox**, jestór janela Edukasaun Desktop Suite nian (Janela no área servisu → Janela), no kompozitór iha Automátiku.',
        'Liga zram no earlyoom (Dezempeñu no manutensaun → Dezempeñu); husik Son moos mate iha komputadór ho memória 2 GB.',
        'Grava ekran ho "imajen 15 iha segundu ida" no "Arkivu ki\'ik".',
    ]),
    ('h3', 'Wayland'),
    ('p', 'Sesaun baibain iha eskola mak X11. Sesaun Wayland LXQt nian ba teste: Eduka-Desktop no Eduka-Panel la\'o iha ne\'ebá liuhosi '
          'XWayland, no Eduka-Settings mós hakerek konfigurasaun touchpad, mouse, tekladu, fokus, klik klaran no área servisu iha '
          'kompozitór Wayland (labwc ka KWin). Kantu ativu no Taka ho forsa automátiku la\'o de\'it iha X11.'),
    ('h3', 'Compiz'),
    ('p', 'Compiz aumenta efeitu 3D (janela nakdoko, kubu, [[Super+W]] hatudu janela hotu iha sorin-sorin). Nia instala ketak '
          '("Instala Compiz (efeitu 3D)…" iha pájina Janela) no presiza gráfiku 3D loloos. Se Compiz labele hahú, xfwm4 ka Openbox foti '
          'rasik nia fatin, nune\'e janela sira sempre iha rohan.'),
]),
('help', 'Problema no ajuda', [
    ('table', ['Problema', 'Saida mak atu halo'], [
        ['La iha son', 'Klik altifalante iha panel: nia hatete tanba saida la iha son. Son → hili saída ne\'ebé loos no hanehan "Teste rua"; Kualidade no hadi\'a → "Haree ha\'u-nia son".'],
        ['Son kraak', 'Kualidade no hadi\'a → "Buffer son boot liu" no "Kartaun son hela moris", depois "Aplika no hahú fali son".'],
        ['Projetór la iha son', 'Hili saída HDMI ka perfíl HDMI kartaun nian.'],
        ['Wi-Fi la la\'o', 'Klik ikone rede no rede, depois hakerek liafuan-xave. Se la iha rede: janela hatete tanba saida no fó butaun (Liga Wi-Fi, Uza adaptadór ne\'e, Driver…); Manutensaun → Driver no firmware hakerek firmware atu instala, depois hahú fali.'],
        ['Programa ida para', 'Hein, ka [[Ctrl+Alt+Esc]] → Taka ho forsa.'],
        ['Hasai programa ida', 'Klik liman-loos nia iha Eduka-Desktop → Desinstala…'],
        ['Menu ka panel la hanesan loos', 'Manutensaun → Karrega fali Eduka-Desktop / Hahú fali Eduka-Panel.'],
        ['Buat hotu ki\'ik liu ka boot liu', 'Ekran → Eskala (uza kedas); letra ki\'ik liu: Fonte sira → Fatór eskala testu.'],
        ['Menu, panel ka Sentru Asaun koa hafoin tama', 'Atualiza Edukasaun Desktop Suite ba 1.2.3: eskala ki\'ik liu 100 % fila fali ba 100 % (sai no tama dala ida).'],
        ['Son kmaan liu', 'Eduka-Settings → Son → Volume aas liu: to\'o 150 % ka 200 %, depois sa\'e volume liu marka; ba programa ida ne\'ebé kmaan, nia volume rasik iha Programa sira.'],
        ['Documents, Music ka Pictures la iha', 'Sai no tama: ita-nia konta nia pasta sira halo fali bainhira tama.'],
        ['Komputadór neineik', 'Dezempeñu: Kmaan, Eduka-Low-Theme, zram no earlyoom (kapítulu "Komputadór tuan").'],
        ['Haluha liafuan-xave', 'Administradór muda nia iha Utilizadór sira; ho tama impresaun dijitál ita bele tau liafuan-xave foun hafoin tama ho liman-fuan.'],
    ]),
    ('p', 'Kona-ba Edukasaun Desktop Suite (menu → Kona-ba, ka Manutensaun → Kona-ba Edukasaun Desktop Suite) hatudu versaun, '
          'buat foun, obrigadu ba ema no organizasaun sira ne\'ebé apoia Edukasaun OS — WAWATA BIEN, Lda, Puru Timor, Likisahost no '
          'Fundasaun Desenvolvimento Software Livre (FDSL) — no kréditu projetu sira ne\'ebé nia uza. Klik iha naran ida loke nia '
          'pájina. Sítiu web: www.edukasaunos.tl.'),
    ('img2', [('about', 'Kona-ba Edukasaun Desktop Suite.'), ('about-thanks', 'Obrigadu no kréditu.')]),
]),
]
