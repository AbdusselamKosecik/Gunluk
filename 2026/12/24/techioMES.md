# techioMES — 2026-12-24

## Bağlam
İstek: techioMES ve localserver için, kişilerin kendi yapay zekâsına yükleyip soru sorabileceği ayrıntılı bir .md dosyası.
Başlangıç: techioMES `1c39d9c`, localserver `f215cf6`, DB betiği `localserver/TechtsioService/CreateScript.sql` (15.05.2026).

## Yapılanlar

### 1. Bilgi dosyası
- **Neden:** Kullanıcılar ve destek, sorularını kendi yapay zekâlarına bu dosyayla sorabilsin.
- **Ne yapıldı:** Kod ve SQL okunarak dört not çıkarıldı (ekranlar, raporlar, backend, localserver), sonra tek dosyada birleştirildi. Bölümler: A genel bakış ve sözlük, B ekranlar, C raporlar, D LocalServer, E iş kuralları, F sorun giderme, G sınırlar. Başında yapay zekâ için kurallar var (yalnız dosyadan cevapla, uydurma, çıkarımı belirt).
- **Dokunulan dosyalar:** `docs/Techio-MES-ve-LocalServer-Bilgi-Dosyasi.md` (kopyası `Downloads` içinde)
- **Bilerek dışarıda bırakılan:** şifre, IP, API adresleri ve BulkInstall JSON sözleşmesi, cihaz komut protokolü ve CRC, oturumsuz uçlar, kişi ve müşteri bilgisi.
- **Doğrulama:** (1) Yasaklı içerik, bölüm atfı ve tablo sütunu taraması temiz. (2) Konuyu bilmeyen bir ajan yalnız bu dosyayı okuyup 15 soruyu doğru cevapladı, dosyada olmayan ikisine "yok" dedi. Bulduğu tutarsızlıklar düzeltildi. Düzeltmelerden sonra ajan testi tekrarlanmadı.
- **Commit:** `829c3ec` — Docs: techioMES ve LocalServer bilgi dosyasi

### 2. Arayüz denemesi (kod değişmedi)
- **Ne yapıldı:** `ui/dist` (21.12.2026 derlemesi) küçük bir Node sunucusu ve uydurma veriyle Chrome'da açıldı. Gerçek API ve DB kullanılmadı. Canlıda hangi derlemenin olduğu bilinmiyor.
- **Görülen hatalar:**
  - Sipariş ve Model listesinde kalem boş form açıyor (vue-router 4 `params` ile gönderilen id'yi atıyor; rotada `:id` yok). Kaydedilirse mükerrer kayıt olur. Planlama, Model Grup, Ekran Grupları aynı kodu kullanıyor.
  - Model > ROTA satırları çizilmiyor: "draggable element must have an item slot" (vuedraggable 4 `#item` ister).
  - Yeni plan: sipariş seçilince model listesi istenmiyor (vue-select `@input` yaymıyor).
  - Bant Kontrol2: hiç bant seçilmemiş tarayıcıda ilk seçimde tablo boş, F5 ile geliyor.
  - Dar Boğaz grafiği boş. Zorunlu alan uyarıları görünmüyor.

## Kod okurken bulunanlar (düzeltilmedi)
- localserver: 06:00 temizliği servis açılışından sonra yalnız bir kez çalışıyor (`isReseted` geri false olmuyor); gün sonu kartı (tip 10) HATA veriyor; arıza onay kartı (tip 15) çoğu zaman yazmıyor.
- Raporlar: Standart > Kalite Kontrol Raporu Excel düğmesi Günlük Verimlilik'i indiriyor; Lokasyon filtresi hiçbir raporda etkili değil; Prim2 çok operasyonlu günde barajı her operasyonda yeniden düşüyor; Bant Top 5 bölmeyi ters yapıyor (en kötü 5); Personel ekranındaki yıldızlar `RAND()`.
- Kalite Kontrol ekranı Leke ve Defolu'yu Tamir (2) olarak kaydediyor; Kalite Kontrol 2 doğru.
- "Bant Hedefi Hesaplama Şekli" parametresi etkisiz: `BantHedef` fonksiyonunu çağıran yok, ekranlar `ProductionLines.DailyTarget` kullanıyor.
- Aynı siparişte iki varyanta aynı demet no gelirse 21.12 "ez" kuralı birincinin kartlarını siliyor.

## Kararlar
- İki program tek dosyada. Bilinen hatalar dosyada ⚠ ile işaretli.

## Açık kalanlar / sonraki adım
- Yukarıdaki arayüz hataları canlıda denenecek; varsa önce boş form ve ROTA düzeltilecek.
- Kod değişince bilgi dosyası da güncellenmeli.
