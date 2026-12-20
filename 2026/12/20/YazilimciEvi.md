# YazilimciEvi — 2026-12-20

## Bağlam
yazilimcievi.com canlıda (`rust-demo`, commit `1abd653`; kurulum ve önceki işler 2026-12-19 günlüğünde). Kullanıcı isteği: yönetim, yazılımcının ve müşterinin detay sayfasında evraklarını, projelerini ve yaptığı işlemleri görsün.

## Yapılanlar

### 1. Yazılımcı / müşteri detay sayfası
- **Neden:** Yönetimde kişi bazlı görünüm yoktu; müşteri listesi de yoktu.
- **Ne yapıldı:**
  - `backend/src/routes/people.rs`: `GET /api/people/clients`, `GET /api/people/{id}` (yalnız `COMPANY_ADMIN`). Listeleri PostgreSQL `row_to_json` ile üretir.
  - Evraklar: imzalı sözleşmeler, analiz dokümanları, proje dosyaları. `available` alanı dosyanın diskte olup olmadığını söyler (demo evraklarının dosyası yok).
  - İşlem geçmişi ayrı bir günlük tablosu değil; kayıtların kendi tarihlerinden çıkarılır (son 200). Giriş yapma, profil değiştirme gibi izi tutulmayan işlemler görünmez.
  - Arayüz: `PersonDetailPage.tsx` (`/people/:id`), `ClientList.tsx` ("Musteriler" sekmesi ve menüsü), havuzda "Detay" düğmesi.
- **Sonuç / doğrulama:** Yerel Docker'da yetki (403/401), olmayan kişi (404), yüklenen evrakın görünmesi, iki detay sayfası ve tüm sekmeler denendi. Migration yok. Canlıya 2. maddede alındı.
- **Commit:** `512c1e5` (`rust-demo`)

### 2. Canlıya alındı (00:07)
- **Ne yapıldı:** `pg_dump` yedeği `~/yazilimcievi/yedek-20261220-oncesi.sql`; önceki imaj `yazilimcievi:onceki`; `deploy/gonder.sh` + `kur.sh`.
- **Sonuç / doğrulama:** Site ve komşu siteler 200; 6 kişinin detay ucu yöneticiye 200, müşteri hesabına 403.
- **Geri dönüş:** Migration olmadığı için `onceki` imajını `latest` olarak etiketleyip `docker compose up -d` yeterli.

### 3. Proje toplantıları ve verilen uzmanlıklar listesi
- **Neden:** Kullanıcı isteği: verilmiş uzmanlıklar liste olsun; projelere toplantı, planlama, katılanlar ve sonuç eklensin.
- **Ne yapıldı:**
  - `0004_project_meetings.sql`: `project_meetings` (konu, tarih, süre, yer, gündem, durum, sonuç) ve `meeting_attendees` (hesap veya misafir adı, `attended`).
  - `backend/src/routes/meetings.rs`: `GET/POST /api/meetings`, `PATCH /api/meetings/{id}` (`RESCHEDULE`, `CANCEL`, `COMPLETE`), `GET /api/meetings/invitees/{project_id}`. Yazma yalnız yönetimde; müşteri ve seçilen yazılımcı kendi projelerini okur. Sonuç sonradan düzeltilebilir. Geçmiş tarihli toplantı da kaydedilebilir.
  - `GET /api/developers/expertises`: tüm verilmiş uzmanlıklar (yalnız yönetim).
  - Arayüz: `MeetingsPanel.tsx` (proje sayfasında sekme + tüm rollerde "Toplantilar" menüsü), `ExpertiseList.tsx` ("Verilen Uzmanliklar" sekmesi, arama ve durum süzgeci). Kişi detayının işlem geçmişine toplantı katılımı eklendi.
- **Sonuç / doğrulama:** Yerel Docker'da 23 API denetimi, yayındaki sürümden geçiş (migration 1-4) ve yönetici/müşteri ekranları denendi. **Canlıya alınmadı.**
- **Commit:** `6de3378` (`rust-demo`)

