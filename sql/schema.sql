-- Teknik Servis ve Tamir Takip Sistemi - veritabanı şeması
-- Veritabanı : PostgreSQL 17
-- Çalıştırma : psql -U postgres -d servis_final -f sql/schema.sql

SET client_encoding = 'UTF8';
SET client_min_messages = warning;

-- Dosya tekrar çalıştırılabilsin diye önce eski tablolar silinir.
DROP TABLE IF EXISTS teklifler, servis_talepleri, cihazlar,
                     teknisyenler, servis_gorevlileri, musteriler;

-- Final: kullanıcı girişi için üç kullanıcı tablosuna parola_ozeti eklendi (parola açık yazılmaz).

-- 1) Müşteriler
CREATE TABLE musteriler (
    id        SERIAL PRIMARY KEY,
    ad_soyad  VARCHAR(100) NOT NULL,
    eposta    VARCHAR(150) NOT NULL UNIQUE,
    telefon   VARCHAR(20),
    parola_ozeti  VARCHAR(200) NOT NULL
);

-- 2) Servis görevlileri (talebi teknisyene atar, cihazı teslim eder)
CREATE TABLE servis_gorevlileri (
    id        SERIAL PRIMARY KEY,
    ad_soyad  VARCHAR(100) NOT NULL,
    eposta    VARCHAR(150) NOT NULL UNIQUE,
    parola_ozeti  VARCHAR(200) NOT NULL
);

-- 3) Teknisyenler (inceler, teklif hazırlar, onarır)
CREATE TABLE teknisyenler (
    id        SERIAL PRIMARY KEY,
    ad_soyad  VARCHAR(100) NOT NULL,
    eposta    VARCHAR(150) NOT NULL UNIQUE,
    parola_ozeti  VARCHAR(200) NOT NULL
);

-- 4) Cihazlar: her cihaz bir müşteriye aittir.
CREATE TABLE cihazlar (
    id          SERIAL PRIMARY KEY,
    musteri_id  INTEGER      NOT NULL REFERENCES musteriler (id),
    cihaz_turu  VARCHAR(50)  NOT NULL,
    marka       VARCHAR(50)  NOT NULL,
    model       VARCHAR(100) NOT NULL,
    seri_no     VARCHAR(50)  UNIQUE
);

-- 5) Servis talepleri (FR-01, FR-02, FR-06, FR-07, FR-08)
--    Her talep tek bir cihaz içindir (V-01) ve tek bir teknisyene atanır (V-02).
CREATE TABLE servis_talepleri (
    id                 SERIAL PRIMARY KEY,
    talep_no           VARCHAR(20) NOT NULL UNIQUE,
    cihaz_id           INTEGER     NOT NULL REFERENCES cihazlar (id),
    teknisyen_id       INTEGER     REFERENCES teknisyenler (id),
    atayan_gorevli_id  INTEGER     REFERENCES servis_gorevlileri (id),
    ariza_aciklamasi   TEXT        NOT NULL,
    durum              VARCHAR(20) NOT NULL DEFAULT 'Açıldı'
                       CHECK (durum IN ('Açıldı', 'Atandı', 'Teklif Verildi', 'Onarımda',
                                        'Onarım Tamamlandı', 'Teslim Edildi', 'Kapandı (Ret)')),
    acilma_zamani      TIMESTAMP   NOT NULL DEFAULT CURRENT_TIMESTAMP,
    atama_zamani       TIMESTAMP,
    tamamlanma_zamani  TIMESTAMP,
    teslim_zamani      TIMESTAMP,

    -- FR-02: talep atanmışsa teknisyen, atayan görevli ve atama zamanı dolu olmalıdır.
    CONSTRAINT atama_bilgisi_tam
        CHECK (durum = 'Açıldı'
            OR (teknisyen_id IS NOT NULL
                AND atayan_gorevli_id IS NOT NULL
                AND atama_zamani IS NOT NULL)),

    -- FR-07, FR-08: onarım tamamlandıysa tamamlanma zamanı, teslim edildiyse teslim zamanı dolu olmalıdır.
    CONSTRAINT tamamlanma_zamani_dolu
        CHECK (durum NOT IN ('Onarım Tamamlandı', 'Teslim Edildi') OR tamamlanma_zamani IS NOT NULL),
    CONSTRAINT teslim_zamani_dolu
        CHECK (durum <> 'Teslim Edildi' OR teslim_zamani IS NOT NULL)
);

