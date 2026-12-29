"""Web katmanı. Başlatma: python -m uvicorn app.main:app"""
from urllib.parse import quote

from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.middleware.sessions import SessionMiddleware

from app import ayarlar, raporlar, servisler
from app.servisler import ServisHatasi
from app.veritabani import baglanti

app = FastAPI(
    title="Teknik Servis ve Tamir Takip Sistemi", docs_url=None, redoc_url=None, openapi_url=None
)
app.add_middleware(SessionMiddleware, secret_key=ayarlar.SECRET_KEY, same_site="lax")
app.mount("/static", StaticFiles(directory=ayarlar.KOK / "app" / "static"), name="static")
sablonlar = Jinja2Templates(directory=ayarlar.KOK / "app" / "templates")
sablonlar.env.filters["zaman"] = lambda z: z.strftime("%d.%m.%Y %H:%M") if z else "–"
sablonlar.env.filters["tl"] = lambda t: (
    f"{t:,.2f}".replace(",", " ").replace(".", ",").replace(" ", ".") + " TL"
)


class GirisGerekli(Exception):
    pass


class YetkiYok(Exception):
    pass


@app.exception_handler(GirisGerekli)
def giris_gerekli(request: Request, exc: GirisGerekli):
    return RedirectResponse("/giris", status_code=303)


@app.exception_handler(YetkiYok)
def yetki_yok(request: Request, exc: YetkiYok):
    return sayfa(request, "hata.html", 403, mesaj="Bu işlem için yetkiniz yok.")


def sayfa(request: Request, sablon: str, durum_kodu: int = 200, **veri):
    veri["kullanici"] = request.session.get("kullanici")
    return sablonlar.TemplateResponse(request, sablon, veri, status_code=durum_kodu)


def kullanici_al(request: Request, *roller):
    """Giriş yapmış kullanıcıyı döndürür. Rol verilmişse kullanıcının rolünü de kontrol eder."""
    k = request.session.get("kullanici")
    if not k:
        raise GirisGerekli
    with baglanti() as conn:
        gecerli = servisler.oturum_gecerli_mi(conn, k)
    if not gecerli:
        request.session.clear()
        raise GirisGerekli
    if roller and k["rol"] not in roller:
        raise YetkiYok
    return k


def talebe_don(talep_id: int, tur: str, mesaj: str):
    return RedirectResponse(f"/talepler/{talep_id}?{tur}={quote(mesaj)}", status_code=303)


def adim_calistir(talep_id: int, basari: str, islem, *degerler):
    """Süreç adımını tek bir veritabanı işleminde çalıştırır, sonucu talep sayfasında gösterir."""
    try:
        with baglanti() as conn:
            islem(conn, *degerler)
    except ServisHatasi as e:
        return talebe_don(talep_id, "hata", str(e))
    return talebe_don(talep_id, "bilgi", basari)


# --- Giriş -----------------------------------------------------------------


@app.get("/giris", response_class=HTMLResponse)
def giris_sayfasi(request: Request):
    return sayfa(request, "giris.html")


@app.post("/giris")
def giris(request: Request, eposta: str = Form(""), parola: str = Form("")):
    with baglanti() as conn:
        k = servisler.giris_yap(conn, eposta, parola)
    if k is None:
        return sayfa(request, "giris.html", 401, hata="E-posta ya da parola hatalı.", eposta=eposta)
    request.session.clear()
    request.session["kullanici"] = k
    return RedirectResponse("/", status_code=303)


@app.get("/kayit", response_class=HTMLResponse)
def kayit_sayfasi(request: Request):
    return sayfa(request, "kayit.html", form={})


@app.post("/kayit")
def kayit(
    request: Request,
    ad_soyad: str = Form(""),
    eposta: str = Form(""),
    telefon: str = Form(""),
    parola: str = Form(""),
    parola_tekrar: str = Form(""),
):
    try:
        with baglanti() as conn:
            k = servisler.musteri_kaydet(conn, ad_soyad, eposta, telefon, parola, parola_tekrar)
    except ServisHatasi as e:
        form = {"ad_soyad": ad_soyad, "eposta": eposta, "telefon": telefon}
        return sayfa(request, "kayit.html", 400, form=form, hata=str(e))
    request.session.clear()
    request.session["kullanici"] = k
    return RedirectResponse("/", status_code=303)


@app.post("/cikis")
def cikis(request: Request):
    request.session.clear()
    return RedirectResponse("/giris", status_code=303)


# --- Talepler --------------------------------------------------------------


