# YazilimciEvi — 2026-12-23

## Bağlam
Canlıda `1e50dcc` vardı. Kullanıcı: "eksikleri çıkarıp yapar mısın". Kod, ekranlar ve canlının (salt okunur) durumu tarandı, bulunan eksikler tek turda yapıldı.

## Yapılanlar

### 1. Eksik taraması ve kapatılması
- **Neden:** Proje tamamlanamıyordu (uç nokta var, ekran yok), kimse şifresini değiştiremiyordu, kimseye haber gitmiyordu, telefonda menü yoktu, proje numarasında yıl sabit 2026 idi, testler yalnız geçici klasördeydi.
- **Ne yapıldı:**
  - **Bildirim:** `backend/src/notify.rs` + `NotificationBell.tsx` (dakikada bir yoklar). İşlem yapana gitmez; yazılamazsa asıl işlemi bozmaz. `?tab=` ile ilgili sekme açılır.
  - **Hesap:** `routes/account.rs` + `AccountPage.tsx`: bilgiler, şifre (değişince `token_version` artar, eski oturumlar kapanır), kişisel evrak (CV, diploma, sertifika, vergi levhası, imza sirküleri). Rol ve oturum geçerliliği her istekte veritabanından okunur.
  - **Yönetici:** `.env` `ADMIN_EMAIL`/`ADMIN_PASSWORD` ile bir kez oluşur; `DEMO_LOGIN=off` tanıtım hesaplarını kapatır (varsayılan açık, kullanıcının önceki kararı). `users.is_demo` hesapları değiştirilemez, demo yönetici kişisel evrak göremez ve şifre sıfırlayamaz.
  - **Giriş sınırı:** 15 dakikada adres+hesap 8, hesap toplam 50 hatalı deneme.
  - **Proje yönetimi:** `ProjectAdmin.tsx`; `PATCH /projects/{id}` (ilan + `pre_analysis`), `POST /cancel` (yeni durum `CANCELLED`, ödeme varsa engel), `/sla` artık kapıları atlatamaz; onay şartı veya kritik/yüksek hata açıkken tamamlanmaz.
  - **Teklif onayı:** `team_offer_members.accepted`; o göreve bu ücretle veya daha azına başvuran kabul etmiş sayılır, diğeri panelden yanıtlar, yönetim "Onayını aldım" diyebilir. Teklif düzenlenince onaylar sıfırlanır.
  - **Onaysız yazılımcı:** müşteri adı/şirketi, dosyayı yükleyenin adı ve başvuru sayısı da gizlendi.
  - **Revizyon:** yazılımcı başlatır/çözer ve ek ücret+süre yazar, müşteri onaylar; onaylanan ek süre termine bir kez eklenir.
  - **Sözleşme:** fikri haklar maddesi (yalnız yeni sözleşmeler); imza/ödeme başladıktan sonra ödeme planı kilitli, öncesinde metin de değişir.
  - **Diğer:** telefonda menü, "Takvimime ekle" (.ics), kayıtta telefon/yetenek (uydurma "React, Rust" yazılmıyor), proje numarası yıla göre ve kilitli.
  - **Yedek:** `deploy/yedekle.sh` + compose `yedek` servisi; günlük, 14 gün, `~/yazilimcievi/yedekler` (aynı sunucu).
  - **Testler:** `tests/api/` (geçici klasörden depoya taşındı).
- **Dokunulan dosyalar:** `backend/migrations/0011_gaps.sql`, `backend/src/**`, `frontend/src/**`, `deploy/`, `tests/api/`, `README.md`
- **Komutlar:**
  ```bash
  docker build -t yazilimcievi:test . && bash tests/api/calistir.sh
  ```
- **Sonuç / doğrulama:** 7 takım, 286 denetim geçti. Canlıdaki sürümün imajından yükseltme (migration 10→11, eski oturum açık kaldı) ve yedekten geri yükleme denendi. Ekranlar masaüstü ve 390 px telefonda görüldü, konsol hatası yok.
- **Commit:** `741bb28` — Eksikler: bildirim, hesap, proje yonetimi, teklif onayi, on analiz, yedek

## Kararlar
- Kimlik fotokopisi istenmez (KVKK riski); evrak türlerinde yok.
- IBAN ekrandan değiştirilemez, `.env`'de kalır: demo yönetici herkese açıkken biri kendi hesabını yazabilirdi.

## Açık kalanlar / sonraki adım
- **Canlıda değil;** kullanıcı onayı bekleniyor. Canlıya alırken `canli.sh` yedek adı değiştirilmeli.
- Kullanıcıdan: yönetici e-postası/şifresi (`.env`), IBAN, Anthropic anahtarı, oran tablosu onayı, hizmet bedeli iade koşulu ve KDV, SMTP bilgisi (e-posta için), KVKK/üyelik metni için şirket bilgileri, yetkili mahkeme.
- Onaylanan kapsam dışı işin ek ücreti ve hizmet bedeli ödeme planına kendiliğinden eklenmiyor.
- Yedek klasörü sunucu dışına kopyalanmıyor.
