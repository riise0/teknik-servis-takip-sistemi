-- Teknik Servis ve Tamir Takip Sistemi - örnek veriler
-- schema.sql çalıştırıldıktan sonra çalıştırılır.
-- Çalıştırma : psql -U postgres -d servis_final -f sql/seed.sql
--
-- Veriler sürecin gerçek sırasıyla eklenir: talep açılır, teknisyene atanır, teklif
-- hazırlanır, müşteri karar verir, onarım yapılır, cihaz teslim edilir.

SET client_encoding = 'UTF8';

-- Dosya tekrar çalıştırılabilsin diye tablolar boşaltılır, numaralar 1'den başlar.
TRUNCATE teklifler, servis_talepleri, cihazlar,
         teknisyenler, servis_gorevlileri, musteriler RESTART IDENTITY;

-- Demo parolaları (PBKDF2-SHA256 özeti saklanır): servisgorevlisi1 ve teknisyen1 için 123456789,
-- diğer örnek kullanıcılar için demo1234.
INSERT INTO musteriler (ad_soyad, eposta, telefon, parola_ozeti) VALUES
    ('Ayşe Yılmaz', 'ayse.yilmaz@example.com', '0500 000 00 01',
        'pbkdf2_sha256$200000$7683674f7cf66bb37a1c84e172ee1131$2c33316a3711629c372c1b6b86c939ec3d8094ba3abebdfda79f29dd3a2beace'),   -- id 1
    ('Mehmet Kaya', 'mehmet.kaya@example.com', '0500 000 00 02',
        'pbkdf2_sha256$200000$054f44157832ded3b4205165a09961c1$5ec7ccc7638146df252d1ce852ebdbf11216fb92d9f21ea89a5cae2d581fcd41'),   -- id 2
    ('Elif Demir',  'elif.demir@example.com',  '0500 000 00 03',
        'pbkdf2_sha256$200000$f554c06a2c622575d39a8927bfed458a$ee3c4648d477c5ad166e0217dbe209b1c090e0950e59a14a36de88dc00c9bc0e');   -- id 3

INSERT INTO servis_gorevlileri (ad_soyad, eposta, parola_ozeti) VALUES
    ('Servis Görevlisi 1', 'servisgorevlisi1@example.com',
        'pbkdf2_sha256$200000$7a0c6043137c8efb709b41b344c19482$640b3bc21570257e6f1456359891362a0e17dabe912277aa7ce2821106c622d5'),   -- id 1
    ('Hakan Çelik',   'hakan.celik@example.com',
        'pbkdf2_sha256$200000$ad9579d9b42cd7935e206f095a371f97$53202cad298db7c57246ea1f140bec87fa4c61914d48e97185d63611b2bfd05f');   -- id 2

INSERT INTO teknisyenler (ad_soyad, eposta, parola_ozeti) VALUES
    ('Teknisyen 1',  'teknisyen1@example.com',
        'pbkdf2_sha256$200000$fa3dca14e448694bd594252cd8429485$764af0bb9b42107e50769241bd1db0041063c054fdde6f0082fac02c63b2e42b'),   -- id 1
    ('Burak Şahin', 'burak.sahin@example.com',
        'pbkdf2_sha256$200000$33fc3ae2933f59ce49efda30c5866d2a$9db2068022bb1399aa7171700015aafb412b68ebf501a99dc0f550f3880896b8'),   -- id 2
    ('Deniz Aydın', 'deniz.aydin@example.com',
        'pbkdf2_sha256$200000$ec19a93b23dfa6fe7ce5a89d98d0cf56$04cb2dcec553a6e08b34970b364171db2853767cbe85361d88b7c196f9aa314a');   -- id 3

INSERT INTO cihazlar (musteri_id, cihaz_turu, marka, model, seri_no) VALUES
    (1, 'Laptop',  'Lenovo',  'ThinkPad E14',  'SN-1001'),          -- id 1
    (1, 'Telefon', 'Samsung', 'Galaxy A54',    'SN-1002'),          -- id 2
    (2, 'Laptop',  'HP',      'Pavilion 15',   'SN-1003'),          -- id 3
    (2, 'Yazıcı',  'Canon',   'PIXMA G3411',   'SN-1004'),          -- id 4
    (3, 'Tablet',  'Apple',   'iPad 9',        'SN-1005'),          -- id 5
    (3, 'Telefon', 'Xiaomi',  'Redmi Note 12', 'SN-1006'),          -- id 6
    (1, 'Monitör', 'LG',      '24MP400',       'SN-1007'),          -- id 7
    (2, 'Laptop',  'Asus',    'VivoBook 15',   'SN-1008'),          -- id 8
    (3, 'Laptop',  'Dell',    'Inspiron 15',   'SN-1009');          -- id 9

