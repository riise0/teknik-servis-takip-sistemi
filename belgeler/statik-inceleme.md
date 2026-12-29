# Statik İnceleme Kaydı

| | |
|---|---|
| **Tarih** | 29.12.2026, 13:38–13:41 |
| **Yöntem** | Kontrol listesine dayalı **Technical Review** (teknik inceleme) ve otomatik statik analiz (Bandit, Ruff) |
| **İncelenen** | LLM ile yazılan kod: `app/`, `sql/schema.sql`, `kur.py` (commit `a3e5a7f`); gereksinimler FR-01…FR-10 |
| **İnceleyen** | Kutay Metin; kodu yazan oturumdan ayrı, kodu ilk kez gören bağımsız bir LLM inceleyicisinin yardımıyla |
| **Kural** | İnceleme sırasında kod, test ve sunucu **çalıştırılmadı**; yalnızca okundu |

Satır numaraları incelenen commit'e aittir.

## Kontrol maddeleri ve bulgular

| No | Kontrol maddesi | İncelenen yer | Sonuç |
|---|---|---|---|
| S-01 | Rapor, FR-09 ve FR-10 kabul kriterlerini karşılıyor mu? (iki ölçüt birlikte, gün sınırları, sayı = satır, boş ölçüt) | `app/raporlar.py` 27–50, `rapor.html` | **Uygun.** Bitiş günü "ertesi günden küçük" koşuluyla tamamen dahil; ölçütler AND ile birleşiyor |
| S-02 | Talep numarası her zaman benzersiz mi? (FR-01) | `app/servisler.py` 129 (`talep_ac`) | **Bulgu B1** |
| S-03 | Para tutarı kullanıcının yazdığı gibi mi kaydediliyor? (FR-03) | `app/servisler.py` 151 (`tutari_coz`) | **Bulgu B2** |
| S-04 | Geçersiz girdi uygulamayı çökertebilir mi? | `app/servisler.py` 20 (`_zorunlu`), 32 (`giris_yap`) | **Bulgu B3** |
| S-05 | SQL enjeksiyonu ve XSS var mı? | Bütün sorgular ve şablonlar | **Uygun.** Değerler parametreyle gidiyor, şablonlar metni kaçışlıyor. Bandit'in tek uyarısı (B608, `servisler.py` 33) yanlış alarm: tablo adı koddaki sabit listeden geliyor. Son sürümde aynı nedenle 3 uyarı var, hepsi aynı yanlış alarm |
| S-06 | Her sayfa rol ve sahiplik kontrolü yapıyor mu? | `app/main.py` 101–207, `talep_getir` | **Uygun.** Rapor yalnızca servis görevlisine açık |
| S-07 | Aynı anda gelen istekler veriyi bozabilir mi? | `_talebi_kilitle`, `talep_ac` 112–123 | Durum geçişleri uygun (satır kilidi). **Bulgu B4** |
| S-08 | Belge ve kod tutarlı mı, gizli bilgi var mı? | `gereksinimler.md`, `sql/`, `app/main.py` 14 | Parola kodda yok. **Bulgu B6, B7** |

## Bulgu ayrıntıları

