# Dinamik Test Tasarımı

Beklenen sonuçlar testler çalıştırılmadan **önce** yazılmıştır (Git geçmişinden görülebilir).
Gerçek sonuçlar ve kanıtlar `kanit/` klasöründedir.

**Ortak ön koşul:** Her testten önce `servis_test` veritabanı silinip `schema.sql` ve `seed.sql`
ile yeniden kurulur; böylece her test aynı başlangıç verisiyle başlar. Testler gerçek uygulamayı
gerçek PostgreSQL üzerinde, Chrome tarayıcısıyla kullanır. Demo hesapları ve parolaları README dosyasındadır.

## 1. Mevcut işlevler (modülden önce ve sonra çalıştırılır: regresyon)

| Test ID | Gereksinim | Tür | Ön koşul | Test verisi | Adımlar | Beklenen sonuç |
|---|---|---|---|---|---|---|
| TC-01 | FR-01 | Normal | Ayşe Yılmaz (müşteri) girişli | Laptop, Acer, Aspire 5, SN-TEST-01, "Fan sesi yüksek" | Yeni talep → formu doldur → Talebi aç | Talep `SRV-<yıl>-0010` numarasıyla açılır, durumu "Açıldı" |
| TC-02 | FR-01 | Negatif | Ayşe Yılmaz girişli | Marka: yalnızca boşluk; diğer alanlar dolu | Yeni talep → formu doldur → Talebi aç | "Marka boş bırakılamaz." mesajı; talep sayısı 9 kalır |
| TC-03 | FR-02 | Normal | Servis Görevlisi 1 (görevli) girişli; SRV-2026-0007 "Açıldı" | Teknisyen: Burak Şahin | Talebi aç → teknisyeni seç → Teknisyene ata | Durum "Atandı"; teknisyen Burak Şahin, atayan Servis Görevlisi 1, atama zamanı dolu |
| TC-04 | FR-03 | Sınır değer, negatif | Teknisyen 1 (teknisyen) girişli; SRV-2026-0006 "Atandı" | Tutar: 0 ve ardından 0,01 | Talebi aç → notu ve 0 tutarını gir → Teklif ver; sonra 0,01 ile tekrarla | 0: "Tutar sıfırdan büyük olmalıdır.", durum "Atandı" kalır. 0,01: teklif kaydedilir, durum "Teklif Verildi", teklif "Müşteri Bekleniyor" |
| TC-05 | FR-06, BR-01 | Negatif | Teknisyen 1 girişli; SRV-2026-0004 teklifi "Müşteri Bekleniyor" | – | Talebi aç → Onarımı başlat | "Teklif kabul edilmeden onarım başlayamaz." mesajı; durum "Teklif Verildi" kalır |
| TC-06 | FR-05, FR-06 | Normal, negatif | Mehmet Kaya (müşteri) girişli; SRV-2026-0004 teklifi bekliyor | – | Teklifi reddet; sonra teknisyen olarak onarım başlatma isteği gönder | Teklif "Reddedildi", talep "Kapandı (Ret)", karar zamanı dolu; onarım isteği reddedilir, durum değişmez |
| TC-07 | FR-04 | Negatif (yetki) | Elif Demir (müşteri) girişli; SRV-2026-0004 Mehmet Kaya'nın | – | Başka müşterinin talebini aç; kabul isteği gönder | "Talep bulunamadı."; teklif "Müşteri Bekleniyor" kalır |
| TC-08 | FR-01…FR-04, FR-06…FR-08 | Entegrasyon | Başlangıç verisi | Telefon, Nokia, G42, "Şarj olmuyor"; teklif 1250,50 | Müşteri talep açar → görevli atar → teknisyen teklif verir → müşteri kabul eder → teknisyen onarımı başlatır ve tamamlar → görevli teslim eder | Son durum "Teslim Edildi"; teklif "Kabul Edildi"; tutar 1250,50; atama, karar, tamamlanma ve teslim zamanları dolu |

## 2. Yeni modül: filtreli raporlama

Başlangıç verisinde açılma günleri: 1 Aralık (0001, 0002), 2 Aralık (0003, 0004), 3 Aralık (0005, 0008),
4 Aralık (0006, 0009), 5 Aralık (0007). Durumlar `sql/seed.sql` sonundaki tablodadır.

