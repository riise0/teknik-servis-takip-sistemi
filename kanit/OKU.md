# Kanıt klasörleri

Her klasörde ekran görüntüleri (Test ID ile adlandırılmış), `sonuclar.json`, `pytest-ciktisi.txt` ve sunucu kaydı vardır.

| Klasör | Ne zaman | Sonuç |
|---|---|---|
| `1-modul-oncesi` | Yeni modül eklenmeden önce | 8 PASS |
| `2-modul-sonrasi` | Rapor modülünden sonra | 15 PASS, 3 FAIL (TC-16, TC-17, TC-18) |
| `3-duzeltme-sonrasi` | Üç hata düzeltildikten sonra | 18 PASS |
| `4-kayit-sonrasi` | Kayıt ekranından sonra | 23 PASS |
| `5-son-surum` | Hazır hesaplar yenilendikten sonra | 23 PASS |
| `6-oturum-hatasi` | Elle denemede bulunan hata, düzeltmeden önce | 1 FAIL (TC-24) |
| `7-yeni-arayuz` | Yeni arayüz ve TC-24 düzeltmesinden sonra | 24 PASS |
| `8-ikinci-inceleme` | İkinci inceleme bulguları, düzeltmeden önce | 2 FAIL (TC-25, TC-26) |
| `9-ikinci-duzeltme` | Bu iki hata düzeltildikten sonra | 26 PASS |
| `10-teslim` | Teslim edilen sürüm | 26 PASS |
| `acik-hata` | SERVIS-51'in ilk kez görüldüğü ekran | – |
| `statik` | Bandit ve Ruff çıktıları, B4, B6, B10 kontrolleri | – |

Not: `2-modul-sonrasi/sonuclar.json` içinde TC-15'in gerçek sonucunda hata mesajı yerine "Temizle" yazar. Test
doğrudur, yalnızca kayıt metni yanlış satırdan alınmıştır; mesaj ekran görüntüsünde görülür. Sonraki turlarda düzeltildi.