@app.get("/", response_class=HTMLResponse)
def talep_listesi(request: Request):
    k = kullanici_al(request)
    with baglanti() as conn:
        talepler = servisler.talepleri_listele(conn, k)
    return sayfa(request, "talepler.html", talepler=talepler)


@app.get("/talepler/yeni", response_class=HTMLResponse)
def yeni_talep_sayfasi(request: Request):
    kullanici_al(request, "musteri")
    return sayfa(request, "yeni_talep.html", form={})


@app.post("/talepler/yeni")
def yeni_talep(
    request: Request,
    cihaz_turu: str = Form(""),
    marka: str = Form(""),
    model: str = Form(""),
    seri_no: str = Form(""),
    aciklama: str = Form(""),
):
    k = kullanici_al(request, "musteri")
    form = {
        "cihaz_turu": cihaz_turu,
        "marka": marka,
        "model": model,
        "seri_no": seri_no,
        "aciklama": aciklama,
    }
    try:
        with baglanti() as conn:
            talep_id = servisler.talep_ac(conn, k, **form)
    except ServisHatasi as e:
        return sayfa(request, "yeni_talep.html", 400, form=form, hata=str(e))
    return talebe_don(talep_id, "bilgi", "Servis talebiniz açıldı.")


@app.get("/talepler/{talep_id}", response_class=HTMLResponse)
def talep_detayi(request: Request, talep_id: int, bilgi: str = "", hata: str = ""):
    k = kullanici_al(request)
    try:
        with baglanti() as conn:
            t = servisler.talep_getir(conn, k, talep_id)
            teknisyenler = servisler.teknisyenleri_listele(conn)
    except ServisHatasi as e:
        return sayfa(request, "hata.html", 404, mesaj=str(e))
    return sayfa(request, "talep.html", t=t, teknisyenler=teknisyenler, bilgi=bilgi, hata=hata)


@app.post("/talepler/{talep_id}/ata")
def ata(request: Request, talep_id: int, teknisyen_id: int = Form(0)):
    k = kullanici_al(request, "gorevli")
    return adim_calistir(
        talep_id, "Talep teknisyene atandı.", servisler.teknisyene_ata, k, talep_id, teknisyen_id
    )


@app.post("/talepler/{talep_id}/teklif")
def teklif(
    request: Request, talep_id: int, inceleme_notu: str = Form(""), tutar: str = Form("")
):
    k = kullanici_al(request, "teknisyen")
    return adim_calistir(
        talep_id, "Fiyat teklifi gönderildi.", servisler.teklif_ver, k, talep_id, inceleme_notu, tutar
    )


@app.post("/talepler/{talep_id}/kabul")
def kabul(request: Request, talep_id: int):
    k = kullanici_al(request, "musteri")
    return adim_calistir(
        talep_id, "Teklifi kabul ettiniz.", servisler.teklife_karar_ver, k, talep_id, True
    )


@app.post("/talepler/{talep_id}/ret")
def ret(request: Request, talep_id: int):
    k = kullanici_al(request, "musteri")
    return adim_calistir(
        talep_id, "Teklifi reddettiniz, talep kapandı.", servisler.teklife_karar_ver, k, talep_id, False
    )


@app.post("/talepler/{talep_id}/onarim-baslat")
def onarim_baslat(request: Request, talep_id: int):
    k = kullanici_al(request, "teknisyen")
    return adim_calistir(talep_id, "Onarım başladı.", servisler.onarimi_baslat, k, talep_id)


@app.post("/talepler/{talep_id}/onarim-tamamla")
def onarim_tamamla(request: Request, talep_id: int):
    k = kullanici_al(request, "teknisyen")
    return adim_calistir(talep_id, "Onarım tamamlandı.", servisler.onarimi_tamamla, k, talep_id)


@app.post("/talepler/{talep_id}/teslim")
def teslim(request: Request, talep_id: int):
    k = kullanici_al(request, "gorevli")
    return adim_calistir(talep_id, "Cihaz teslim edildi.", servisler.teslim_et, k, talep_id)


# --- Rapor (final modülü) --------------------------------------------------


@app.get("/rapor", response_class=HTMLResponse)
def rapor(request: Request, baslangic: str = "", bitis: str = "", durum: str = ""):
    kullanici_al(request, "gorevli")
    veri = {
        "filtre": {"baslangic": baslangic, "bitis": bitis, "durum": durum},
        "durumlar": raporlar.DURUMLAR,
    }
    try:
        with baglanti() as conn:
            veri["talepler"] = raporlar.talepleri_filtrele(conn, baslangic, bitis, durum)
    except ServisHatasi as e:
        return sayfa(request, "rapor.html", 400, talepler=None, hata=str(e), **veri)
    return sayfa(request, "rapor.html", **veri)