| No | Önem | Bulgu ve etkisi | Karar |
|---|---|---|---|
| B1 | Yüksek | `lpad(id, 4)` dört haneden uzun numarayı keser: 10000. ve 10001. talep aynı numarayı (`SRV-2026-1000`) alır, kayıt hata verir ve talep açılamaz. | TC-17 ile doğrulandı, düzeltildi: **SERVIS-49** |
| B2 | Yüksek | Virgül noktaya çevrildiği için "1.500" yazımı 1,50 TL olarak kaydedilir. Arayüz tutarları "1.500,00 TL" biçiminde gösterdiğinden bu yazım çok olasıdır; talep başına tek teklif olduğu için (V-03) sonradan düzeltilemez. | TC-16 ile doğrulandı, düzeltildi: **SERVIS-48** |
| B3 | Orta | NUL karakteri (`%00`) içeren metin veritabanı sürücüsünde yakalanmayan hataya, yani HTTP 500'e yol açar; giriş formu da etkilenir. | TC-18 ile doğrulandı, düzeltildi: **SERVIS-50** |
| B4 | Orta | Yeni bir seri numarasıyla aynı anda iki talep açılırsa ikincisi HTTP 500 alabilir. Veri bozulmaz. | Düzeltildi; eş zamanlı iki bağlantıyla denendi (`kanit/statik/ek-kontroller.txt`) |
| B5 | Orta | Kayıtlı seri numarası farklı marka ve modelle girilirse kayıtlı cihaz kullanılır, kullanıcı uyarılmaz. | Önce açık bırakıldı; TC-25 ile doğrulandı, düzeltildi: **SERVIS-51** |
| B6 | Düşük | `/openapi.json` oturumsuz açılabiliyor. | Düzeltildi; adres kaldırıldı (`kanit/statik/ek-kontroller.txt`) |
| B7 | Düşük | `queries.sql` başlığında eski veritabanı adı yazıyor; seri numarası kuralı gereksinim belgesinde yok. | Düzeltildi (V-10) |
| B8 | Düşük | Bilgi mesajı adres çubuğundan geliyor; hazırlanmış bir bağlantı sayfada sahte mesaj gösterebilir (kod çalıştıramaz). | Açık risk |

## Ek inceleme: müşteri kaydı (FR-11)

29.12.2026, 14:19–14:20; commit `54f9483`. Aynı yöntem, yine kodu ilk kez gören bağımsız bir LLM inceleyicisiyle,
kayıt kodu **hiç çalıştırılmadan** yapıldı. Ruff temiz; Bandit'in ikinci B608 uyarısı da aynı yanlış alarmdır.

| No | Kontrol maddesi | İncelenen yer | Sonuç |
|---|---|---|---|
| S-09 | Kayıt, FR-11 kabul kriterlerini karşılıyor mu? | `app/servisler.py` 55–82, `app/guvenlik.py` 9–13 | K1, K3, K4, K5 uygun. **Bulgu B9** |
| S-10 | Kayıt formunda geçersiz metin uygulamayı çökertebilir mi? | `app/servisler.py` 46, 58, 72 | **Bulgu B9, B10** |
| S-11 | Rol yükseltme, parola sızıntısı, aynı anda iki kayıt | `app/main.py` 97–114, `sql/schema.sql` 18 | **Uygun.** Rol sabit, parola forma geri yazılmıyor, e-posta veritabanında UNIQUE |

| No | Önem | Bulgu ve etkisi | Karar |
|---|---|---|---|
| B9 | Orta | "İ" harfi küçültülünce iki karaktere dönüşüyor: 75 "İ" içeren e-posta 150 karakter sınırını aşıp HTTP 500 verir; `ALİ@…` ile `ali@…` ayrı hesap olabilir. | Testten önce düzeltildi (SERVIS-53), **TC-23** ile doğrulandı |
| B10 | Düşük | UTF-8'e çevrilemeyen karakter içeren parola HTTP 500 verebilir. | Testten önce düzeltildi (SERVIS-53); `kanit/statik/ek-kontroller.txt` |

## İkinci inceleme

29.12.2026, 14:41–14:43; commit `90ea17f`. Bütün teslim, projeyi ilk kez gören başka bir LLM inceleyicisine
yönergeye göre kontrol ettirildi.

| No | Kontrol maddesi | İncelenen yer | Sonuç |
|---|---|---|---|
| S-12 | Önceki düzeltmelerin yan etkisi var mı? | `app/servisler.py` 204 (`tutari_coz`) | **Bulgu B11** |

| No | Önem | Bulgu ve etkisi | Karar |
|---|---|---|---|
| B11 | Orta | SERVIS-48 düzeltmesi sıfırla başlayan "0.500" yazımını da binlik sayıyor; 0,50 TL yerine 500 TL kaydedilir. | TC-26 ile doğrulandı, düzeltildi: **SERVIS-55** |

Kararlar, incelemeden sonra yapılan düzeltme ve yeniden test sonuçlarına göre güncellenmiştir.
