# paketlemesevkiyatmobil — 2026-12-24

## Bağlam
İstek: `paketlemevesevkiyat` (WPF) uygulamasının sevk ve sayım işlemleri için ayrı repoda, Android 14, "en hızlı" mobil uygulama.

## Yapılanlar

### 1. Repo açıldı
- **Yer:** `X:\Gitlab\fredericTr\paketlemesevkiyatmobil`, <https://gitlab.com/fredericTr/paketlemesevkiyatmobil> (push ile oluştu).
- **Komutlar:** `git init -b main; git remote add origin git@gitlab.com:fredericTr/paketlemesevkiyatmobil.git; git push -u origin main`
- **İçerik:** README (kapsam, masaüstü davranışı, prosedür dönüş kodları), `.gitignore`. Kod yok.
- **Commit:** `e3620db` — Proje acilisi: kapsam ve masaustu davranis ozeti

### 2. Ön inceleme
- **Temel alınabilecek proje:** `X:\Gitlab\Modasima\WarehouseMobil` (Kotlin, klasik View, jTDS, DataWedge köprüsü, Sentez MD5 girişi).
- **Hız ölçümü (23.12 ve 15.12 sayımları, `InsertedAt` farkları):** iki koli arası ortanca ~1,0-1,3 sn, en kısa ~0,8 sn; fiş 50'den 314 koliye çıkarken değişmiyor.
- **Dikkat:** iki prosedür de her okutmada fişin tüm kalemlerini güncelliyor; bu boyutta yavaşlama ölçülmedi.
- **Dikkat:** fiş no `Max(ReceiptNo)+1`, kilitsiz; iki terminal aynı anda yeni fiş açarsa aynı numara çıkabilir.

## Açık kalanlar / sonraki adım
- Kullanıcıdan: cihaz, okutma yeri, Wi-Fi durumu. Sonra yaklaşım seçimi → tasarım → plan → kod.
