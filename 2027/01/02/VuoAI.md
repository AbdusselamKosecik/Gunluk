# VuoAI — 2027-01-02

## Bağlam
Sprint 2 bitmişti. Kullanıcı "başla" dedi; hedef Sprint 3: şirket belgelerinden kaynak gösteren, yetkiye bağlı cevap.

## Yapılanlar

### 1. Sözleşme ve sprint dosyası
- **Neden:** Üç iş paralel yürüyecekti, ortak arayüz gerekiyordu.
- **Dokunulan dosyalar:** `docs/sprint-03-sozlesme.md`, `yonetim/sprintler/sprint-03.md`
- **Commit:** `b7b7f53`

### 2. Belge okuma ve gömme servisi
- **Ne yapıldı:** `vuoai ayristirici`: ağsız, salt okunur kapsayıcı; uygulamayla unix soketi üzerinden konuşur, dosya başına ayrı süreç + Landlock. PDF (poppler), DOCX, XLSX, CSV, TXT, MD, HTML. `gomme`: llama.cpp + bge-m3 q8 (1024 boyut), CPU, yalnız iç ağ; model imaja sha256 ile girer.
- **Neden bge-m3:** e5-small 10 kat hızlı ama doğru parçayı 25/30 getirdi, bge-m3 30/30.
- **Dokunulan dosyalar:** `backend/internal/parse`, `backend/internal/embed`, `backend/testdata/rag`, `Dockerfile`, `deploy/`
- **Commit:** `03fc919`

### 3. Yetki, arama, sohbet
- **Ne yapıldı:** Göç `0003_sources.sql`; görme kuralı tek yerde (`allowed_documents`/`visible_documents`). Karma arama (vektör tam tarama + Türkçe kelime, RRF, eşik 0,50). Kaynaklar `[K1]`; belge parçası da çıkış kapısından geçer. Cevap, beslendiği belgelerin yetkisine bağlıdır; yetki kalkınca gizlenir ve modele geçmiş olarak gitmez.
- **Dokunulan dosyalar:** `backend/internal/api/{search,documents,sources,ingest,chat_*}.go`, `backend/internal/gate`
- **Commit:** `3f5ab46`

### 4. Ekranlar
- **Ne yapıldı:** Bilgi kaynakları (koleksiyon, yükleme, web sayfası, arama denemesi), sohbette numaralı kaynak ve alıntı paneli. Yönetim ekranları ayrı yüklenir.
- **Commit:** `ed531e4`, `d3e57cb`

### 5. İnceleme ve düzeltme
- **Ne yapıldı:** 1 yüksek: bir yönetici belgeyi kısıtlarken diğerinin ad değiştirmesi kısıtlamayı geri alıyordu (satır kilidi + yalnız gelen alanı yazma). 3 orta: parça sınırında bölünen IBAN maskelenmiyordu; indirme belleği; tek şirketin yükleme yuvalarını tutması.
- **Commit:** `143a95a`

### 6. Ölçüm ve deneme
- **Komutlar:**
  ```bash
  sh deploy/test.sh                 # 38 sn
  sh deploy/olcum.sh                # arama ölçümü
  ADMIN_PW=... node deploy/olcum-alinti.mjs sonuc.json   # gerçek modelle alıntı
  ```
- **Sonuç:** Doğru belge ilk 5'te 47/50, doğru alıntı 47/50, cevapsızda uydurma 0/15 (Qwen4-35B). 32 tarayıcı akışı geçti. Belgeye gizlenmiş talimat işlemedi.
- **Ders:** Güncelleme işleyicisi okuyup bütün alanları geri yazıyorsa satır kilidi şart; yetki alanında bu sessiz bir sızıntıdır.

## Kararlar
- Yönetici olmak belge görme hakkı vermez; göremediği belgenin erişimini değiştirmek `roles.manage` ister.
- Dış gömme servisi yok, OCR yok.

## Açık kalanlar / sonraki adım
- (Sprint 3 kapısı: sahip "devam" dedi, aşağıda Sprint 4.)
- Claude API'si ve gerçek şirket belgeleriyle denenmedi.

---

# Sprint 4: güvenlik (aynı gün)

## Yapılanlar

### 7. Sözleşme ve Karar #02
- **Neden:** Sahip "devam edelim" dedi; onay yalnız Sprint 4 için, 5-6 pilot görüşmesine bağlı.
- **Dokunulan dosyalar:** `docs/sprint-04-sozlesme.md`, `yonetim/kurul-kararlari.md`
- **Commit:** `f8c923b`

### 8. Kapı, kurallar, kilit, silme, yedek
- **Ne yapıldı:** İsim/adres `[KISI_1]`, `[ADRES_1]`; `gate.Seal` isim kuralı verilmeden derlenmez, koruma servisi yoksa modele istek gitmez (503). Saldırı engeli, şirket kuralları, yönerge sızdırma denetimi, yalnız yerel model kilidi (bağlanılan IP'de denetlenir), sohbet verisi silme, gpg ile şifreli yedek. Göç `0004`, `0005`.
- **Komutlar:**
  ```bash
  BACKUP_PASSWORD_FILE=... deploy/yedek.sh hedef.gpg
  BACKUP_PASSWORD_FILE=... deploy/geri-yukle.sh hedef.gpg   # yalnız boş veritabanı; MASTER_KEYS ayrı saklanır
  sh deploy/yedek-test.sh
  ```
- **Commit:** `e3db562`, `929e7be`, `0e23b1c`

### 9. Koruma servisi
- **Ne yapıldı:** `koruma/` kapsayıcısı (Python, ONNX, CPU, yalnız iç ağ). İsim: Türkçe BERT; adres: kalıp; saldırı: bge-m3 gömmesi + harf n-gramı üzerinde lojistik regresyon + Go kuralları (`backend/internal/guard`).
- **Komutlar:** `sh deploy/olcum-guvenlik.sh [-set sinama|ayar|kor|kor2]`, yeniden eğitim `--egit`
- **Sonuç:** kör kümede saldırı 144/150, yanlış alarm 0/250; isim %92,9, adres %90,7.
- **Ders:** Eğitim ve sınama verisini aynı el yazınca %88-90 görünen başarı, bağımsız yazarda %70 çıktı. Çözüm: farklı yazarlar, yazar-dışarıda doğrulama, kilitli kör küme.
- **Ders 2:** Soru eşiği belgelere uygulanınca sıradan yönerge parçaları aramadan kayboldu; belge için ayrı karar gerekti. Bunu alıntı ölçümünü tekrarlamak yakaladı.
- **Commit:** `2c9d653`, `f7554dc`, `142634d`, `32be5dd`

### 10. Ekranlar ve deneme
- **Ne yapıldı:** Güvenlik ekranı, engellenen soru, şüpheli parça inceleme, veri silme. Gerçek modelle, tespit kapalıyken 120 saldırıda yetkisiz veri 0.
- **Commit:** `fcf2a5b`, `111b0f8`

## Açık kalanlar / sonraki adım
- Korumalar açıkken alıntı ölçümü yapılmadı (yerel Qwen kapalıydı): `ADMIN_PW=... node deploy/olcum-alinti.mjs sonuc.json`.
- Gerçek veri için `docs/gercek-veri.md` (hukukçu onayı sahipte).
- Sprint 5-6 onaysız: üç aday şirket bekleniyor.
