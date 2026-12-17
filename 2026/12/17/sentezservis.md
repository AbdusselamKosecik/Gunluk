# sentezservis — 2026-12-17

## Yapılanlar

### 1. Stok Devir Hızı panosu Superset'e kuruldu
- **Neden:** Kullanıcı msr.uzmanadres.com'a kurulmasını, eskinin silinmesini istedi.
- **Ne yapıldı:** `python -X utf8 olustur.py` ile ZIP yeniden üretildi. Tarayıcıdaki açık yönetici oturumuyla API: eski pano (id 4) ve 29 grafiği DELETE; `POST /api/v1/dashboard/import/` (overwrite=true, passwords = `databases/SentezCore2026_Modasima.yaml` için superset_okur şifresi, şifre dosyası `~/superset_okur_sifre.txt`). Yeni pano id 5, `/superset/dashboard/modasima-stok-devir-hizi/`.
- **Not:** Yerel http sunucusundan fetch, Chrome özel ağ engeline takıldı; dosya geçici bir file input'a yüklenip JS ile okundu.
- **Sonuç:** 4 sekme açıldı, hata kutusu yok; Stok 1.040.991, devir 0,14, sevk bazlı devir 0,92.
- **Commit:** README durum + ZIP.