-- Adım 1 (FR-01): Müşteriler servis talebi açar. Durum kendiliğinden "Açıldı" olur.
INSERT INTO servis_talepleri (talep_no, cihaz_id, ariza_aciklamasi, acilma_zamani) VALUES
    ('SRV-2026-0001', 1, 'Açılmıyor, şarj ışığı yanıp sönüyor.',       '2026-12-01 09:00'),
    ('SRV-2026-0002', 2, 'Ekran kırık, dokunmatik çalışmıyor.',        '2026-12-01 10:30'),
    ('SRV-2026-0003', 3, 'Aşırı ısınıyor ve kendiliğinden kapanıyor.', '2026-12-02 09:15'),
    ('SRV-2026-0004', 4, 'Kâğıt sıkıştırıyor, baskı soluk çıkıyor.',   '2026-12-02 14:00'),
    ('SRV-2026-0005', 5, 'Batarya çok hızlı bitiyor.',                 '2026-12-03 11:00'),
    ('SRV-2026-0006', 6, 'Şarj soketi temassızlık yapıyor.',           '2026-12-04 09:45'),
    ('SRV-2026-0007', 7, 'Görüntüde dikey çizgiler var.',              '2026-12-05 16:20'),
    ('SRV-2026-0008', 8, 'Klavyede bazı tuşlar basmıyor.',             '2026-12-03 13:10'),
    ('SRV-2026-0009', 9, 'Ekran menteşesi kırık.',                     '2026-12-04 15:30');

-- Adım 2 (FR-02): Servis görevlisi talepleri teknisyenlere atar.
-- 7 numaralı talep atanmadan "Açıldı" durumunda bekler.
UPDATE servis_talepleri
SET teknisyen_id = 1, atayan_gorevli_id = 1, durum = 'Atandı',
    atama_zamani = acilma_zamani + INTERVAL '1 hour'
WHERE id IN (1, 3, 4, 6);

UPDATE servis_talepleri
SET teknisyen_id = 2, atayan_gorevli_id = 1, durum = 'Atandı',
    atama_zamani = acilma_zamani + INTERVAL '1 hour'
WHERE id IN (2, 5);

UPDATE servis_talepleri
SET teknisyen_id = 3, atayan_gorevli_id = 2, durum = 'Atandı',
    atama_zamani = acilma_zamani + INTERVAL '1 hour'
WHERE id IN (8, 9);

-- Adım 3 (FR-03): Teknisyenler cihazı inceler ve fiyat teklifi hazırlar.
-- Teklifin durumu kendiliğinden "Müşteri Bekleniyor" olur.
-- 6 numaralı talep için henüz teklif hazırlanmamıştır.
INSERT INTO teklifler (talep_id, inceleme_notu, tutar, teklif_zamani) VALUES
    (1, 'Şarj devresi arızalı; devre onarımı gerekiyor.',            1500.00, '2026-12-01 13:00'),
    (2, 'Ekran paneli komple değişmeli.',                            4200.00, '2026-12-01 15:00'),
    (3, 'Fan arızalı; fan değişecek, termal macun yenilenecek.',     2750.00, '2026-12-02 13:30'),
    (4, 'Kâğıt besleme makarası aşınmış; kafa temizliği gerekli.',    900.00, '2026-12-03 10:00'),
    (5, 'Batarya ömrünü tamamlamış; batarya değişimi gerekiyor.',    3100.00, '2026-12-03 16:00'),
    (8, 'Klavye sıvı teması görmüş; klavye değişecek.',              1200.00, '2026-12-03 17:00'),
    (9, 'Menteşe ve arka kapak değişimi gerekiyor.',                 5400.00, '2026-12-05 10:00');

UPDATE servis_talepleri SET durum = 'Teklif Verildi' WHERE id IN (1, 2, 3, 4, 5, 8, 9);

-- Adım 4 (FR-04, FR-05): Müşteri kararı.
-- 4, 5 ve 9 numaralı taleplerin teklifleri hâlâ müşteri kararı bekliyor.
UPDATE teklifler
SET durum = 'Kabul Edildi', karar_zamani = teklif_zamani + INTERVAL '2 hours'
WHERE talep_id IN (1, 3, 8);

UPDATE teklifler
SET durum = 'Reddedildi', karar_zamani = teklif_zamani + INTERVAL '3 hours'
WHERE talep_id = 2;

UPDATE servis_talepleri SET durum = 'Kapandı (Ret)' WHERE id = 2;

-- Adım 5 (FR-06, FR-07): Teklifi kabul edilen taleplerde onarım başlar ve tamamlanır.
UPDATE servis_talepleri SET durum = 'Onarımda' WHERE id IN (1, 3, 8);

UPDATE servis_talepleri
SET durum = 'Onarım Tamamlandı', tamamlanma_zamani = atama_zamani + INTERVAL '2 days'
WHERE id IN (1, 8);

-- Adım 6 (FR-08): Onarımı biten cihaz müşteriye teslim edilir.
UPDATE servis_talepleri
SET durum = 'Teslim Edildi', teslim_zamani = tamamlanma_zamani + INTERVAL '3 hours'
WHERE id = 1;

-- Örnek verinin son durumu
--   Talep           Durum               Teknisyen      Teklif
--   SRV-2026-0001   Teslim Edildi       Teknisyen 1     Kabul Edildi
--   SRV-2026-0002   Kapandı (Ret)       Burak Şahin    Reddedildi
--   SRV-2026-0003   Onarımda            Teknisyen 1     Kabul Edildi
--   SRV-2026-0004   Teklif Verildi      Teknisyen 1     Müşteri Bekleniyor
--   SRV-2026-0005   Teklif Verildi      Burak Şahin    Müşteri Bekleniyor
--   SRV-2026-0006   Atandı              Teknisyen 1     (teklif yok)
--   SRV-2026-0007   Açıldı              (atanmadı)     (teklif yok)
--   SRV-2026-0008   Onarım Tamamlandı   Deniz Aydın    Kabul Edildi
--   SRV-2026-0009   Teklif Verildi      Deniz Aydın    Müşteri Bekleniyor
