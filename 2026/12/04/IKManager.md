# IKManager — 2026-12-04

## Bağlam
Kasım 2026 maaş tablosuyla bordro birebir (367/367) tutuyordu. Kullanıcı `X:\pay slip.pdf`'teki
şirket formuna (EMPLOYEE PAY SLIP / استمارة أجر موظف) göre pusula istedi ve eksik kalemlerin kontrolünü istedi.

## Yapılanlar

### 1. Şirket formu pusula (maaş + prim tek pusulada)
- **Neden:** Şirketin kullandığı pusula tek formda maaş dökümü, değişken kazançlar, maaş kesintileri,
  diğer kesintiler ve özet gösteriyor; bizdeki maaş/prim ayrı pusulalardı.
- **Ne yapıldı:** `yazdir.js` → `formPusula(maas, prim)`. Maaş sekmesinden "Bordro pusulaları" artık bu formu
  basıyor (aynı ayın prim satırı personelId ile eşleştirilir). Eski pusula `?bicim=eski`; prim sekmesi eski prim pusulası.
  - Kimlik: Employee Nr, Marital Status, Month, Name (+Arapça), Job, Gross Salary, Department (`Id, AD`), Wage, Social Ins. Nr.
  - Salary breakdown: çalışılan gün × günlük, ücretli çalışılmayan gün (tatil/izin/görev), Underwork (eksik saat;
    tutar = iş + izin − TEMEL, böylece toplam kuruşu kuruşuna tutar), Basic salary, OT gündüz/gece/freeday(×2 bayat + hafta tatili)/holiday.
  - Değişken kazanç grupları kod eşlemesiyle (`F_KAZ`): OTHER VARIABLE, OTHER COMPENS., ATTENDANCE (PRIM_DEVAM), PROFIT (BONUS),
    RISK, PROD., CLOTHING, TRANSPORTATION (ULASIM, ULASIM_AYNI), FOOD (YEMEK), EMP. INS. BY CO. (SGK_SIRKET), devamsızlık kesintisi, yuvarlama.
  - Maaş kesintileri (`F_MKES`): SGK, değişken sigorta, sağlık, gelir vergisi, şehit fonu. Diğer kesintiler (`F_DKES`): ceza, avans,
    SGK farkı, borç, ayni ulaşım, hak edilmemiş izin, diğer.
  - Özet: brüt, maaş kesintisi, diğer kesinti, net = maaş neti + prim neti. Tutmazsa pusulada sarı kontrol uyarısı.
  - CSS: Courier, LTR, Arapça etiket aynı satırda sağda; A4'e 2 pusula (136 mm) sığıyor.
- **Backend:** `BordroDetay.Gunler` (`GunDokumu`: CalisilanGun, OdenenIzinGun, EksikSaat, FM saatleri).
  Tablo ayında çalışılan gün tablodaki kesirli değerin tavanı, eksik saat = (tavan − kesir) × 7. PDKS ayında puantajdan.
  `BordroListeSatiri` + MedeniHal, DepartmanKod.
- **Ayni ulaşım:** tabloda herkese "Transportaion allowences" 1.400 kazanç + "Oth Deductions 2" 1.400 kesinti (net 0).
  `AylikGirdi.Ulasim/UlasimKesinti` (008_ulasim.sql), motor satırları `ULASIM_AYNI` (kazanç ve kesinti). Tablo yoksa Ayar `AyniUlasim`=1400.
- **Alt not:** Ayar `PusulaNotu` (Arapça; ayni ulaşım 1.400 ve asgari brüt 7.000). Boşsa basılmaz.
- **Dokunulan dosyalar:** `db/tablolar/008_ulasim.sql`, `src/IKManager/Hesap/SirketMaasMotoru.cs`, `src/IKManager/Is/BordroIsi.cs`,
  `src/IKManager/Veri/MaasTablosu.cs`, `src/IKManager/wwwroot/js/yazdir.js`, `src/IKManager/wwwroot/yazdir.html`
- **Komutlar:**
  ```bash
  dotnet build src/IKManager && dotnet test tests/IKManager.Tests     # 72/72
  # yerel (aynı DB): POST /api/bordro/202611/maas-tablosu (dosya=novmber salaries 2026.xlsx), POST /api/bordro/202611/hesapla
  powershell -File deploy/guncelle.ps1                                # SMB + sc.exe yolu
  ```
- **Sonuç / doğrulama:** Kasım 367/367 tabloyla aynı, toplam 3.041.420; 367 pusulanın hepsinde brüt − kesinti = net,
  hiçbiri sayfadan taşmıyor (tarayıcıda ölçüldü). Canlı yedek `C:\Server\_yedek\IKManager-20261204-1221`.
- **Commit:** `5fa3550` — Pusula: şirket formu (EMPLOYEE PAY SLIP) — maaş + prim tek pusulada

## Kararlar
- Örnek PDF'teki başlık "Gross Salary 704" ve özet "1.904" boş/tutarsız şablon verisi; biz brütü gerçek toplam kazanç olarak bastık.
- Örnekteki alt not başka bir şirket adıyla yazılmıştı; şirket adı geçmeyen kendi notumuzu Ayar'a koyduk.
- Medeni hal kodları: bekar/evli/bosanmis/dul → Single/Married/Divorced/Widowed.

## Açık kalanlar / sonraki adım
- Medeni hal: 359 kişi "bekar" (DENDATA varsayılanı olabilir), 19 kişi boş → İK doğrulamalı.
- 4 kişinin sigorta no boş, 1 kişinin departmanı yok (Kasım bordrosunda).
- Pusula alt notunun metni (1.400 ayni ulaşım, 7.000 asgari brüt) İK/muhasebe onayı bekliyor.
- Sigorta ücreti: örnekte 6.400 üzerinden (704 / 1.200); bizde tablodaki sigorta ücreti (ör. 000158 için 5.400 → 594 / 1.012,50).
