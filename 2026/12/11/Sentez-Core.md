# Sentez-Core (ECommerceTransferModule) — 2026-12-11

## Bağlam
Kullanıcı: "PTT kargo hata mı veriyor, kontrol eder misin?" Son commit `74f0963` (7 Aralık). Kod değişikliği yapılmadı; yalnızca inceleme.

## Yapılanlar

### 1. PTT kargo kontrolü (statik inceleme + build)
- **Komutlar:** `dotnet build ECommerceTransferModule.csproj` → 0 hata (219 uyarı).
- **Çalışma anı logu:** Makinede Sentez kurulumu / `PttKargoKodlari\` / `Ecom*.txt` bulunamadı → canlı hata görülemedi.
- **Bulgular (`Services/PttCargo/PttCargoService.cs`):**
  1. Zamanlanmış görev (Task Manager) yolu çalışamaz: `Execute` satır 62 `inputs[1]`, `inputs.Length == 1` kontrolünden (satır 72) ÖNCE okunuyor → IndexOutOfRange.
     Ayrıca `ExecuteForTaskManager` sorgusunda `ead.Phone` yok, `OrderCreate` `item["Phone"]` okuyor → kolon bulunamadı hatası.
  2. Toplu gönderimde hata dalı (satır 287-306) `msCargoTrackNo`'yu sıfırlamıyor → başarısız sipariş bir önceki başarılı siparişin
     takip numarasını `UD_KargoTakipNumarası`'na alır (satır 307).
  3. `kabulEkle2Async(...).Result` / `barkodVeriSilAsync(...).Result` try/catch yok → ağ/SOAP hatasında tüm liste yarıda kesilir, ekranda ham exception.
  4. `ValidateParameters` `BarcodeNoStart`'ı iki kez kontrol ediyor, `BarcodeNoEnd` hiç; `ValidateBarcodeNo` kullanılmıyor → barkod aralığı aşımı yakalanmaz.
  5. (7 Aralık'tan) Hata mesajında "SipNo:" yerine barkod / "?" yazıyor.
  6. UI ekranı (`PttCargoTransferListPM`) sorgusu `ead.Phone` içeriyor → elle gönderim yolu 1. maddeden etkilenmez.

## Açık kalanlar / sonraki adım
- Kullanıcının gördüğü somut hata mesajı alınmadı; onay gelirse 1-4 düzeltilecek.