-- 6) Fiyat teklifleri (FR-03, FR-04, FR-05)
--    talep_id UNIQUE: her talep için tek teklif hazırlanır (V-03).
CREATE TABLE teklifler (
    id             SERIAL PRIMARY KEY,
    talep_id       INTEGER        NOT NULL UNIQUE REFERENCES servis_talepleri (id),
    inceleme_notu  TEXT           NOT NULL,
    tutar          NUMERIC(10, 2) NOT NULL CHECK (tutar > 0),
    durum          VARCHAR(20)    NOT NULL DEFAULT 'Müşteri Bekleniyor'
                   CHECK (durum IN ('Müşteri Bekleniyor', 'Kabul Edildi', 'Reddedildi')),
    teklif_zamani  TIMESTAMP      NOT NULL DEFAULT CURRENT_TIMESTAMP,
    karar_zamani   TIMESTAMP,

    -- FR-04, FR-05: karar verilmişse karar zamanı dolu, verilmemişse boş olmalıdır.
    CONSTRAINT karar_zamani_tutarli
        CHECK ((durum = 'Müşteri Bekleniyor' AND karar_zamani IS NULL)
            OR (durum <> 'Müşteri Bekleniyor' AND karar_zamani IS NOT NULL))
);

-- İş kuralı BR-01 (FR-06): Teklif kabul edilmeden onarım başlayamaz.
-- Kural iki tabloya baktığı için CHECK ile yazılamaz; bu yüzden trigger kullanıldı.
-- Talep "Onarımda", "Onarım Tamamlandı" ya da "Teslim Edildi" yapılmak istendiğinde
-- o talebin kabul edilmiş bir teklifi yoksa işlem hata verir ve durum değişmez.
CREATE OR REPLACE FUNCTION onarim_kuralini_kontrol_et()
RETURNS trigger AS $$
BEGIN
    IF NEW.durum IN ('Onarımda', 'Onarım Tamamlandı', 'Teslim Edildi')
       AND NOT EXISTS (SELECT 1 FROM teklifler
                       WHERE talep_id = NEW.id AND durum = 'Kabul Edildi') THEN
        RAISE EXCEPTION 'Teklif kabul edilmeden onarım başlayamaz (talep %).', NEW.talep_no;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_onarim_kurali
BEFORE INSERT OR UPDATE OF durum ON servis_talepleri
FOR EACH ROW EXECUTE FUNCTION onarim_kuralini_kontrol_et();

-- BR-01'in devamı: müşteri kararını verdikten sonra teklif değiştirilemez ve silinemez.
-- Böylece onarım başladıktan sonra teklif "Reddedildi" yapılarak kural bozulamaz.
CREATE OR REPLACE FUNCTION karar_verilmis_teklifi_koru()
RETURNS trigger AS $$
BEGIN
    IF OLD.durum <> 'Müşteri Bekleniyor' THEN
        RAISE EXCEPTION 'Karar verilmiş teklif değiştirilemez (talep id %).', OLD.talep_id;
    END IF;
    IF TG_OP = 'DELETE' THEN
        RETURN OLD;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_teklif_korumasi
BEFORE UPDATE OR DELETE ON teklifler
FOR EACH ROW EXECUTE FUNCTION karar_verilmis_teklifi_koru();

-- İki sorgunun filtrelediği sütunlar için indeksler (NFR-01)
CREATE INDEX idx_talepler_teknisyen ON servis_talepleri (teknisyen_id);
CREATE INDEX idx_teklifler_durum    ON teklifler (durum);

-- Final modülü: rapor filtresinin kullandığı sütunlar (FR-09)
CREATE INDEX idx_talepler_acilma ON servis_talepleri (acilma_zamani, durum);