| Test ID | Gereksinim | Tür | Ön koşul | Test verisi | Adımlar | Beklenen sonuç |
|---|---|---|---|---|---|---|
| TC-09 | FR-09 (K1, K3) | Normal | Servis Görevlisi 1 (görevli) girişli | 02.12.2026–03.12.2026, "Teklif Verildi" | Rapor → filtreyi gir → Filtrele | 2 kayıt: SRV-2026-0004 ve SRV-2026-0005 |
| TC-10 | FR-09 (K2, K4) | Sınır değer | Görevli girişli; 0007'nin açılma zamanı 04.12 23:59:59, 0008'inki 05.12 00:00:00 yapılır | 04.12.2026–04.12.2026, durum: hepsi | Rapor → filtreyi gir → Filtrele | 3 kayıt: 0006, 0007, 0009. 0008 listede yok |
| TC-11 | FR-10 (K1) | Uç durum (boş sonuç) | Görevli girişli | 01.12.2026–01.12.2026, "Açıldı" | Rapor → filtreyi gir → Filtrele | Kayıt sayısı 0, "Filtreye uyan kayıt yok." |
| TC-12 | FR-10 (K2) | Negatif | Görevli girişli | 05.12.2026–01.12.2026 | Rapor → filtreyi gir → Filtrele | "Başlangıç tarihi bitiş tarihinden sonra olamaz."; liste görünmez |
| TC-13 | FR-09, FR-01, FR-02 | Entegrasyon | Başlangıç verisi | Bugün–bugün; "Açıldı" ve "Atandı" | Raporu aç → müşteri yeni talep açar → raporu yenile → görevli talebi atar → raporu iki durumla yenile | "Açıldı" sayısı 0 → 1 → 0; atamadan sonra "Atandı" 1 |
| TC-14 | FR-09 (K5) | Negatif (yetki) | Ayşe Yılmaz (müşteri) girişli | – | `/rapor` adresini aç | "Bu işlem için yetkiniz yok." (HTTP 403); menüde Rapor bağlantısı yok |
| TC-15 | FR-10 (K3) | Negatif | Görevli girişli | Adres çubuğundan `baslangic=2026-02-30`, sonra `durum=Bilinmeyen` | Adresleri aç | İkisinde de hata mesajı; sunucu hatası (HTTP 500) yok, liste görünmez |

## 3. Statik inceleme bulgularını doğrulayan testler

Statik incelemede bulunan B1, B2 ve B3 için, kod düzeltilmeden **önce** yazılmıştır.

| Test ID | Gereksinim | Tür | Ön koşul | Test verisi | Adımlar | Beklenen sonuç |
|---|---|---|---|---|---|---|
| TC-16 | FR-03 | Sınır değer (biçim) | Teknisyen 1 (teknisyen) girişli; SRV-2026-0006 "Atandı" | Tutar: `1.500` | Talebi aç → notu ve tutarı gir → Teklif ver | Teklif 1.500,00 TL olarak kaydedilir |
| TC-17 | FR-01 | Sınır değer | Ayşe Yılmaz girişli; talep sayacı 9999'a getirilir | İki yeni talep | Arka arkaya iki talep aç | Numaralar `SRV-<yıl>-10000` ve `SRV-<yıl>-10001`; ikisi de açılır |
| TC-18 | FR-01 | Negatif | Ayşe Yılmaz girişli | Marka: `Acer` + NUL karakteri; giriş e-postası: `a` + NUL | İki isteği gönder | HTTP 500 yok; hata mesajı görünür, talep açılmaz |

## 4. Müşteri kaydı

Kayıt ekranı yazılmadan **önce** tasarlanmıştır.

| Test ID | Gereksinim | Tür | Ön koşul | Test verisi | Adımlar | Beklenen sonuç |
|---|---|---|---|---|---|---|
| TC-19 | FR-11 (K1, K5), FR-01 | Entegrasyon | Oturum kapalı | Selin Koç, selin.koc@example.com, 0555 000 00 01, 10 karakterlik parola | Kayıt ol → çıkış yap → aynı bilgilerle giriş yap → talep aç | Oturum müşteri olarak açılır; giriş başarılı; talep SRV-<yıl>-0010 açılır; parola veritabanında özet olarak durur |
| TC-20 | FR-11 (K2) | Negatif | Oturum kapalı | AYSE.YILMAZ@example.com (müşteri), servisgorevlisi1@example.com (görevli) | İki e-postayla ayrı ayrı kayıt olmayı dene | İkisinde de "Bu e-posta adresi zaten kayıtlı."; müşteri sayısı 3 kalır |
| TC-21 | FR-11 (K3) | Sınır değer, negatif | Oturum kapalı | 7 karakterlik parola; 8 karakterlik ama tekrarı farklı parola; 8 karakterlik parola | Üç parolayla sırayla kayıt olmayı dene | İlk ikisi hata mesajı verir, müşteri sayısı 3 kalır; 8 karakterlik parola kabul edilir |
| TC-22 | FR-11 (K4) | Negatif (yetki) | Oturum kapalı | Kayıt isteğine eklenmiş `rol=gorevli` alanı | İsteği gönder → `/rapor` adresini aç | Hesap müşteri olarak açılır; rapor HTTP 403 verir; görevli sayısı değişmez |
| TC-23 | FR-11 (K2) | Sınır değer, negatif | Oturum kapalı | 75 adet "İ" + `@example.com`; `AYŞE.YILMAZ@example.com` | İki e-postayla kayıt isteği gönder | İkisinde de "Geçerli bir e-posta adresi yazın."; HTTP 500 yok, müşteri sayısı 3 kalır |