### 4. Proje kadrosu ve görev bazlı başvuru
- **Neden:** Kullanıcı isteği: projeye birden fazla kişi; satır satır görev + kıdem + kişi sayısı; danışman/analistte domain bilgisi, diğerlerinde uzmanlık. Başvuru kontenjana göre; bir kişi uzmanlığı olan birden fazla göreve başvurabilsin.
- **Ne yapıldı:**
  - `0005_project_team.sql`: `competencies` (seçim listesi, DOMAIN/EXPERTISE), `project_positions`, `project_position_members`, `position_applications`; SQL işlevleri `position_missing` ve `project_team_has`. `developer_expertises.kind` eklendi, kıdeme `JUNIOR` eklendi.
  - `backend/src/routes/team.rs`: `/api/projects/{id}/positions` (satır ekle/sil), `/candidates`, `/members` (ata/çıkar), `/apply` (başvur/güncelle/geri çek), `/applications/{dev}/reject`; `/api/competencies`.
  - Başvuru şartı: genel eksik yok + satırdaki domain/uzmanlıkların hepsi geçerli + kontenjan boş + ilan açık. Kıdem uymuyorsa engellemez, yönetime renkli gösterilir. Yönetim doğrudan atarken uzmanlık eksiği engel değil, uyarıdır.
  - Ekip üyesi projeyi, toplantıları görür; sözleşme, ödeme dilimi ve tutarları görmez. Sözleşmeyi yalnız müşteri ve ana yazılımcı onaylayabilir (önceden her yazılımcı onaylayabiliyordu; `documents.rs` `ensure_contract_party`).
  - Arayüz: `TeamPanel.tsx` ("Kadro & Basvurular" sekmesi), `CompetencyCatalog.tsx` ("Verilen Uzmanliklar" sekmesinde seçim listeleri). Yönetim ilan açınca doğrudan kadro sekmesine gider.
- **Sonuç / doğrulama:** Yerel Docker'da 46 yeni ve 23 eski API denetimi, yayındaki sürümden geçiş, yönetici ve yazılımcı ekranları. **Canlıya alınmadı.**
- **Commit:** `2a7a658` (`rust-demo`)

### 5. Toplantılar ve kadro canlıya alındı (04:18)
- **Ne yapıldı:** Kullanıcı onayıyla `2a7a658`. Yedek: `~/yazilimcievi/yedek-20261220-kadro-oncesi.sql`; önceki imaj `yazilimcievi:onceki`; `deploy/gonder.sh` + `kur.sh`.
- **Sonuç / doğrulama:** Migration 4 ve 5 başarılı, dört site 200, yeni uçlar canlıda 200.
- **Geri dönüş:** Migration olduğu için eski imajla birlikte yedek de geri yüklenmeli.

