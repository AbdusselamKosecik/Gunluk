# FredericMaliyet — 2026-12-15

## Bağlam
Muhasebe, 91280 numaralı iş emrinde (Eylül 2026) kendi Excel'i ile programın dökümü arasında 15,16 TL fark bildirdi, katsayıdan şüphelendi.
Dosyalar: masaüstü `kontrol\Muhasebecinin.xlsx` ve `kontrol\İş emri 91280- toplam maliyet-bizim.xlsx`.

## Yapılanlar

### 1. 91280 farkının nedeni
- **Sonuç:** Katsayı doğru. Fark yalnızca 730.05.006 (3,20), 730.05.008 (0,38), 730.05.009 (11,59) hesaplarında; diğer bütün kalemler aynı. Muhasebe 202.185,62, program 202.170,46 TL.
- **Çıkış adetleri artık aynı:** Bu dosyada Dikim Fashion 33.182 ve Finishing 100.155 adede göre bölünmüş; yani bu iki bölümde muhasebe 85 iş emrini dahil etmiş (14 Aralık'taki 1. fark kapanmış görünüyor).
- **Neden:** Muhasebe şu satırları ortak gidere almış (Sentez'de üretim bölümünde):
  - 730.05.009, 4.776,09, Kesim, fiş 30.09.2026, yevmiye no 00000022, "BULLMER CUTTER BAKIM HİZMETİ", satır 1351782
  - 730.05.006, 1.060,57, Kesim, fiş 03.09.2026, fatura RT02026000001057 (iki eş satır var, biri ortak sayılmış)
  - 730.05.006, 215,22, Yıkama, fiş 30.09.2026, fatura RT02026000001142 (dört eş satır: Kalite, Genel, Genel, Yıkama)
  - 150,00 Dikim Classic: Sentez'de 730.05.008 (fatura KRD2026000017383), muhasebede 730.05.009 altında doğrudan yazılmış.
- **İspat:** 91280'in ortak gider katsayısı 0,0025053 (263/33.182 × %25,8115 + 263/100.155 × %17,4982). Ortağa eklenen 1.275,79 / 150,00 / 4.626,09 × katsayı = 3,20 / 0,38 / 11,59.
- **Yöntem:** İki Excel kalem kalem karşılaştırıldı, fiş satırları Sentez'den yalnız okunarak bulundu.
- **Commit:** Kod değişikliği yok.

## Kararlar
- Program değişmedi: Sentez'deki masraf yerini esas alıyor.

## Açık kalanlar / sonraki adım
- Muhasebe dört satırı düzeltecek, ya da ortak olmalarını istiyorsa Sentez'de masraf yerini değiştirecek.
- Kullanıcının "Dikimde 1000'den 4999'a kadar olacakmış" notu netleşmedi (neyin aralığı olduğu sorulacak).
- Doküman "7. Muhasebe farkı" sekmesi 10 Aralık dosyasına göre yazılı; muhasebenin yeni dosyasına göre güncellenebilir.

## Ek: 91280 farkındaki satırların fiş bilgileri (akşam)
- **Neden:** Muhasebe "satırdan neden alıyorsun" diye sordu; tablo, alan ve fiş numarasıyla cevap istendi.
- **Ne yapıldı:** Sentez'den salt okunur sorgu (`Erp_GLReceipt` + `Erp_GLReceiptItem` + `Erp_CostCenter`). Program tutarı `Erp_GLReceiptItem.Debit`, bölümü `CostCenterId` alanından alır.
- **Sonuç:**

| Fiş no | Fiş RecId | Tarih | Belge | Satır RecId | Hesap | Tutar | Sentez | Muhasebe Excel'i |
|---|---|---|---|---|---|---|---|---|
| 00000022 | 314396 | 30.09.2026 | Diğer 00000145 (fatura değil, 180.01.008'den gider aktarımı) | 1351782 | 730.05.009 | 4.776,09 | 30 Kesim | ortak |
| 00000019 | 313221 | 03.09.2026 | RT02026000001057 | 1344003 / 1344004 (biri) | 730.05.006 | 1.060,57 | 30 Kesim | ortak |
| 00000025 | 315628 | 30.09.2026 | RT02026000001142 | 1359294 | 730.05.006 | 215,22 | 50 Yıkama | ortak |
| 00000015 | 312962 | 03.09.2026 | KRD2026000017383 | 1341632 | 730.05.008 | 150,00 | 40 Dikim 1 | Dikim 1, ama 730.05.009 |

- **Düzeltme:** RT02026000001142'de toplam 4 değil 12 borç satırı var; 215,22 TL'lik olanlar 4 tane.
- Kod değişikliği yok.
- **Kanıt Excel'i:** `Masaüstü\kontrol\91280-fark-kaniti.xlsx` (repoda değil, gerçek mali veri). Sayfalar: 1 Cevap, 2 Nerede (dört kayıt), 3 Hesap (formüllü: fazla tutar × 0,0025053), 4 Fişlerin tamamı (40 satır), 5 Sorgu. Python/openpyxl ile üretildi, formüller Syncfusion ile hesaplatılıp doğrulandı (15,16). Excel COM bu oturumda açılmadı (0x80080005), dosya Excel'de açılarak denenmedi.