TC-23, statik incelemede bulunan B9 için eklenmiştir.

### Elle denemede bulunan hata

Uygulama elle denenirken (29.12.2026, 14:42) yeni talep açma isteği sunucu hatası verdi. Durumu yeniden üreten test,
kod düzeltilmeden **önce** yazılmıştır.

| Test ID | Gereksinim | Tür | Ön koşul | Test verisi | Adımlar | Beklenen sonuç |
|---|---|---|---|---|---|---|
| TC-24 | FR-01, FR-11 | Uç durum, negatif | Yeni kayıt olan müşterinin oturumu açık; hesabı veritabanından silinmiş | Tablet, Samsung, Tab S9, "Şarj olmuyor" | Yeni talep formunu doldur → hesabı sil → Talebi aç | Giriş sayfası açılır; HTTP 500 yok, talep oluşmaz |

### İkinci incelemede bulunan hatalar

Proje teslimden önce bağımsız olarak yeniden incelendi. Açık bırakılan B5 ve yeni bulunan B11 için testler,
kod düzeltilmeden **önce** yazılmıştır.

| Test ID | Gereksinim | Tür | Ön koşul | Test verisi | Adımlar | Beklenen sonuç |
|---|---|---|---|---|---|---|
| TC-25 | FR-01 | Negatif | Ayşe Yılmaz girişli; SN-1001 kendi Lenovo ThinkPad E14 cihazına kayıtlı | Telefon, Apple, iPhone 15, SN-1001; sonra aynı seri numarasıyla Lenovo ThinkPad E14 | İki talebi sırayla açmayı dene | Birincisi: "Bu seri numarası başka bir cihaza kayıtlı: Lenovo ThinkPad E14.", talep açılmaz. İkincisi açılır |
| TC-26 | FR-03 | Sınır değer (biçim) | Teknisyen 1 girişli; SRV-2026-0006 "Atandı" | Tutar: `0.500` | Talebi aç → notu ve tutarı gir → Teklif ver | Teklif 0,50 TL olarak kaydedilir (500 TL olmaz) |

## 5. Regresyon

TC-01…TC-08, modül eklendikten sonra ve hatalar düzeltildikten sonra aynı test koduyla, aynı başlangıç verisiyle yeniden çalıştırılır.
Beklenen: modülden önceki sonuçların aynısı.

Kayıt ekranı eklendikten sonra TC-01…TC-18 aynı biçimde yeniden çalıştırılır.
Beklenen: 18 testin de PASS kalması.

Yeni arayüzden, TC-24…TC-26 düzeltmelerinden sonra ve teslim sürümünde bütün testler baştan çalıştırılır.
Beklenen: hepsinin PASS olması.

## 6. Kapsanan test türleri

| Tür | Testler |
|---|---|
| Normal | TC-01, TC-03, TC-06, TC-09 |
| Negatif / geçersiz girdi | TC-02, TC-04, TC-05, TC-06, TC-07, TC-12, TC-14, TC-15, TC-18, TC-20, TC-21, TC-22, TC-23, TC-24, TC-25 |
| Sınır değer / uç durum | TC-04, TC-10, TC-11, TC-16, TC-17, TC-21, TC-23, TC-24, TC-26 |
| Entegrasyon | TC-08, TC-13, TC-19 |
| Regresyon | TC-01…TC-08 (modülden sonra ve düzeltmelerden sonra), TC-01…TC-18 (kayıt ekranından sonra), bütün testler (yeni arayüzden sonra ve teslim sürümünde) |