### 6. Ekip sözleşmesi: tek sözleşme, herkesin imzası
- **Neden:** Kullanıcı kararı: "Bir sözleşme ve ekibin tüm imzası". Demo girişi için karar: şimdilik açık kalsın.
- **Ne yapıldı:**
  - `0006_team_contract.sql`: `project_position_members.fee`; `contract_signatures` (kişi başına imza, görevler, ücret); `contracts.developer_*` sütunları buraya taşınıp kaldırıldı; SQL işlevleri `project_share` (kişinin ücreti) ve `contract_outdated` (kadro/ücret sonradan değişti mi).
  - `backend/src/routes/contracts.rs` (yeni; sözleşme uçları `documents.rs`'den buraya geldi): `POST /api/projects/{id}/contract/from-team` hazırlar veya yeniler; `web-approve`, `upload-signed` (`developer_id` ile yönetim başkası adına yükler), `verify`. `PUT .../positions/{pid}/members/{dev}` ücreti değiştirir.
  - Ücret, kabul edilen başvurudan gelir; doğrudan atanana yönetim girer. Toplam = ücretler + hizmet bedeli.
  - Müşteri ve ekibin tamamı imzalı PDF yüklemeden doğrulanamaz. Kadro değişirse yenileme şart; imzalar sıfırlanır, eski dosyalar arşive geçer (yalnız yönetim görür). Proje başlayınca veya ödeme alınınca yenilenemez.
  - Kişi yalnız kendi ücretini ve dilim payını görür; sözleşme metninde yalnız toplam var. Yönetim kişi × dilim tablosunu görür. Bir dilim serbest bırakılınca bütün ekibinki birden bırakılır.
  - Kadrosu olan ilanda projenin tamamına teklif kapandı; kadrosuz ilanda eski akış sürüyor.
- **Düzeltilen eski hatalar:** `PATCH /sla` ile her yazılımcı proje durumunu değiştirip kapıları atlayabiliyordu (artık yalnız yönetim); müşteri başkasının projesini başlatabiliyordu; aylık planda dilimler %99,99 ediyordu (fark son aya eklendi).
- **Sonuç / doğrulama:** 47 yeni, 46 kadro ve toplantı API denetimi geçti; canlı sürümden geçiş; yönetim, yazılımcı, müşteri ekranları. **Canlıya alınmadı.**
- **Commit:** `723a39f` (`rust-demo`)

### 7. Proje uçlarında sahiplik kontrolü; 6 ve 7 canlıya alındı (04:34)
- **Neden:** Giriş yapmış herhangi biri, başkasının projesinde analiz onaylayabiliyor, ödeme durumunu değiştirebiliyordu.
- **Ne yapıldı:** `projects.rs` `ensure_project_member`; `documents.rs`, `payments.rs`, `qa_revisions.rs` içindeki 10 yazma ucunda çağrılır. Müşteri serbest bırakılmış ödeme dilimini geri alamaz. İlan kapanınca ekip dışındaki yazılımcı projeyi açamaz (403); başvurmuş olan açar ama dosya, analiz, test ve revizyonları göremez.
- **Canlıya alma:** Yedek `~/yazilimcievi/yedek-20261220-sozlesme-oncesi.sql`; önceki imaj `yazilimcievi:onceki` (`2a7a658`).
- **Sonuç / doğrulama:** Yerelde 52 + 23 + 46 API denetimi geçti. Canlıda migration 6 başarılı, eski iki imza taşındı, dört site 200, yetkisiz yazılımcıya 403. Canlıda sözleşme hazırlama ve dosya yükleme denenmedi (kayıt oluşturmamak için).
- **Geri dönüş:** Eski imaj + yedek birlikte geri yüklenmeli (0006 sütun kaldırıyor).
- **Commit:** `27fde92` (`rust-demo`)

### 8. Dosya indirme girişe bağlandı, canlıda (04:45)
- **Neden:** `/uploads` adresini bilen herkes imzalı sözleşmeleri giriş yapmadan indirebiliyordu.
- **Ne yapıldı:** `backend/src/routes/files.rs`: `GET /api/files/{yol}` oturum + yetki ister. İmzalı sözleşme: yönetim ve dosyanın sahibi; arşivdeki sözleşme: yalnız yönetim; diğer dosyalar: projenin tarafları (ilan yayındayken tüm yazılımcılar). Yetkisiz istek 404, oturumsuz 401. `/uploads` artık 404. Arayüz `DownloadButton.tsx` ve `lib/api.ts` `downloadFile` ile indirir. Analiz dokümanına indirme düğmesi eklendi. Yükleme sınırı axum varsayılanı 2 MB idi, 25 MB yapıldı (`main.rs`).
- **Canlıya alma:** Migration yok; yedek `~/yazilimcievi/yedek-20261220-dosya-oncesi.sql`; geri dönüş için `yazilimcievi:onceki` (`27fde92`) yeterli.
- **Sonuç / doğrulama:** Yerelde 63 + 23 + 46 API denetimi ve tarayıcıda indirme. Canlıda eski adres 404, oturumsuz istek 401; canlıda henüz yüklenmiş dosya yoktu, gerçek indirme orada denenmedi.
- **Commit:** `793ac8a` (`rust-demo`)

### 9. Bionluk/Armut sözleşme araştırması ve yazılımcının belge tercihi
- **Neden:** Kullanıcı kararı: YazilimciEvi yalnız firmaya hizmet faturası keser (aracılık + proje takip hizmeti). Yazılımcının belgesi müşteriyle kendi arasındadır, bizi bağlamaz.
- **Araştırma sonucu:**
  - Bionluk (`bionluk.com/pages/kullanici-sozlesmesi`): aracı/yer sağlayıcı (4.11), satışın tarafı değil (4.16), fatura satıcının sorumluluğu (4.16), satıcıdan KDV dahil %20 komisyon (4.22), parayı kendisi tahsil eder ve onaydan sonra 14 günde aktarır (4.12, 4.15), site dışına yönlendirene üyelik iptali (4.38), delil sözleşmesi (11).
  - Armut (site otomatik okumayı 403 ile reddetti; arama özetlerinden): yalnız kendi komisyon/teklif ücretine fatura keser, hizmetin belgesi hizmet verene ait, taraflar vergiden kendileri sorumlu, istihdam/acentelik ilişkisi yok, teklif modelinde müşteri hizmet verene doğrudan öder, platform dışı anlaşmada komisyon yine doğar.
  - 6493 sayılı Kanun md. 12 ve 28: müşterinin parasını izinsiz tutup aktarmak ödeme hizmeti sayılabilir; izinsiz faaliyetin cezası 1-3 yıl hapis. İstisna: 12/2-b ticari temsilci.
  - 330 no'lu GV Genel Tebliği (TÜRMOB sirküleri 2025/14): para platformdan geçerse KDV hariç tutardan %1 stopaj + aylık BTRANS bildirimi. Mükellef olmayana stopaj yok, bildirim var. Nakit/POS ile doğrudan satıcıya ödemede stopaj yok ama bildirim var; havale örneği metinde yok.
- **Ne yapıldı:** `0007_billing_document.sql`: `contract_signatures.billing_document` (INVOICE, SMM, OCCASIONAL, TO_BE_AGREED; boş = seçilmedi). `POST /api/projects/{id}/contract/billing-document`: yalnız sözleşmenin tarafı olan yazılımcı, kendi satırı. Doğrulamadan sonra da değişir, imzaları etkilemez, sözleşme yenilenince korunur. Müşteri ve yönetim görür, ekipteki diğer yazılımcılar görmez. Sözleşme metnine "FATURA VE VERGI" bölümü eklendi (`contracts.rs`); eski sözleşmelerin metni değişmez. Ekran: `ContractPanel.tsx`.
- **Sonuç / doğrulama:** Yerelde 69 + 23 + 46 API denetimi geçti; yazılımcı ve müşteri ekranı tarayıcıda. **Canlıya alınmadı.**
- **Commit:** `84e4a7b` (`rust-demo`)

### 10. Hizmet bedeli peşin, ücret doğrudan; "Projeyi bize bırakın" seçeneği
- **Neden (kullanıcı kararları):** Müşteri yazılımcıya doğrudan öder; YazilimciEvi yalnız hizmet bedelini alır. Bedel yatmadan yazılımcıyla görüşme ve proje başlangıcı yok. Bedeli projenin zorluğuna göre yapay zekâ belirler. Eksik sözleşme maddeleri eklensin. 4. seçenek: projeyi YazilimciEvi kendi ekibiyle yapar, 2 haftada bir rapor verir.
- **Hizmet bedeli:** `0008_upfront_service_fee.sql`, `backend/src/routes/service_fee.rs`. İlan açılınca arka planda Claude (`claude-opus-5-5`, resmi Rust SDK `anthropic` 0.3) zorluğu 1-5 puanlar; oran tablosu `RATE_BY_DIFFICULTY` = 10 / 12,5 / 15 / 17,5 / 20 (benim önerim, kullanıcı onaylamadı). Yapay zekâ yalnız puan verir, oranı seçemez. Müşteri adı ve bütçe gönderilmez. Anahtar yoksa veya hata olursa %15 kalır; yönetim elle değiştirebilir. Sözleşmeden sonra oran kilitli.
- **Kapı:** SQL işlevi `service_fee_settled`. Müşteri "ödedim" der, yönetim onaylayınca açılır. Açılmadan iletişim bilgileri görünmez, müşteri ile yazılımcı aynı toplantıya çağrılamaz, proje başlamaz. Sözleşme yenilenip bedel artarsa fark ödenene kadar yeniden kapanır. Geçişte başlamış projeler "ödenmiş" sayıldı.
- **Ödeme dilimleri:** "Emanet" kalktı. Durumlar PENDING, PAID (müşteri ödedi), RECEIVED (yazılımcı aldı), OVERDUE; ekipte herkes ayrı onaylar (`milestone_receipts`).
- **4. seçenek:** `0009_managed_delivery.sql`, `backend/src/routes/managed.rs`, `ManagedOffer.tsx`, `ReportsPanel.tsx`. Müşteri fiyat ister, yönetim fiyat/süre/plan girer, müşteri seçer. Sözleşmede YazilimciEvi yüklenicidir, yazılımcı imzası yoktur; ilk taksit hesaba geçmeden başlamaz. 14 günde bir rapor, gecikince uyarı.
- **Sözleşme maddeleri (`contracts.rs` `CLAUSES`, `MANAGED_CLAUSES`):** rol, hizmet bedeli, ücret, fatura, bağımsız çalışma, platform dışı anlaşma, gizlilik, sorumluluk, kayıtlar (HMK 193), başlangıç şartı. Yalnız yeni sözleşmelerde.
- **Ortam değişkenleri:** `ANTHROPIC_API_KEY`, `SERVICE_FEE_PAYMENT_INFO` (ikisi de isteğe bağlı, sunucudaki `.env`).
- **Sonuç / doğrulama:** 185 API denetimi (70 + 23 + 46 + 46) geçti; yapay zekâ sahte servisle denendi (doğru, geçersiz puan, ret, hata), **gerçek modelle denenmedi**. Canlıdaki sürümden yükseltme denendi. Müşteri ve yönetim ekranları tarayıcıda. **Canlıya alınmadı.**
- **Commit:** `f54c03e` (`rust-demo`)

### 11. Ekip teklifleri: teklifi YazilimciEvi hazırlar
- **Neden (kullanıcı kararı):** "Teklifi biz oluşturalım; bu teklifte Hasan, Mehmet, Necati var, bunda bu var, bu zaman, bu fiyat." Tek kişilik işte mevcut akış (yazılımcının kendi teklifi) uygundur; iki ve daha fazla kişi gereken işte yönetim hazır paket sunar.
- **Ne yapıldı:** `0010_team_offers.sql` (`team_offers`, `team_offer_members`), `backend/src/routes/offers.rs`, `frontend/src/components/TeamOffers.tsx`. Akış: kadro satırları, taslak (kişiler + ücret, kapsam, gün, ödeme planı), Müşteriye Sun, müşteri seçer. Seçilince kadro o kişilerden oluşur, ekip sözleşmesi kurulur (`contracts.rs` `open_team_contract`), kapsam sözleşme metnine girer.
- **Kurallar:** Tek kişilik önerilerle birlikte en fazla 3 seçenek. Sunulan teklif geri çekilmeden değişmez; son seçenek geri çekilince ilan yeniden açılır. Müşteri seçimden önce adı "Hasan K." biçiminde görür (benim kararım: hizmet bedelinden önce dışarıda anlaşmayı zorlaştırmak), kişi ücretini görmez. Ekranda gördüğü tutar değiştiyse seçim reddedilir. Onaysız kişi veya kontenjan fazlası eklenemez.
- **Eksik:** Teklife eklenen yazılımcıya önceden sorulmaz/bildirim gitmez; onayı sözleşme imzasıdır.
- **Sonuç / doğrulama:** 217 API denetimi (185 eski + 32 yeni) geçti; yönetim ve müşteri akışı tarayıcıda. Sonrasında yalnız bir etiket değişti (tip denetimi geçti). **Canlıya alınmadı.**
- **Commit:** `2a43742` (`rust-demo`)

## Açık kalanlar / sonraki adım
- Canlıda hiçbir yazılımcıya uzmanlık verilmedi; verilene kadar kimse ilana başvuramaz.
- Kişiye ait evrak (kimlik, CV, vergi levhası) yükleme yok; istenirse eklenmeli.
- Demo yönetici girişi herkese açık (kullanıcı kararı: şimdilik açık kalsın).
- Toplantı için e-posta/takvim daveti yok.
- Kullanıcıdan beklenen: canlıya alma onayı, zorluk-oran tablosu, hesap bilgisi (IBAN), Anthropic API anahtarı, hizmet bedeli iade koşulu.
- Hizmet bedelinin KDV dahil/hariç olduğu sözleşmede yazmıyor; sözleşme metni avukat ve mali müşavir görmedi.

### 12. Onaysiz yazilimci yalniz on analizi gorur + canliya alma
- **Neden:** Kullanici: "on analizi her basvuracak gorsun; sozlesme, analiz onay sartlari, odemeler, hizmet bedeli, test/QA, revizyon, toplantilar ve diger basvuranlari onaysiz yazilimcilar gormesin."
- **Ne yapildi:** `projects.rs` get_project_workspace: ekipte olmayan yazilimciya (is_outsider) analiz, onay sartlari, odemeler, test, revizyon bos; dosyalardan yalniz ilan acikken `REQUIREMENT`; zorluk/gerekce gizli; yanita `limited_view`. `files.rs`: onaysiz yazilimci yalniz acik ilanin REQUIREMENT dosyasini indirir. Arayuz: limited_view'da yalniz "Ilan & Secim" ve "Kadro" sekmesi, ozetin altinda "On Analiz Dosyalari"; yazilimciya hizmet bedeli orani gosterilmez. Toplantilar ve diger basvuranlar zaten kapaliydi.
- **Sonuc:** tsc temiz, 217 API testi gecti.
- **Commit:** `1e50dcc` — Onaysiz yazilimci yalniz on analizi gorur
- **Canli:** Kullanici canli projede teklif olusturmak istedi (teklif ekrani canlida yoktu) → `sh deploy/gonder.sh` + `canli.sh` (yedek `yedek-20261220-teklif-oncesi.sql`, onceki imaj `yazilimcievi:onceki`). Migration 1-10 basarili, 7 kullanici / 6 proje korundu. Canlida artik 84e4a7b, f54c03e, 2a43742, 1e50dcc var.
