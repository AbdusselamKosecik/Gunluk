# sevkiyat — 2026-11-30

## Yapılanlar

### Uygulama logosu (13:10)
- **Neden:** Kullanıcı: "tüm desktop ve mobil uygulamalara repository bazlı farklı logo".
- **Ne yapıldı:** Avalonia varsayılan logosu yerine Modfex/Selvedge işareti dili: yuvarlak kare, degrade, solda kumaş kenarı şerit (#E0913A, #DC4A3F), ortada "SV" (Segoe UI Bold, #FCEEDD); bu uygulamanın rengi #4B4FC4→#25276E. `Assets/uygulama.ico` (16–256), MainWindow `Icon`, Desktop csproj `ApplicationIcon`, Android `Icon.png` (400). `avalonia-logo.ico` silindi. Üretici: Pillow betiği (scratchpad `logo/logo.py`, renk tablosu 10 uygulama için günlüklerde).
- **Doğrulama:** Desktop derlemesi 0 hata. **Commit:** `2c7de50` (push: main).
