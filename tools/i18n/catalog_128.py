# New texts of Edukasaun Desktop Suite 1.2.8 (notifications in Eduka-Panel or
# Eduka-Norra, Wi-Fi by its QR code in Eduka-Panel, translation by a
# translator, the AI chosen by the person, the calendar of the Action
# Center, the panel clock with seconds, the login screen without a language
# menu): English -> (Portuguese, Indonesian, Tetun).
# Texts that an older catalog has already are left out by build-catalogs.py.

ROWS_128 = [
# ---------------------------------------------------------------- Eduka-Panel: Wi-Fi and updates
('Scan a Wi-Fi QR code…', 'Ler o código QR de um Wi-Fi…', 'Pindai kode QR Wi-Fi…', 'Lee kódigu QR Wi-Fi nian…'),
('Scan its QR code instead', 'Ler antes o código QR', 'Pindai kode QR-nya saja', 'Uza nia kódigu QR'),
('Show the QR code of this Wi-Fi to the camera instead of typing the password',
 'Mostre o código QR deste Wi-Fi à câmara em vez de escrever a palavra-passe',
 'Tunjukkan kode QR Wi-Fi ini ke kamera alih-alih mengetik kata sandi',
 "Hatudu kódigu QR Wi-Fi ida-ne'e nian ba kámara duké hakerek liafuan-pase"),
('This code is for {name}, not for {wanted}. Connect to it anyway?',
 'Este código é de {name}, não de {wanted}. Ligar-se a ele mesmo assim?',
 'Kode ini untuk {name}, bukan untuk {wanted}. Tetap sambungkan?',
 "Kódigu ida-ne'e ba {name}, la'ós ba {wanted}. Liga ba nia nafatin?"),
('{n} updates are available', 'Há {n} atualizações disponíveis', 'Ada {n} pembaruan tersedia', 'Atualizasaun {n} disponivel'),
('1 update is available', 'Há 1 atualização disponível', 'Ada 1 pembaruan tersedia', 'Atualizasaun 1 disponivel'),
('Open Eduka Update System to install them.', 'Abra o Eduka Update System para as instalar.',
 'Buka Eduka Update System untuk memasangnya.', 'Loke Eduka Update System atu instala sira.'),
# ---------------------------------------------------------------- Eduka-Norra: AI chat
('Claude (Anthropic, internet)', 'Claude (Anthropic, internet)', 'Claude (Anthropic, internet)', 'Claude (Anthropic, internet)'),
('ChatGPT (OpenAI, internet)', 'ChatGPT (OpenAI, internet)', 'ChatGPT (OpenAI, internet)', 'ChatGPT (OpenAI, internet)'),
('Gemini (Google, internet)', 'Gemini (Google, internet)', 'Gemini (Google, internet)', 'Gemini (Google, internet)'),
('Microsoft Copilot (in the web browser)', 'Microsoft Copilot (no navegador)', 'Microsoft Copilot (di peramban)',
 'Microsoft Copilot (iha navegadór)'),
('DeepSeek (internet)', 'DeepSeek (internet)', 'DeepSeek (internet)', 'DeepSeek (internet)'),
('Grok (xAI, internet)', 'Grok (xAI, internet)', 'Grok (xAI, internet)', 'Grok (xAI, internet)'),
('The AI that answers (Eduka-Settings → Eduka-Norra → Features → AI)',
 'A IA que responde (Eduka-Settings → Eduka-Norra → Funções → IA)',
 'AI yang menjawab (Eduka-Settings → Eduka-Norra → Fitur → AI)',
 "IA ne'ebé hatán (Eduka-Settings → Eduka-Norra → Funsaun → IA)"),
('Microsoft Copilot answers only in the web browser; for answers here choose another AI (Eduka-Settings → Eduka-Norra → Features → AI).',
 'O Microsoft Copilot só responde no navegador; para ter respostas aqui escolha outra IA (Eduka-Settings → Eduka-Norra → Funções → IA).',
 'Microsoft Copilot hanya menjawab di peramban; untuk jawaban di sini pilih AI lain (Eduka-Settings → Eduka-Norra → Fitur → AI).',
 "Microsoft Copilot hatán de'it iha navegadór; atu hetan resposta iha ne'e hili IA seluk (Eduka-Settings → Eduka-Norra → Funsaun → IA)."),
('In the browser', 'No navegador', 'Di peramban', 'Iha navegadór'),
('{name} opens in the web browser; the question is also in the clipboard (Ctrl+V).',
 '{name} abre no navegador; a pergunta também está na área de transferência (Ctrl+V).',
 '{name} terbuka di peramban; pertanyaannya juga ada di papan klip (Ctrl+V).',
 '{name} loke iha navegadór; pergunta mós iha clipboard (Ctrl+V).'),
('Microsoft Copilot answers in the web browser (copilot.microsoft.com).',
 'O Microsoft Copilot responde no navegador (copilot.microsoft.com).',
 'Microsoft Copilot menjawab di peramban (copilot.microsoft.com).',
 'Microsoft Copilot hatán iha navegadór (copilot.microsoft.com).'),
('No key for {name}: the question opens in its chat page in the web browser. With a key (Eduka-Settings → Eduka-Norra → Features → AI) the answers come here.',
 'Sem chave para {name}: a pergunta abre na sua página de conversa no navegador. Com uma chave (Eduka-Settings → Eduka-Norra → Funções → IA) as respostas aparecem aqui.',
 'Tidak ada kunci untuk {name}: pertanyaan terbuka di halaman obrolannya di peramban. Dengan kunci (Eduka-Settings → Eduka-Norra → Fitur → AI) jawabannya muncul di sini.',
 "Laiha xave ba {name}: pergunta loke iha nia pájina konversa iha navegadór. Ho xave (Eduka-Settings → Eduka-Norra → Funsaun → IA) resposta sira mai iha ne'e."),
('server', 'servidor', 'server', 'servidór'),
# ---------------------------------------------------------------- Eduka-Norra: Translation
('Translator', 'Tradutor', 'Penerjemah', 'Tradutór'),
('DeepL (a key)', 'DeepL (com uma chave)', 'DeepL (dengan kunci)', 'DeepL (ho xave)'),
('LibreTranslate (a server of the school)', 'LibreTranslate (um servidor da escola)', 'LibreTranslate (server sekolah)',
 'LibreTranslate (servidór eskola nian)'),
('The text goes to {name}.', 'O texto vai para {name}.', 'Teks dikirim ke {name}.', 'Testu ba {name}.'),
('from {language}', 'de {language}', 'dari {language}', 'husi {language}'),
('{name}: {error}', '{name}: {error}', '{name}: {error}', '{name}: {error}'),
('No connection to {name}. Is the internet on?', 'Sem ligação a {name}. A internet está ligada?',
 'Tidak ada koneksi ke {name}. Apakah internet menyala?', 'Laiha ligasaun ba {name}. Internet moris ka lae?'),
('{name} is busy or asks for a pause. Try again in a minute, or "In the browser".',
 '{name} está ocupado ou pede uma pausa. Tente de novo dentro de um minuto, ou "No navegador".',
 '{name} sedang sibuk atau meminta jeda. Coba lagi dalam satu menit, atau "Di peramban".',
 '{name} okupadu ka husu pauza. Koko fali iha minutu ida nia laran, ka "Iha navegadór".'),
('{name} needs a key: Eduka-Settings → Eduka-Norra → Features → Translation.',
 '{name} precisa de uma chave: Eduka-Settings → Eduka-Norra → Funções → Tradução.',
 '{name} memerlukan kunci: Eduka-Settings → Eduka-Norra → Fitur → Terjemahan.',
 '{name} presiza xave: Eduka-Settings → Eduka-Norra → Funsaun → Tradusaun.'),
('{name} does not know this language. Google Translate knows Tetun.',
 '{name} não conhece este idioma. O Google Translate conhece o tétum.',
 '{name} tidak mengenal bahasa ini. Google Translate mengenal bahasa Tetun.',
 "{name} la koñese lian ida-ne'e. Google Translate koñese Tetun."),
('{name} did not answer as expected. Try "In the browser" or another translator.',
 '{name} não respondeu como esperado. Experimente "No navegador" ou outro tradutor.',
 '{name} tidak menjawab seperti yang diharapkan. Coba "Di peramban" atau penerjemah lain.',
 '{name} la hatán hanesan espera. Koko "Iha navegadór" ka tradutór seluk.'),
('Malay', 'Malaio', 'Melayu', 'Malaiu'),
('German', 'Alemão', 'Jerman', 'Alemaun'),
('Italian', 'Italiano', 'Italia', 'Italianu'),
('Dutch', 'Neerlandês', 'Belanda', 'Olandés'),
('Russian', 'Russo', 'Rusia', 'Rusu'),
('Hindi', 'Hindi', 'Hindi', 'Hindi'),
('Thai', 'Tailandês', 'Thai', 'Tailandés'),
('Vietnamese', 'Vietnamita', 'Vietnam', 'Vietnamita'),
('Filipino', 'Filipino', 'Filipina', 'Filipinu'),
('Chinese (simplified)', 'Chinês (simplificado)', 'Tionghoa (sederhana)', 'Xinés (simplifikadu)'),
('Chinese (traditional)', 'Chinês (tradicional)', 'Tionghoa (tradisional)', 'Xinés (tradisionál)'),
# ---------------------------------------------------------------- Eduka-Settings → Eduka-Norra → Features
('DeepSeek model', 'Modelo do DeepSeek', 'Model DeepSeek', 'Modelu DeepSeek'),
('Grok model', 'Modelo do Grok', 'Model Grok', 'Modelu Grok'),
('Microsoft Copilot has no key for programs: the question opens on copilot.microsoft.com in the web browser.',
 'O Microsoft Copilot não tem chave para programas: a pergunta abre em copilot.microsoft.com no navegador.',
 'Microsoft Copilot tidak punya kunci untuk program: pertanyaan dibuka di copilot.microsoft.com di peramban.',
 'Microsoft Copilot laiha xave ba programa: pergunta loke iha copilot.microsoft.com iha navegadór.'),
('Without a key, Claude, ChatGPT, Gemini, DeepSeek and Grok open their own chat page in the web browser with the question '
 '(sign in there when the page asks). With an API key of the school the answers come into Eduka-Norra: Claude '
 '(console.anthropic.com, Claude Opus 5.5 gives the best answers), ChatGPT (platform.openai.com), Gemini '
 '(aistudio.google.com), DeepSeek (platform.deepseek.com) and Grok (console.x.ai). Ollama, or a server that speaks the '
 'OpenAI API, runs models on this computer or a school server, without the internet. Only what is typed in the AI chat '
 'or to the Buddy is sent.',
 'Sem chave, o Claude, o ChatGPT, o Gemini, o DeepSeek e o Grok abrem a sua própria página de conversa no navegador com a '
 'pergunta (inicie sessão lá quando a página pedir). Com uma chave de API da escola as respostas chegam ao Eduka-Norra: '
 'Claude (console.anthropic.com, o Claude Opus 5.5 dá as melhores respostas), ChatGPT (platform.openai.com), Gemini '
 '(aistudio.google.com), DeepSeek (platform.deepseek.com) e Grok (console.x.ai). O Ollama, ou um servidor que fala a API '
 'da OpenAI, corre modelos neste computador ou num servidor da escola, sem internet. Só é enviado o que se escreve na '
 'conversa com IA ou ao Buddy.',
 'Tanpa kunci, Claude, ChatGPT, Gemini, DeepSeek, dan Grok membuka halaman obrolannya sendiri di peramban dengan '
 'pertanyaan tersebut (masuk di sana bila halaman memintanya). Dengan kunci API sekolah, jawabannya masuk ke Eduka-Norra: '
 'Claude (console.anthropic.com, Claude Opus 5.5 memberi jawaban terbaik), ChatGPT (platform.openai.com), Gemini '
 '(aistudio.google.com), DeepSeek (platform.deepseek.com), dan Grok (console.x.ai). Ollama, atau server yang memakai API '
 'OpenAI, menjalankan model di komputer ini atau server sekolah, tanpa internet. Hanya yang diketik di obrolan AI atau '
 'kepada Buddy yang dikirim.',
 "Laiha xave, Claude, ChatGPT, Gemini, DeepSeek no Grok loke sira-nia pájina konversa rasik iha navegadór ho pergunta "
 "(tama iha ne'ebá bainhira pájina husu). Ho xave API eskola nian resposta sira tama iha Eduka-Norra: Claude "
 "(console.anthropic.com, Claude Opus 5.5 fó resposta di'ak liu), ChatGPT (platform.openai.com), Gemini "
 "(aistudio.google.com), DeepSeek (platform.deepseek.com) no Grok (console.x.ai). Ollama, ka servidór ida ne'ebé koalia "
 "API OpenAI, halai modelu iha komputadór ida-ne'e ka iha servidór eskola nian, la ho internet. Haruka de'it saida mak "
 "hakerek iha konversa IA ka ba Buddy."),
('Google Translate key', 'Chave do Google Translate', 'Kunci Google Translate', 'Xave Google Translate'),
('Microsoft Translator key', 'Chave do Microsoft Translator', 'Kunci Microsoft Translator', 'Xave Microsoft Translator'),
('DeepL key', 'Chave do DeepL', 'Kunci DeepL', 'Xave DeepL'),
('LibreTranslate server', 'Servidor do LibreTranslate', 'Server LibreTranslate', 'Servidór LibreTranslate'),
('LibreTranslate key', 'Chave do LibreTranslate', 'Kunci LibreTranslate', 'Xave LibreTranslate'),
('(not needed) AIza…', '(não é precisa) AIza…', '(tidak wajib) AIza…', '(la presiza) AIza…'),
('(not needed) key:region', '(não é precisa) chave:região', '(tidak wajib) kunci:wilayah', '(la presiza) xave:rejiaun'),
('…:fx for the free plan', '…:fx no plano gratuito', '…:fx untuk paket gratis', '…:fx ba planu grátis'),
('The Translation tab of Eduka-Norra sends the text to the translator chosen there (Google Translate, Microsoft Bing '
 'Translator, DeepL or LibreTranslate), not to an AI. Google Translate and Bing work without a key; a key of the school '
 '(Google Cloud Translation, Microsoft Translator of Azure) is used when it is given. DeepL needs a key (deepl.com, the '
 'free plan too). LibreTranslate runs on a server of the school. Google Translate knows Tetun.',
 'O separador Tradução do Eduka-Norra envia o texto para o tradutor escolhido lá (Google Translate, Microsoft Bing '
 'Translator, DeepL ou LibreTranslate), não para uma IA. O Google Translate e o Bing funcionam sem chave; uma chave da '
 'escola (Google Cloud Translation, Microsoft Translator do Azure) é usada quando é dada. O DeepL precisa de uma chave '
 '(deepl.com, também o plano gratuito). O LibreTranslate corre num servidor da escola. O Google Translate conhece o tétum.',
 'Tab Terjemahan Eduka-Norra mengirim teks ke penerjemah yang dipilih di sana (Google Translate, Microsoft Bing '
 'Translator, DeepL, atau LibreTranslate), bukan ke AI. Google Translate dan Bing bekerja tanpa kunci; kunci sekolah '
 '(Google Cloud Translation, Microsoft Translator dari Azure) dipakai bila diberikan. DeepL memerlukan kunci (deepl.com, '
 'paket gratis juga). LibreTranslate berjalan di server sekolah. Google Translate mengenal bahasa Tetun.',
 "Tab Tradusaun Eduka-Norra nian haruka testu ba tradutór ne'ebé hili iha ne'ebá (Google Translate, Microsoft Bing "
 "Translator, DeepL ka LibreTranslate), la'ós ba IA. Google Translate no Bing servisu la ho xave; xave eskola nian "
 "(Google Cloud Translation, Microsoft Translator husi Azure) uza bainhira fó. DeepL presiza xave (deepl.com, planu "
 "grátis mós). LibreTranslate halai iha servidór eskola nian. Google Translate koñese Tetun."),
('Mon 30', 'Seg 30', 'Sen 30', 'Seg 30'),
# ---------------------------------------------------------------- About: new in 1.2.8
('Notifications in one place: in Eduka-Panel (the bell) while Eduka-Norra is off; when Eduka-Norra is on it takes over '
 'every notification (a red number on its Notifications tab) and the bell leaves the panel. The update notices of Eduka '
 'Update System come as notifications too; the Action Center shows none.',
 'As notificações num só lugar: no Eduka-Panel (o sino) enquanto o Eduka-Norra está desligado; com o Eduka-Norra ligado, '
 'ele recebe todas as notificações (um número vermelho no seu separador Notificações) e o sino sai do painel. Os avisos '
 'de atualização do Eduka Update System também chegam como notificações; o Centro de ações não mostra nenhuma.',
 'Notifikasi di satu tempat: di Eduka-Panel (lonceng) selama Eduka-Norra mati; saat Eduka-Norra menyala, ia mengambil '
 'alih semua notifikasi (angka merah di tab Notifikasinya) dan lonceng hilang dari panel. Pemberitahuan pembaruan dari '
 'Eduka Update System juga datang sebagai notifikasi; Pusat Aksi tidak menampilkan notifikasi.',
 "Notifikasaun iha fatin ida de'it: iha Eduka-Panel (sinu) bainhira Eduka-Norra mate; bainhira Eduka-Norra moris nia "
 "simu notifikasaun hotu (númeru mean ida iha nia tab Notifikasaun) no sinu sai husi panel. Avizu atualizasaun husi "
 "Eduka Update System mós mai hanesan notifikasaun; Sentru Asaun la hatudu notifikasaun ida."),
('Wi-Fi in Eduka-Panel: type the password, or choose "Scan its QR code instead": the camera starts, show it the QR code '
 'of the router or of a phone, and the computer connects at once.',
 'Wi-Fi no Eduka-Panel: escreva a palavra-passe, ou escolha "Ler antes o código QR": a câmara liga-se, mostre-lhe o '
 'código QR do router ou de um telemóvel, e o computador liga-se logo.',
 'Wi-Fi di Eduka-Panel: ketik kata sandi, atau pilih "Pindai kode QR-nya saja": kamera menyala, tunjukkan kode QR router '
 'atau ponsel, dan komputer langsung tersambung.',
 'Wi-Fi iha Eduka-Panel: hakerek liafuan-pase, ka hili "Uza nia kódigu QR": kámara moris, hatudu ba nia kódigu QR router '
 'nian ka telemóvel nian, no komputadór liga kedas.'),
('Eduka-Norra opens folders, files, links and programs again (a click on Home only closed it): Eduka finds the program '
 'itself when xdg-open does not work on LXQt.',
 'O Eduka-Norra volta a abrir pastas, ficheiros, ligações e programas (um clique em Pasta pessoal só o fechava): o Eduka '
 'encontra o programa sozinho quando o xdg-open não funciona no LXQt.',
 'Eduka-Norra kembali membuka folder, berkas, tautan, dan program (klik pada Folder rumah hanya menutupnya): Eduka '
 'mencari programnya sendiri bila xdg-open tidak bekerja di LXQt.',
 "Eduka-Norra loke fali pasta, arkivu, ligasaun no programa (klik iha Pasta uma taka de'it nia): Eduka buka rasik "
 "programa bainhira xdg-open la servisu iha LXQt."),
('Translation in Eduka-Norra by a translator, not an AI, chosen in the tab: Google Translate, Microsoft Bing Translator, '
 'DeepL or LibreTranslate of the school; "In the browser" opens the page of the translator.',
 'Tradução no Eduka-Norra por um tradutor, não por uma IA, escolhido no separador: Google Translate, Microsoft Bing '
 'Translator, DeepL ou o LibreTranslate da escola; "No navegador" abre a página do tradutor.',
 'Terjemahan di Eduka-Norra oleh penerjemah, bukan AI, yang dipilih di tab: Google Translate, Microsoft Bing Translator, '
 'DeepL, atau LibreTranslate sekolah; "Di peramban" membuka halaman penerjemah.',
 "Tradusaun iha Eduka-Norra husi tradutór, la'ós IA, ne'ebé hili iha tab: Google Translate, Microsoft Bing Translator, "
 "DeepL ka LibreTranslate eskola nian; \"Iha navegadór\" loke pájina tradutór nian."),
('The AI chat of Eduka-Norra: choose Claude, ChatGPT, Gemini, Microsoft Copilot, DeepSeek, Grok, a school server or '
 'Ollama. Without a key the question opens in the chat page of that AI in the web browser; with a key of the school the '
 'answer comes into Eduka-Norra.',
 'A conversa com IA do Eduka-Norra: escolha Claude, ChatGPT, Gemini, Microsoft Copilot, DeepSeek, Grok, um servidor da '
 'escola ou o Ollama. Sem chave a pergunta abre na página de conversa dessa IA no navegador; com uma chave da escola a '
 'resposta chega ao Eduka-Norra.',
 'Obrolan AI Eduka-Norra: pilih Claude, ChatGPT, Gemini, Microsoft Copilot, DeepSeek, Grok, server sekolah, atau Ollama. '
 'Tanpa kunci pertanyaan dibuka di halaman obrolan AI itu di peramban; dengan kunci sekolah jawabannya masuk ke '
 'Eduka-Norra.',
 "Konversa IA Eduka-Norra nian: hili Claude, ChatGPT, Gemini, Microsoft Copilot, DeepSeek, Grok, servidór eskola nian "
 "ka Ollama. La ho xave pergunta loke iha pájina konversa IA ne'e nian iha navegadór; ho xave eskola nian resposta "
 "tama iha Eduka-Norra."),
('Eduka-Norra starts with only the important tabs on (Dashboard, Calendar, Apps, Folders, Notes, Wi-Fi & Bluetooth, '
 'Music, Notifications, Control and Settings); switch on the others in Eduka-Settings → Eduka-Norra → Modules. The '
 'battery left Eduka-Norra: Eduka-Panel shows it.',
 'O Eduka-Norra começa só com os separadores importantes ligados (Painel geral, Calendário, Aplicações, Pastas, Notas, '
 'Wi-Fi e Bluetooth, Música, Notificações, Controlo e Definições); ligue os outros em Eduka-Settings → Eduka-Norra → '
 'Módulos. A bateria saiu do Eduka-Norra: o Eduka-Panel mostra-a.',
 'Eduka-Norra mulai hanya dengan tab penting yang menyala (Dasbor, Kalender, Aplikasi, Folder, Catatan, Wi-Fi & '
 'Bluetooth, Musik, Notifikasi, Kontrol, dan Pengaturan); nyalakan yang lain di Eduka-Settings → Eduka-Norra → Modul. '
 'Baterai keluar dari Eduka-Norra: Eduka-Panel menampilkannya.',
 "Eduka-Norra hahú ho de'it tab importante sira moris (Dashboard, Kalendáriu, Aplikasaun, Pasta sira, Nota, Wi-Fi no "
 "Bluetooth, Múzika, Notifikasaun, Kontrolu no Konfigurasaun); liga sira seluk iha Eduka-Settings → Eduka-Norra → "
 "Módulu. Bateria sai husi Eduka-Norra: Eduka-Panel mak hatudu."),
('The calendar of the Action Center marks holidays in red and remembrance days like Eduka-Norra, with their names and '
 'the next holiday.',
 'O calendário do Centro de ações marca os feriados a vermelho e os dias comemorativos como o Eduka-Norra, com os seus '
 'nomes e o próximo feriado.',
 'Kalender Pusat Aksi menandai hari libur dengan warna merah dan hari peringatan seperti Eduka-Norra, beserta namanya dan '
 'hari libur berikutnya.',
 'Kalendáriu Sentru Asaun nian marka feriadu ho kór mean no loron komemorativu hanesan Eduka-Norra, ho sira-nia naran '
 'no feriadu tuir mai.'),
('The clock of Eduka-Panel shows the seconds.', 'O relógio do Eduka-Panel mostra os segundos.',
 'Jam Eduka-Panel menampilkan detik.', 'Relójiu Eduka-Panel nian hatudu segundu.'),
('The login screen has no language menu any more: each account chooses its language in Eduka-Settings → Language & '
 'Startup. Tetun comes with its official Debian language package; Eduka keeps its own Tetun translation for it.',
 'O ecrã de entrada já não tem menu de idiomas: cada conta escolhe o seu idioma em Eduka-Settings → Idioma e arranque. O '
 'tétum chega com o seu pacote de idioma oficial do Debian; o Eduka mantém a sua própria tradução em tétum para ele.',
 'Layar masuk tidak lagi punya menu bahasa: setiap akun memilih bahasanya di Eduka-Settings → Bahasa & Mulai. Bahasa '
 'Tetun hadir lewat paket bahasa resmi Debian; Eduka tetap menyimpan terjemahan Tetun miliknya untuk itu.',
 "Ekran tama la iha ona menu lian: konta ida-idak hili nia lian iha Eduka-Settings → Lian no Hahú. Tetun mai ho nia "
 "pakote lian ofisiál Debian nian; Eduka rai nafatin nia tradusaun Tetun rasik ba ne'e."),
# ---------------------------------------------------------------- About: credits
('AI chat (with a key of the school, otherwise in the web browser)',
 'Conversa com IA (com uma chave da escola, senão no navegador)',
 'Obrolan AI (dengan kunci sekolah, jika tidak di peramban)',
 'Konversa IA (ho xave eskola nian, se lae iha navegadór)'),
('AI chat (with a key of the school; installed separately)',
 'Conversa com IA (com uma chave da escola; instalado à parte)',
 'Obrolan AI (dengan kunci sekolah; dipasang terpisah)',
 'Konversa IA (ho xave eskola nian; instala mesak)'),
('Web page', 'Página web', 'Halaman web', 'Pájina web'),
('AI chat in the web browser', 'Conversa com IA no navegador', 'Obrolan AI di peramban', 'Konversa IA iha navegadór'),
('Translation in Eduka-Norra', 'Tradução no Eduka-Norra', 'Terjemahan di Eduka-Norra', 'Tradusaun iha Eduka-Norra'),
('LibreTranslate contributors', 'Contribuidores do LibreTranslate', 'Kontributor LibreTranslate',
 'Kontribuidór LibreTranslate nian'),
('Translation on a server of the school', 'Tradução num servidor da escola', 'Terjemahan di server sekolah',
 'Tradusaun iha servidór eskola nian'),
('Opening files and links with xdg-open on LXQt', 'Abrir ficheiros e ligações com o xdg-open no LXQt',
 'Membuka berkas dan tautan dengan xdg-open di LXQt', 'Loke arkivu no ligasaun ho xdg-open iha LXQt'),
]
