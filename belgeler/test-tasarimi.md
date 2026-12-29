# Dinamik Test Tasarımı

Beklenen sonuçlar testler çalıştırılmadan **önce** yazılmıştır (Git geçmişinden görülebilir).
Gerçek sonuçlar ve kanıtlar `kanit/` klasöründedir.

**Ortak ön koşul:** Her testten önce `servis_test` veritabanı silinip `schema.sql` ve `seed.sql`
ile yeniden kurulur; böylece her test aynı başlangıç verisiyle başlar. Testler gerçek uygulamayı
gerçek PostgreSQL üzerinde, Chrome tarayıcısıyla kullanır. Bütün demo parolaları `demo1234`.

## 1. Mevcut işlevler (modülden önce ve sonra çalıştırılır: regresyon)

| Test ID | Gereksinim | Tür | Ön koşul | Test verisi | Adımlar | Beklenen sonuç |
|---|---|---|---|---|---|---|
| TC-01 | FR-01 | Normal | Ayşe Yılmaz (müşteri) girişli | Laptop, Acer, Aspire 5, SN-TEST-01, "Fan sesi yüksek" | Yeni talep → formu doldur → Talebi aç | Talep `SRV-<yıl>-0010` numarasıyla açılır, durumu "Açıldı" |
| TC-02 | FR-01 | Negatif | Ayşe Yılmaz girişli | Marka: yalnızca boşluk; diğer alanlar dolu | Yeni talep → formu doldur → Talebi aç | "Marka boş bırakılamaz." mesajı; talep sayısı 9 kalır |
| TC-03 | FR-02 | Normal | Zeynep Arslan (görevli) girişli; SRV-2026-0007 "Açıldı" | Teknisyen: Burak Şahin | Talebi aç → teknisyeni seç → Teknisyene ata | Durum "Atandı"; teknisyen Burak Şahin, atayan Zeynep Arslan, atama zamanı dolu |
| TC-04 | FR-03 | Sınır değer, negatif | Can Öztürk (teknisyen) girişli; SRV-2026-0006 "Atandı" | Tutar: 0 ve ardından 0,01 | Talebi aç → notu ve 0 tutarını gir → Teklif ver; sonra 0,01 ile tekrarla | 0: "Tutar sıfırdan büyük olmalıdır.", durum "Atandı" kalır. 0,01: teklif kaydedilir, durum "Teklif Verildi", teklif "Müşteri Bekleniyor" |
| TC-05 | FR-06, BR-01 | Negatif | Can Öztürk girişli; SRV-2026-0004 teklifi "Müşteri Bekleniyor" | – | Talebi aç → Onarımı başlat | "Teklif kabul edilmeden onarım başlayamaz." mesajı; durum "Teklif Verildi" kalır |
| TC-06 | FR-05, FR-06 | Normal, negatif | Mehmet Kaya (müşteri) girişli; SRV-2026-0004 teklifi bekliyor | – | Teklifi reddet; sonra teknisyen olarak onarım başlatma isteği gönder | Teklif "Reddedildi", talep "Kapandı (Ret)", karar zamanı dolu; onarım isteği reddedilir, durum değişmez |
| TC-07 | FR-04 | Negatif (yetki) | Elif Demir (müşteri) girişli; SRV-2026-0004 Mehmet Kaya'nın | – | Başka müşterinin talebini aç; kabul isteği gönder | "Talep bulunamadı."; teklif "Müşteri Bekleniyor" kalır |
| TC-08 | FR-01…FR-04, FR-06…FR-08 | Entegrasyon | Başlangıç verisi | Telefon, Nokia, G42, "Şarj olmuyor"; teklif 1250,50 | Müşteri talep açar → görevli atar → teknisyen teklif verir → müşteri kabul eder → teknisyen onarımı başlatır ve tamamlar → görevli teslim eder | Son durum "Teslim Edildi"; teklif "Kabul Edildi"; tutar 1250,50; atama, karar, tamamlanma ve teslim zamanları dolu |
