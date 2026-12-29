<p align="center"><img src="logo/kurt_logo_yazili.png" width="420" alt="KURT 1625"></p>

# KURT 1625

Paletli, silahsız endüstriyel ölçüm robotu. Radyasyon, metal ve gaz ölçer; sonuçları şifreleyip telsizle uzağa yollar. Alıcı istasyon şifreyi açar ve haritayı çizer.

Tasarım: **Selçuk Dikici**, Endüstri Mühendisi

![KURT 1625](gorsel/on_etiketli.png)

> **Bu bir tasarımdır, henüz üretilmedi ve sahada denenmedi.** Aşağıdaki sonuçlar bilgisayar benzetimidir. Robot mayını kaçırabilir ve yaklaşık 393 kg ağırlığıyla patlatabilir. İşaretsiz alan güvenli demek değildir.

## Videolar

Sessiz canlandırmalardır, 3B modelden çizildi. Oynatmak için resme tıklayın.

| Nasıl çalışır? | Montaj | Elektronik kart |
|---|---|---|
| [![Nasıl çalışır](video/nasil_calisir.gif)](video/nasil_calisir.mp4) | [![Montaj](video/montaj.gif)](video/montaj.mp4) | [![Kart](video/kart.gif)](video/kart.mp4) |

## Lisans

Endüstriyel ve ticari kullanımı **yasaktır**. Türkiye Cumhuriyeti kamu kurumları **ücretsiz** kullanır. Diğer herkes yazılı izin ister. Tam metin: [LICENSE](LICENSE)

## Temel bilgiler

- **Engel görünce ne yapar?** Lidar ve kamerayla önündeki yeri ölçer. 15 cm'den alçaksa üstünden geçer. Yüksekse çevresinden dolanır. Yol yoksa durur, yardım ister.
- **Telsizle nasıl sürülür?** Yakındayken tuşa basarsınız, robot yürür. Tuşu bırakınca yarım saniyede durur. Uzaktan yalnız "dur", "devam" ve "şu noktaya git" denir.
- **Ters dönerse ne olur?** Eğim sensörü anlar, siren 10 saniye çalar, yandaki kol yeri iter ve robot paletlerinin üstüne döner.
- **450 km'ye nasıl yollar?** Kısa dalga (HF) telsizle. Dalga gökyüzünden yansıyıp uzağa iner. Gerçek uzun dalga, robota sığmayacak kadar büyük anten ister; bu yüzden HF seçildi.
- **Şifre ne işe yarar?** Yayını duyan biri içindekini okuyamaz, sahte ölçüm ya da komut da yollayamaz.

## Nasıl çalışır?

| | |
|---|---|
| ![Taşıma](gorsel/robot_tasi.png) **1. Taşı.** Kanatlar ve sensör kolu katlanır. | ![Tarama](gorsel/robot_on.png) **2. Tara.** Kol iner, paletlerin önünü ölçer. |
| ![Dolanma](gorsel/engel.png) **3. Dolan.** Sarı noktalar robotun seçtiği yoldur. | ![Doğrulma](gorsel/robot_kalk.png) **4. Doğrul.** Devrilince kol yeri iter. |

### Harita ekranı

![Alıcı istasyonu](gorsel/alici_ekrani.png)

Görüntüdeki veri hayalîdir. Kareler 50 metredir. Mor kareler şüphelidir; yalnız uzman onayıyla kapatılır.

## Robotun içi

![İçi](gorsel/ic_etiketli.png)
![Arkası](gorsel/arka_etiketli.png)
![Parçalara ayrılmış](gorsel/robot_patlak.png)

| Özellik | Değer |
|---|---|
| Boy, en, yükseklik | yaklaşık 1,55 m gövde, 1,23 m kollar dahil, 1,22 m (antensiz) |
| Ağırlık | yaklaşık 393 kg |
| Sürüş | 2 adet 750 W motor, kauçuk palet, süspansiyon |
| Batarya | LiFePO4 51,2 V 100 Ah |
| Güneş paneli | 160 W + 2 × 120 W |
| Bilgisayar | Fansız endüstriyel PC, Intel Atom x6425E, Debian |
| Uzak telsiz | HF 3-10 MHz, AES-256-GCM, hedef 450 km |
| Yakın telsiz | 868 MHz şifreli kumanda ve ayrı güvenlik alıcısı |
| Ölçüm | gama, gaz, 3 metal bobini, yer radarı |
| Doğrultma | 2 yan kol, 4 adet 15 kN elektrikli piston |

