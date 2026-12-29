# Güvenlik

Bu liste tasarım sırasında yapılan ön incelemedir. **Bağımsız güvenlik denetimi yapılmadı.** Üretmeden önce makine güvenliği uzmanına inceletin (risk değerlendirmesi, ISO 12100).

## Bilinen tehlikeler

| Tehlike | Tasarımdaki önlem | Yapılması gereken |
|---|---|---|
| **Palet eli veya giysiyi kapar** | acil durdurma, tampon, uyarı yazısı | Palet üstüne ve yanlarına koruma ekleyin. Şu an açıktır. |
| **Doğrultma kolu ezer.** İki piston toplam 30 kN iter. | yavaş hareket, siren, insan görünce durma | Bakımda ana şalteri kilitleyin. İlk denemede 3 m uzak durun. |
| Robot devrilir | eğim sensörü | Yokuş sınırını sahada deneyerek belirleyin. |
| Batarya kısa devre yapar | sigorta, BMS, kilitli şalter | Kutup kapaklarını önce takın, ana sigortayı en son takın. |
| **Anten 3,1 m yüksektedir** | yatırma mafsalı | Elektrik hattı altında çalıştırmayın. |
| Yayın sırasında anten yakar | - | Yayında antene 3 m'den fazla yaklaşmayın. |
| Mayın patlar | 6 m uzak durma, bayrakla işaretleme | Şüpheli alana girmeyin, yetkililere haber verin. |
| Kaldırırken düşer | 4 adet M12 mapa | Dört mapayı da kullanın, yükün altına girmeyin. |

## Bilgisayar güvenliği

- Anahtar dosyaları yalnız `kurt1625` kullanıcısına açıktır.
- Aynı komut ikinci kez kabul edilmez. 1,5 saniyeden eski komut reddedilir.
- Alıcı sayfasını internete açacaksanız önüne HTTPS ve giriş parolası koyun.
