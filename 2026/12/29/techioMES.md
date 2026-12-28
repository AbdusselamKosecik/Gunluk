# techioMES — 2026-12-29

## Bağlam
Sayaç cihazı ile LocalServer haberleşmesini bir yapay zekânın kullanabileceği şekilde anlatan belge istendi: sıfırlama zamanı, gönderilen ASCII paketler, doğrulamalar.

## Yapılanlar

### 1. Cihaz haberleşme protokolü belgesi
- **Neden:** 24.12 tarihli bilgi dosyasının D bölümü işletme davranışını anlatıyor, paket biçimi ve CRC yoktu.
- **Ne yapıldı:** LocalServer `f215cf6` kodu okundu (`WifiServer.cs`, `Uts23Service.cs`, `CurrentDeviceListManager.cs`, `Service.cs`, `DeviceController.cs`) ve ayrı belge yazıldı.
- **Dokunulan dosyalar:** `docs/Cihaz-Haberlesme-Protokolu.md`
- **Özet:** UDP 85; gelen paket uzunlukları 55/44/43/37/32/30; giden tam paket 90 bayt; CRC = ASCII toplamının rakamları toplamı; `0000` sıfırla, `????` dokunma; sıfırlama vardiyanın ilk paketinde ve personelin ilk kartında.
- **Sonuç / doğrulama:** Belgedeki 7 giden ve 4 gelen örnek paketin uzunluğu ve CRC'si Python ile sınandı; gelen biçimler koddaki regex'lerden geçti. Gerçek cihazla deneme yapılmadı.
- **Commit:** `ada65ed` — Docs: cihaz haberlesme protokolu

## Kararlar
- Bilgi dosyasına eklenmedi, ayrı dosya yapıldı; teknik iş için tek başına yüklenebilsin.
- IP, şifre ve gerçek MAC yazılmadı.

## Açık kalanlar / sonraki adım
- Cihaz yazılımı (PIC/ESP) görülmedi: CRC kontrolü, yeniden gönderme, buzer birimi bilinmiyor.
- Kodda görülen, düzeltilmeyenler: 06:00 temizliği yalnızca ilk sabah çalışıyor; `BRKD:` paketi girişte reddediliyor; `-1` kodunda cihaza biçimsiz metin gidiyor; kart içindeki sayaç kaydı kilide takılıp `-20` dönüyor görünüyor (çıkarım).
