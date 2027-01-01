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
- Devam/dur kararı sahipte: `yonetim/kapi-sprint-03.md`. Öneri: Sprint 4'e devam, 5-6 pilot görüşmesinden sonra. Üç aday şirket adı bekleniyor.
- Claude API'si ve gerçek şirket belgeleriyle denenmedi.
