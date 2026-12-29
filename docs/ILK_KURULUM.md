# İlk kurulum

Bu sayfadaki parolaları **siz** seçersiniz. Depoda hazır parola veya anahtar yoktur.

## 1. Doğru anakartı alın

Pil çıkınca parolası silinmeyen anakart gerekir. Satıcıya şunu yazılı sorun:

> BIOS yönetici parolası SPI flash bellekte mi tutuluyor? CMOS pili çıkarılınca veya jumper takılınca siliniyor mu?

"Silinmez" yanıtını almadan kartı almayın. Kart ayrıca TPM 2.0 ve Secure Boot desteklemelidir.

## 2. BIOS parolasını yazın

1. Bilgisayarı açın, `Del` veya `F2` tuşuyla BIOS'a girin.
2. **Security > Administrator (Supervisor) Password** seçin.
3. En az 12 karakterli, başka yerde kullanmadığınız bir parola yazın.
4. **Boot** sırasını yalnız iç disk yapın. USB ve ağdan açılışı kapatın.
5. **Secure Boot** ve **TPM** açık olsun.
6. Kaydedip çıkın.

Deneyin: gücü kesin, pili 10 dakika çıkarın, geri takın. BIOS hâlâ parola sormalı. Sormuyorsa kart uygun değildir.

> **Parolayı kâğıda yazın, kapalı zarfta kasada saklayın.** Unutulursa kartı üretici açabilir, bazen kart değişir. Parolayı GitHub'a, e-postaya veya sohbete yazmayın.

## 3. Debian'ı kurun

1. Debian 13 kurulumunda "şifreli LVM" seçin ve disk parolası belirleyin.
2. Açılınca paketleri kurun:

```sh
sudo apt install ./kurt1625-ortak_1.0.0_all.deb ./kurt1625-robot_1.0.0_all.deb
```

Alıcı bilgisayarında `robot` yerine `alici` paketini kurun.

## 4. Telsiz şifre anahtarını üretin

```sh
sudo kurt-anahtar 1
```

Oluşan `/etc/kurt1625/anahtar/1.key` dosyasını USB bellekle **elden** alıcıya taşıyın. Sonra belleği silin.

## 5. Ayarları yazın

`/etc/kurt1625/robot.toml` dosyasında:

| Ayar | Ne zaman |
|---|---|
| `[telsiz] izin_belgesi`, `frekanslar_khz`, `en_cok_guc_w` | BTK izni gelince, izindeki değerlerle |
| `[telsiz] etkin = true` | yukarıdakiler yazılınca |
| `[surus] etkin = true` | aşağıdaki denetim bitince |

## 6. Devreye alma denetimi

Robotu paletleri yere değmeyecek şekilde takoza alın. Çevresinde 3 metre içinde kimse olmasın.

1. Üç acil durdurma düğmesini tek tek deneyin. Her birinde motorlar durmalı.
2. Tamponlara basın. Motorlar durmalı.
3. Kumandanın pilini çıkarın. Robot 0,5 saniyede durmalı.
4. Motor sürücülerinde 200 ms zaman aşımını ayarlayın, CAN kablosunu çekip deneyin.
5. Doğrultma kollarını boşta bir kez açıp kapatın. Acil durdurmada oldukları yerde kalmalılar.
6. Sonra `sudo systemctl enable --now kurt-robot kurt-konum kurt-surus`

## Kumanda

```sh
kurt-kumanda 1 --anahtar /etc/kurt1625/anahtar/1.key --port /dev/ttyUSB0
```

`w` ileri, `s` geri, `a` sol, `d` sağ, boşluk dur, `g` göreve devam, `k` doğrul, `i` doğrulmayı iptal, `q` çık.
