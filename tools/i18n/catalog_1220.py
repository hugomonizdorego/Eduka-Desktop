# New texts of Edukasaun Desktop Suite 1.2.20 (Merkadu and the other SDE
# applications, more live sources for earthquakes and weather): English ->
# (Portuguese, Indonesian, Tetun). Texts that an older catalog has already
# are left out by build-catalogs.py.

ROWS_1220 = [
# ---------------------------------------------------------------- Merkadu in Eduka-Desktop and Eduka-Settings
('Software', 'Software', 'Perangkat Lunak', 'Programa sira'),
('Merkadu: install and remove programs', 'Merkadu: instalar e remover programas', 'Merkadu: pasang dan hapus program',
 'Merkadu: instala no hasai programa sira'),
('Software (Merkadu)', 'Software (Merkadu)', 'Perangkat Lunak (Merkadu)', 'Programa sira (Merkadu)'),
('Install and remove programs', 'Instalar e remover programas', 'Pasang dan hapus program', 'Instala no hasai programa sira'),
('Archives', 'Ficheiros comprimidos', 'Arsip', 'Arkivu kompresadu'),
# ---------------------------------------------------------------- the sources of the weather and the warnings
('The town is found from the internet address with GeoJS and the forecast comes from Open-Meteo, or from MET Norway '
 'when Open-Meteo does not answer (both CC BY 4.0). When it is off, Eduka makes no weather requests.',
 'A localidade é obtida a partir do endereço de internet com o GeoJS e a previsão vem do Open-Meteo, ou do MET Norway '
 'quando o Open-Meteo não responde (ambos CC BY 4.0). Quando está desligado, o Eduka não faz pedidos de meteorologia.',
 'Kota ditentukan dari alamat internet dengan GeoJS dan prakiraan berasal dari Open-Meteo, atau dari MET Norway saat '
 'Open-Meteo tidak menjawab (keduanya CC BY 4.0). Jika dimatikan, Eduka tidak meminta data cuaca sama sekali.',
 "Sidade hetan husi enderesu internet ho GeoJS no previzaun mai husi Open-Meteo, ka husi MET Norway bainhira "
 "Open-Meteo la hatán (rua-rua CC BY 4.0). Bainhira mate, Eduka la husu dadus tempu."),
('Earthquakes from USGS, EMSC and BMKG, disasters from GDACS and heavy weather from Open-Meteo or MET Norway: small '
 'earthquakes and tsunami warnings near this place, the big ones of the whole world as news. They show in Eduka-Norra, '
 'or, with Eduka-Norra off, on the clock of the Action Center and as a notification that stays until it is read.',
 'Sismos do USGS, do EMSC e do BMKG, desastres do GDACS e mau tempo do Open-Meteo ou do MET Norway: sismos pequenos e '
 'avisos de tsunami perto deste lugar, os grandes do mundo inteiro como notícias. Aparecem no Eduka-Norra ou, com o '
 'Eduka-Norra desligado, no relógio do Centro de ações e numa notificação que fica até ser lida.',
 'Gempa dari USGS, EMSC, dan BMKG, bencana dari GDACS, dan cuaca buruk dari Open-Meteo atau MET Norway: gempa kecil '
 'dan peringatan tsunami di dekat tempat ini, yang besar dari seluruh dunia sebagai berita. Semuanya tampil di '
 'Eduka-Norra, atau, saat Eduka-Norra mati, di jam Pusat Aksi dan sebagai notifikasi yang tetap ada sampai dibaca.',
 "Rai-nakdoko husi USGS, EMSC no BMKG, dezastre husi GDACS no tempu aat husi Open-Meteo ka MET Norway: rai-nakdoko "
 "ki'ik no avizu tsunami besik fatin ida-ne'e, sira ne'ebé boot husi mundu tomak nu'udar notísia. Sira mosu iha "
 "Eduka-Norra, ka, bainhira Eduka-Norra mate, iha Sentru Asaun nia relójiu no iha notifikasaun ida ne'ebé hela to'o "
 "ema lee."),
# ---------------------------------------------------------------- About: what is new in 1.2.20
('Merkadu, the software center of SDE, comes with Edukasaun Desktop Suite: Software in Eduka-Desktop finds, installs '
 'and removes programs from Debian, Flathub and Snap.',
 'O Merkadu, a loja de software do SDE, vem com o Edukasaun Desktop Suite: Software no Eduka-Desktop procura, instala '
 'e remove programas do Debian, do Flathub e do Snap.',
 'Merkadu, pusat perangkat lunak SDE, hadir bersama Edukasaun Desktop Suite: Perangkat Lunak di Eduka-Desktop mencari, '
 'memasang, dan menghapus program dari Debian, Flathub, dan Snap.',
 "Merkadu, sentru programa SDE nian, mai hamutuk ho Edukasaun Desktop Suite: Programa sira iha Eduka-Desktop buka, "
 "instala no hasai programa husi Debian, Flathub no Snap."),
('Photo, Gallery, Xanara (PDF documents) and Taca (archives) of SDE are Edukasaun OS programs too, built for Debian '
 '13, in the light or dark look of the Eduka theme; a new account opens pictures, PDF documents and archives with them.',
 'O Photo, a Gallery, o Xanara (documentos PDF) e o Taca (ficheiros comprimidos) do SDE também são programas do '
 'Edukasaun OS, feitos para o Debian 13, com o aspeto claro ou escuro do tema Eduka; uma conta nova abre com eles '
 'imagens, documentos PDF e ficheiros comprimidos.',
 'Photo, Gallery, Xanara (dokumen PDF), dan Taca (arsip) dari SDE juga menjadi program Edukasaun OS, dibuat untuk '
 'Debian 13, dengan tampilan terang atau gelap sesuai tema Eduka; akun baru membuka gambar, dokumen PDF, dan arsip '
 'dengan program ini.',
 "Photo, Gallery, Xanara (dokumentu PDF) no Taca (arkivu kompresadu) husi SDE mós sai programa Edukasaun OS nian, "
 "halo ba Debian 13, ho aparénsia naroman ka nakukun tuir tema Eduka; konta foun loke imajen, dokumentu PDF no "
 "arkivu kompresadu ho sira."),
('Xanara keeps the password of a protected PDF that is edited (with qpdf of Debian 13 it came out without its '
 'protection).',
 'O Xanara mantém a palavra-passe de um PDF protegido que é editado (com o qpdf do Debian 13 ficava sem a proteção).',
 'Xanara mempertahankan kata sandi PDF terlindungi yang disunting (dengan qpdf Debian 13 proteksinya hilang).',
 "Xanara mantein liafuan-xave husi PDF ne'ebé proteje bainhira edita (ho qpdf Debian 13 nian, protesaun lakon)."),
('Earthquakes from EMSC too, and the weather from MET Norway when Open-Meteo does not answer; an earthquake that a '
 'second source reports later is not announced again.',
 'Sismos também do EMSC, e a meteorologia do MET Norway quando o Open-Meteo não responde; um sismo que uma segunda '
 'fonte comunica mais tarde não é anunciado outra vez.',
 'Gempa juga dari EMSC, dan cuaca dari MET Norway saat Open-Meteo tidak menjawab; gempa yang dilaporkan sumber kedua '
 'belakangan tidak diumumkan lagi.',
 "Rai-nakdoko mós husi EMSC, no tempu husi MET Norway bainhira Open-Meteo la hatán; rai-nakdoko ne'ebé fonte daruak "
 "fó-hatene tarde liu la anunsia tan."),
('Merkadu updates the system too (Update the System shows every update before it is installed); a clean install on '
 'Debian 13 no longer brings KDE Plasma, and VLC plays videos from the start.',
 'O Merkadu também atualiza o sistema (Update the System mostra todas as atualizações antes de serem instaladas); uma '
 'instalação limpa no Debian 13 já não traz o KDE Plasma, e o VLC reproduz vídeos desde o início.',
 'Merkadu juga memperbarui sistem (Update the System menampilkan semua pembaruan sebelum dipasang); instalasi bersih di '
 'Debian 13 tidak lagi membawa KDE Plasma, dan VLC memutar video sejak awal.',
 "Merkadu mós atualiza sistema (Update the System hatudu atualizasaun hotu molok instala); instalasaun foun iha "
 "Debian 13 la lori tan KDE Plasma, no VLC toka vídeo kedas."),
# ---------------------------------------------------------------- About: credits
('European-Mediterranean Seismological Centre', 'Centro Sismológico Euro-Mediterrânico',
 'Pusat Seismologi Eropa-Mediterania', 'Sentru Sizmolójiku Europeu-Mediteraneu'),
('Earthquakes worldwide, a few minutes after they happen', 'Sismos em todo o mundo, poucos minutos depois de acontecerem',
 'Gempa di seluruh dunia, beberapa menit setelah terjadi', "Rai-nakdoko iha mundu tomak, minutu balun hafoin akontese"),
('Norwegian Meteorological Institute', 'Instituto Meteorológico Norueguês', 'Institut Meteorologi Norwegia',
 'Institutu Meteorolójiku Noruega'),
('Weather forecast when Open-Meteo does not answer', 'Previsão do tempo quando o Open-Meteo não responde',
 'Prakiraan cuaca saat Open-Meteo tidak menjawab', 'Previzaun tempu bainhira Open-Meteo la hatán'),
('Selviana DE Project', 'Projeto Selviana DE', 'Proyek Selviana DE', 'Projetu Selviana DE'),
('The software center and the programs for photos, PDF documents and archives (packages of their own, built for '
 'Debian 13)',
 'A loja de software e os programas para fotografias, documentos PDF e ficheiros comprimidos (pacotes próprios, feitos '
 'para o Debian 13)',
 'Pusat perangkat lunak dan program untuk foto, dokumen PDF, dan arsip (paket tersendiri, dibuat untuk Debian 13)',
 "Sentru programa no programa sira ba foto, dokumentu PDF no arkivu kompresadu (pakote rasik, halo ba Debian 13)"),
]
