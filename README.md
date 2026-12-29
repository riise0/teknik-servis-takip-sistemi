# Teknik Servis ve Tamir Takip Sistemi

SE 342 – Software Validation and Testing, Final Projesi
Kutay Metin – 230706033 (bireysel)

Müşteri arızalı cihazı için talep açar, servis görevlisi talebi teknisyene atar, teknisyen fiyat
teklifi verir. Müşteri kabul ederse onarım yapılıp cihaz teslim edilir, reddederse talep kapanır.
**Teklif kabul edilmeden onarım başlayamaz (BR-01).**

**Yeni modül – filtreli raporlama (FR-09, FR-10):** Servis görevlisi talepleri açılma tarihi aralığı
ve duruma göre birlikte filtreler; listeyi ve kayıt sayısını görür. Eşleşme yoksa 0 gösterilir.

**Müşteri kaydı (FR-11):** Müşteri giriş sayfasındaki "Kayıt ol" bağlantısıyla kendi hesabını oluşturur.
Servis görevlisi ve teknisyen hesapları sistemde zaten kayıtlıdır.

- Tanıtım videosu: https://youtu.be/2LqBlWqFQbQ
- Jira: https://kutaym17.atlassian.net/browse/SERVIS

## Kurulum

Gerekenler: Python 3.12+, PostgreSQL 15+ (geliştirme ve testler: Python 3.14, PostgreSQL 17).

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
copy .env.example .env
```

`.env` dosyasını açıp `PAROLA` yerine kendi PostgreSQL parolanızı yazın. Sonra:

```powershell
.venv\Scripts\python kur.py
.venv\Scripts\python -m uvicorn app.main:app
```

Tarayıcıda http://127.0.0.1:8000 adresini açın. `kur.py` veritabanını oluşturur, `sql/schema.sql` ve
`sql/seed.sql` dosyalarını çalıştırır; yeniden çalıştırılırsa veriler başlangıç hâline döner.
`python kur.py --bos` örnek müşteri ve talepler olmadan, yalnızca `servisgorevlisi1` ve `teknisyen1` hesaplarıyla kurar.

## Demo kullanıcılar

| Rol | E-posta |
|---|---|
| Müşteri | ayse.yilmaz@example.com, mehmet.kaya@example.com, elif.demir@example.com |
| Servis görevlisi | servisgorevlisi1@example.com, hakan.celik@example.com |
| Teknisyen | teknisyen1@example.com, burak.sahin@example.com, deniz.aydin@example.com |

Parola: `servisgorevlisi1` ve `teknisyen1` için `123456789`, diğerleri için `demo1234`. Bütün kişiler hayalîdir.

## Testler

Testler uygulamayı ayrı bir veritabanında (`servis_test`) başlatır ve bilgisayardaki Chrome ile
kullanır. Ekran görüntüleri ve sonuçlar `kanit/<TUR>/` klasörüne yazılır.

```powershell
.venv\Scripts\python kur.py --test
$env:TUR = "deneme"; .venv\Scripts\python -m pytest -v
```

## Klasörler

| Yer | İçerik |
|---|---|
| `app/servisler.py` | FR-01…FR-08 ve FR-11 iş kuralları |
| `app/raporlar.py` | Yeni modül: filtreli raporlama |
| `app/main.py`, `app/templates/` | Web sayfaları |
| `sql/` | Veritabanı şeması, örnek veri, vizedeki iki sorgu |
| `belgeler/` | Gereksinimler, diyagramlar, test tasarımı, statik inceleme |
| `tests/` | TC-01…TC-26 otomatik testleri ve NFR ölçümü |
| `kanit/` | Test sonuçları ve ekran görüntüleri |
