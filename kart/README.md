# KURT-IO kartı

Eğimi ve Geiger darbelerini okur, her 200 ms'de RS-485'ten bir satır yollar: `$K,sıra,darbe,x,y,z,durum*CC`

- `uret.py` şemayı ve kartı, `yol.py` yolları üretir. Hepsi: `FR=freerouting.jar sh insa.sh` (KiCad 7 gerekir)
- `uretim/` üretici dosyaları: Gerber, delik, malzeme, dizgi konumu, denetim raporu
- `yazilim/` işlemci kodu. `make` derler, `make deneme` sanal işlemcide dener, `make yukle` karta yazar

Denetim raporundaki 34 uyarı yalnız "kitaplık yapılandırılmamış" uyarısıdır. Bağlantı, açıklık ve kısa devre hatası yoktur.

**Bağlantı:** Geiger girişi 3-5 V darbe bekler. Tüpün yüksek gerilimini bu karta bağlamayın; yüksek gerilimi ayrı, yalıtılmış modül üretmelidir.

**Yön:** Kartın x ekseni robotun 3B modeldeki +x yanına, z ekseni yukarı bakmalıdır. Montajdan sonra robotu elle hafif yatırıp kumandadaki açıyı denetleyin.

Kart henüz bastırılmadı ve dizilmedi.
