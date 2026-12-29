# Teknik Servis ve Tamir Takip Sistemi – Gereksinim Belgesi

SE 342 Yazılım Testi ve Doğrulama – Final Projesi (vize belgesinin güncellenmiş hâli)
Hazırlayan: Kutay Metin (230706033)

## 1. Amaç

Arızalı cihazlar için servis taleplerinin açılmasından cihazın müşteriye teslimine kadar olan
süreci tek bir sistemde izlemek.

## 2. Aktörler

| Aktör | Rolü |
|---|---|
| Müşteri | Sisteme kayıt olur, servis talebi açar, fiyat teklifini kabul eder ya da reddeder. |
| Servis görevlisi | Talebi teknisyene atar, onarılan cihazı müşteriye teslim eder, talepleri filtreleyip raporlar. |
| Teknisyen | Cihazı inceler, fiyat teklifi hazırlar, onarımı yapar. |

## 3. Kapsam

**Kapsam içi:** servis talebi açma, teknisyene atama, inceleme ve fiyat teklifi, müşterinin teklif
kararı, onarım, teslim, **filtreli raporlama (final modülü)**, web arayüzü, kullanıcı girişi ve
**müşteri kaydı**.

**Kapsam dışı (sistem bunları yapmaz):** ödeme alma, yedek parça ve stok takibi, garanti
işlemleri, kargo, parola sıfırlama, e-posta doğrulama.

**Finalde eklenenler:** web uygulaması, e-posta ve parola ile giriş, filtreli raporlama modülü
(FR-09, FR-10), müşteri kaydı (FR-11).

## 4. Varsayımlar

| No | Varsayım |
|---|---|
| V-01 | Her servis talebi tek bir cihaz içindir. |
| V-02 | Bir talebe aynı anda tek bir teknisyen atanır. |
| V-03 | Her talep için tek bir fiyat teklifi hazırlanır; reddedilirse yeni teklif verilmez, talep kapanır. |
| V-04 | Teklif tutarı Türk lirasıdır ve KDV dahildir. |
| V-05 | Servis görevlisi ve teknisyen hesapları sistemde zaten kayıtlıdır. Müşteri kendi hesabını oluşturup giriş yapar (FR-11). |
| V-06 | Reddedilen talepte cihazın müşteriye iadesi sistemde ayrıca izlenmez. |
| V-07 | Veritabanı iş kuralını (BR-01) ve alan kurallarını korur; durumların sırayla ilerlemesi (örneğin teklif reddedilince talebin kapanması) uygulama katmanında denetlenir (`app/servisler.py`). |
| V-08 | Rapordaki tarih, talebin açılma tarihidir. Başlangıç ve bitiş günleri aralığa dahildir. |
| V-09 | Demo kullanıcılar örnek veriyle gelir; parolalar veritabanında özet olarak saklanır. |
| V-10 | Seri numarası isteğe bağlıdır. Bir seri numarası tek bir müşteriye ve tek bir cihaza (marka, model) kayıtlı olabilir. |

## 5. Durumlar

**Servis talebi:** Açıldı → Atandı → Teklif Verildi → Onarımda → Onarım Tamamlandı → Teslim Edildi.
Teklif reddedilirse: Teklif Verildi → Kapandı (Ret).

**Fiyat teklifi:** Müşteri Bekleniyor → Kabul Edildi ya da Reddedildi.

**Açık talep:** "Teslim Edildi" ve "Kapandı (Ret)" dışındaki bütün durumlar.

## 6. İşlevsel gereksinimler

| No | Gereksinim |
|---|---|
| FR-01 | Müşteri; cihaz türü, marka, model ve arıza açıklaması girerek servis talebi açar. Sistem talebe benzersiz bir numara verir ve durumunu "Açıldı" yapar. |
| FR-02 | Servis görevlisi "Açıldı" durumundaki bir talebi bir teknisyene atar. Talebin durumu "Atandı" olur, atayan kişi ve atama zamanı kaydedilir. |
| FR-03 | Teknisyen, kendisine atanmış talep için inceleme notu ve sıfırdan büyük bir tutar içeren fiyat teklifi hazırlar. Teklifin durumu "Müşteri Bekleniyor", talebin durumu "Teklif Verildi" olur. |
| FR-04 | Müşteri "Müşteri Bekleniyor" durumundaki teklifin inceleme notunu ve tutarını görüntüler ve teklifi kabul eder. Teklifin durumu "Kabul Edildi" olur ve karar zamanı kaydedilir; talebin durumu onarım başlayana kadar "Teklif Verildi" olarak kalır. |
| FR-05 | Müşteri "Müşteri Bekleniyor" durumundaki teklifi görüntüler ve reddeder. Teklifin durumu "Reddedildi" olur, karar zamanı kaydedilir; talebin durumu "Kapandı (Ret)" olur ve talep için onarım başlatılamaz. |
| FR-06 | Teknisyen onarımı yalnızca talebin kabul edilmiş bir teklifi varsa başlatır; talebin durumu "Onarımda" olur. Kabul edilmiş teklif yoksa sistem işlemi hata mesajıyla reddeder ve talebin durumu değişmez. |
| FR-07 | Teknisyen "Onarımda" durumundaki talebin onarımını tamamlandı olarak işaretler. Talebin durumu "Onarım Tamamlandı" olur ve tamamlanma zamanı kaydedilir. |
| FR-08 | Servis görevlisi "Onarım Tamamlandı" durumundaki cihazı müşteriye teslim eder. Talebin durumu "Teslim Edildi" olur ve teslim zamanı kaydedilir. |