Tüm parçalar: [robot malzeme listesi](robot_3b/robot_malzeme_listesi.csv). 3B model: [STEP dosyası](robot_3b/kurt_1625.step)

## Elektronik kart: KURT-IO

68 × 48 mm. Eğimi ve Geiger darbelerini okur, bilgisayara yollar.

| Dizili kart | Arka yüz |
|---|---|
| ![Kart](kart/gorsel/kart_dizili.png) | ![Arka](kart/gorsel/kart_alt.png) |

![Şema](kart/gorsel/sema.png)

[Şema PDF](kart/uretim/sema.pdf) · [Gerber](kart/uretim/KURT-IO_gerber.zip) · [Malzeme listesi](kart/uretim/malzeme_listesi.csv) · [Dizgi konumları](kart/uretim/dizgi_konum.csv) · [Kart iç yazılımı](kart/yazilim/kurt_io.c)

## CNC çizimleri

23 çeşit sac parça, toplam 82 adet. [Ölçülü PDF](cnc/KURT_1625_CNC_cizimleri.pdf) · [Parça listesi](cnc/CNC_parca_listesi.csv) · [DXF dosyaları](cnc/dxf)

| Doğrultma kolu yanağı | Palet şasi plakası |
|---|---|
| ![K04](cnc/K04.png) | ![K01](cnc/K01.png) |

## Yazılım

Debian için üç paket: `kurt1625-ortak`, `kurt1625-robot`, `kurt1625-alici`. Hazır paketler: [dagitim](dagitim). Derleme: `cd yazilim && sh paket.sh`

İlk kurulum, BIOS parolası ve şifre anahtarları: [docs/ILK_KURULUM.md](docs/ILK_KURULUM.md)

## Deneme sonuçları (bilgisayarda)

![Telsiz başarımı](gorsel/telsiz_basarimi.png)

- Engelden dolanma: 60 hayalî arazinin 59'unda hedefe vardı, 1'inde yol bulamayıp durdu. Çarpma olmadı.
- Kendini doğrultma: fizik benzetiminde yan yatan robot kolla paletlerinin üstüne döndü.
- Doğrultma kolunun dayanımı: 7 kN itmede tahmini güvenlik katsayısı 2,68 (hedef 1,5).
- Telsiz: bozuk iyonosfer benzetiminde -6 dB'de 160 yayının 160'ı çözüldü.
- Güvenlik: sahte, bozuk, gecikmiş ve ikinci kez yollanan komutların hepsi reddedildi.
- Kart yazılımı: sanal işlemcide yedi durumun yedisi doğru, 9100 darbenin 9100'ü sayıldı.

### Denenmeyenler

- Gerçek robot, gerçek telsiz yayını ve 450 km menzil.
- Debian 13 kurulumu. Paketler Ubuntu 24.04 üstünde kurulup çalıştırıldı. Kurulum diski tarifi (`yazilim/iso`) hiç çalıştırılmadı.
- Lidar, kamera ve insan algılama sürücüleri. Yazılım bunların verisini bekler; seçilen ürüne göre yazılıp bağlanmaları gerekir. Bağlanmadan robot yürümez.
- Tam baş aşağı duruş ve yokuşta doğrulma.
- Uzun ot. Robot sık otu engel sanabilir.

## İzin ve güvenlik

HF yayını, frekans tahsisi ve şifreli haberleşme Türkiye'de BTK izni ister (5809 sayılı Kanun md. 39, 23.10.2010 tarih ve 27738 sayılı yönetmelik). Verici, izin belgesi numarası girilmeden açılmaz.

Yapmadan önce okuyun: [docs/GUVENLIK.md](docs/GUVENLIK.md)

## Makale (ön baskı)

Selçuk Dikici, *Simulation-Based Design of Unarmed Tracked Robots for Radiation Survey and Hazard Marking in Civil Protection*, 30 Aralık 2026: [PDF, İngilizce](docs/preprint-survey-robots.pdf) · DOI: [10.5281/zenodo.25772966](https://doi.org/10.5281/zenodo.25772966)

Hakem değerlendirmesinden geçmemiştir. Claude (Anthropic) desteğiyle hazırlanmıştır.
