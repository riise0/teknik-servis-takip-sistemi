-- Teknik Servis ve Tamir Takip Sistemi - sorgular
-- schema.sql ve seed.sql çalıştırıldıktan sonra çalıştırılır.
-- Çalıştırma : psql -U postgres -d servis_final -f sql/queries.sql

SET client_encoding = 'UTF8';

-- Sorgu 1: Seçilen teknisyene atanmış açık servis talepleri
-- Seçilen teknisyen: Teknisyen 1 (e-posta adresiyle seçilir).
-- Açık talep: durumu "Teslim Edildi" ya da "Kapandı (Ret)" OLMAYAN talep.
SELECT st.talep_no,
       m.ad_soyad                AS musteri,
       c.marka || ' ' || c.model AS cihaz,
       st.durum,
       st.atama_zamani
FROM servis_talepleri st
JOIN teknisyenler t ON t.id = st.teknisyen_id
JOIN cihazlar     c ON c.id = st.cihaz_id
JOIN musteriler   m ON m.id = c.musteri_id
WHERE t.eposta = 'teknisyen1@example.com'
  AND st.durum NOT IN ('Teslim Edildi', 'Kapandı (Ret)')
ORDER BY st.atama_zamani;

-- Sorgu 2: Müşteri kararı bekleyen fiyat teklifleri
SELECT st.talep_no,
       m.ad_soyad                AS musteri,
       c.marka || ' ' || c.model AS cihaz,
       t.ad_soyad                AS teknisyen,
       tk.tutar                  AS tutar_tl,
       tk.teklif_zamani
FROM teklifler tk
JOIN servis_talepleri st ON st.id = tk.talep_id
JOIN cihazlar         c  ON c.id  = st.cihaz_id
JOIN musteriler       m  ON m.id  = c.musteri_id
JOIN teknisyenler     t  ON t.id  = st.teknisyen_id
WHERE tk.durum = 'Müşteri Bekleniyor'
ORDER BY tk.teklif_zamani;