### Final modülü: filtreli raporlama

| No | Gereksinim |
|---|---|
| FR-09 | Servis görevlisi, servis taleplerini açılma tarihi aralığı ve talep durumuna göre **birlikte** filtreler. Sistem yalnızca iki ölçüte birden uyan talepleri ve bunların sayısını gösterir. |
| FR-10 | Filtreye uyan talep yoksa sistem boş sonuç mesajı ve kayıt sayısı olarak 0 gösterir. Filtre geçersizse hata mesajı gösterir ve sonuç listelemez. |

**Kabul kriterleri**

| No | Kriter |
|---|---|
| FR-09 / K1 | Tarih aralığı ve durum birlikte verildiğinde yalnızca ikisine de uyan talepler listelenir. |
| FR-09 / K2 | Başlangıç ve bitiş günlerinde açılan talepler (00:00 ile 23:59:59 arası) sonuca dahildir. |
| FR-09 / K3 | Gösterilen kayıt sayısı, listelenen satır sayısına eşittir. |
| FR-09 / K4 | Boş bırakılan ölçüt uygulanmaz. |
| FR-09 / K5 | Raporu yalnızca servis görevlisi açabilir. |
| FR-10 / K1 | Eşleşme yoksa "Filtreye uyan kayıt yok." mesajı ve 0 görünür. |
| FR-10 / K2 | Başlangıç bitişten sonraysa "Başlangıç tarihi bitiş tarihinden sonra olamaz." mesajı görünür, liste görünmez. |
| FR-10 / K3 | Geçersiz tarih ya da tanımsız durum gönderilirse uygulama çökmez, hata mesajı gösterir. |

### Müşteri kaydı

| No | Gereksinim |
|---|---|
| FR-11 | Müşteri; ad soyad, e-posta, isteğe bağlı telefon ve parola girerek kayıt olur. Sistem yeni kullanıcıyı müşteri rolüyle oluşturur ve oturumunu açar. |

| No | Kriter |
|---|---|
| FR-11 / K1 | Geçerli bilgilerle kayıt olan müşterinin oturumu açılır; sonra aynı e-posta ve parolayla giriş yapıp talep açabilir. |
| FR-11 / K2 | Herhangi bir rolde kayıtlı e-posta yeniden kullanılamaz (büyük-küçük harf fark etmez): "Bu e-posta adresi zaten kayıtlı." |
| FR-11 / K3 | Parola en az 8 karakterdir ve iki kez aynı yazılmalıdır; değilse hata mesajı görünür, kayıt oluşmaz. |
| FR-11 / K4 | Kayıt ekranından yalnızca müşteri hesabı açılabilir. |
| FR-11 / K5 | Parola veritabanında açık hâliyle değil, özet olarak saklanır. |

## 7. İşlevsel olmayan gereksinimler

| No | Gereksinim | Nasıl ölçülür |
|---|---|---|
| NFR-01 Performans | `queries.sql` dosyasındaki iki sorgu, 10.000 servis talebi içeren veritabanında 2 saniyeden kısa sürede sonuç döndürür. | Sorgu süresi ölçülür. |
| NFR-02 Veri bütünlüğü | Geçersiz durum değeri, sıfır ya da negatif tutar ve var olmayan kayda referans içeren kayıt denemelerinin tamamı veritabanı tarafından reddedilir. | Dört hatalı kayıt denenir (geçersiz durum, sıfır tutar, negatif tutar, var olmayan kayıt); dördü de hata vermelidir. |
| NFR-03 Kurulabilirlik | `schema.sql` ve `seed.sql`, boş bir PostgreSQL 17 veritabanında hatasız ve toplam 1 dakikadan kısa sürede çalışır. | Boş veritabanında çalıştırılıp süre ve hata sayısı kontrol edilir. |

## 8. İş kuralı

| No | Kural | İlgili gereksinim |
|---|---|---|
| BR-01 | Teklif kabul edilmeden onarım başlayamaz. | FR-04, FR-05, FR-06 |
