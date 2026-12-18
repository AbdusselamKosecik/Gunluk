# toplanti — 2026-12-18

## Bağlam
Yeni proje. Şirket içi ve müşteri toplantılarında (yarısı odada, yarısı Meet/Teams) konuşulan konular ve üstlenilen işlerin yapılıp yapılmadığı izlenemiyor. Hedef: kayıt, kişilere ayrılmış metin, yapay zeka özeti ve kararlar; işleri toplantı sahibi atar.

## Yapılanlar

### 1. Tasarım
- **Neden:** Kod yazmadan önce ne istendiği ve kayıt yöntemi netleşsin.
- **Ne yapıldı:** Üç yol karşılaştırıldı (kendi kaydedicimiz, hazır bot hizmeti, her şey şirket içinde). Tasarım yazıldı, bağımsız gözden geçirildi, kullanıcı onayladı.
- **Dokunulan dosyalar:** `docs/superpowers/specs/2026-12-18-toplanti-kaydi-design.md`
- **Komutlar:** `git init -b main`, `git remote add origin git@gitlab.com:modasima/toplanti.git`, `git push -u origin main` (GitLab özel depoyu ilk push'ta kendisi açtı)
- **Sonuç / doğrulama:** Depo özel; anonim API isteği 404.
- **Commit:** `698b32c` — Toplantı kaydı, raporu ve iş takibi: onaylanan tasarım

### 2. Aşama 1 iş planı
- **Neden:** Rapor ve takip, kaydedici ve bot olmadan da işe yarar (ses dosya olarak yüklenir).
- **Ne yapıldı:** 13 görev: iskelet, kişiler, toplantı/izin, ses yükleme, yazıya dökme, işleme hattı, Claude raporu, rapor kaydı, atama/bildirim, silme, ekranlar, kurulum, gerçek kayıtla kabul.
- **Dokunulan dosyalar:** `docs/superpowers/plans/2026-12-18-asama-1-rapor-ve-takip.md`
- **Sonuç / doğrulama:** Plan yazıldı, kullanıcı onayı bekliyor. Kod yok.
- **Commit:** `3c4e2d4` — Aşama 1 iş planı

## Kararlar
- Kayıt yöntemi: kendi kaydedicimiz + toplantıya giren kendi botumuz (kullanıcı). Bot en son aşama; adı "Modasima Kayıt", engeli aşmaya çalışmaz.
- Google Meet Media API 15.01.2027'de kapanıyor, Teams yöneticileri dış botları engelleyebiliyor: bot tek yol olamaz.
- İşleri toplantı sahibi atar; yapay zeka yalnız aday çıkarır. Herkes yalnız kendi toplantılarını görür, yönetici hepsini (kullanıcı).
- Ses izi saklanmaz (biyometrik veri, ayrı rıza ister). Ses 90 gün sonra silinir. Gün sonu özeti 18.30.
- .NET 10 + kendi SQL Server veritabanı; `ik` projesinin yapısı örnek alınır. Port 8097 önerisi.
- Yazıya dökme adayları: Soniox (`stt-async-v6`) ve ElevenLabs (`scribe_v2`). Seçim gerçek şirket içi kayıtla yapılacak.

## Açık kalanlar / sonraki adım
- Kullanıcı planı onaylayacak ve çalışma biçimini seçecek.
- Kullanıcıdan: Soniox, ElevenLabs, Claude anahtarları; izinli bir şirket içi kayıt ve o toplantının karar/iş listesi.
- KVKK aydınlatma metni (ses ve metnin yurt dışına gidişi) hukukçuda hazırlanacak.
- Aşama 2 (Windows kaydedicisi) ve Aşama 3 (bot) ayrı planlanacak.
