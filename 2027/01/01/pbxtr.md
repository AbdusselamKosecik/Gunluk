# pbxtr — 2027-01-01

## Bağlam
Kullanıcı görüntülü görüşme linkinin kopyala + WhatsApp parçasını onayladı ("uygun"). Gün içinde TURN hesabı
verdi ve "ana sayfaya da" görüntülü görüşme konmasını istedi.

## Yapılanlar

### 1. Görüntülü görüşme linki (BR-AST-173)
- **Neden:** Müşteri uygulama kurmadan ve üye olmadan temsilciyle görüntülü konuşsun.
- **Ne yapıldı:** `video_meeting_links` tablosu (RLS), `/api/v1/video-meetings` ve anonim `/api/v1/public/video-meetings/info|join`,
  `/g/#<jeton>` misafir sayfası, tenant başına tek `t0007-misafir` endpoint'i, Kamailio `route[MISAFIR]`,
  iki kişilik ConfBridge odası (`pbxtr-t0007-meet`), masada link penceresi ve "müşteri bekliyor" uyarısı.
- **Canlıda çıkan hata:** `/g/` paneli açıyordu; genel SPA yönlendirmesi önce yakalıyordu. `Program.cs`'e açık kural ve testi eklendi.
- **Dokunulan dosyalar:** `VideoMeetingEndpoints.cs`, `EfVideoMeetingService.cs`, `ConfigRenderer.Meeting.cs`, `src/Pbxtr.Web/g`, `src/guest`, `kamailio.cfg`
- **Commit:** `cf941a2c`, `3f05f1fd`

### 2. Görüntü hiç açılmıyordu (BR-AST-174)
- **Belirti:** Bağlantı kuruluyor, paket geliyor, çözülen kare 0 (49 PLI gitti, hiçbiri ulaşmadı).
- **Sebep:** Kamailio-santral bacağı `RTP/AVP` idi; rtpengine PLI geri bildirimini süzüyor. Santralin sonradan eklediği
  SFU hattı da `AVP` teklif ediliyordu.
- **Ne yapıldı:** Kamailio'ya `RTP_DUZ_GERIBILDIRIM` (AVPF) profili ve `FLT_AVPF`; görüntülü tarayıcı uçlarına
  `use_avpf`, `media_use_received_transport`, `rtp_timeout=45` (aniden kapanan tarayıcı odayı dolu tutuyordu).
- **Şema:** `ps_endpoints`e `max_video_streams, use_avpf, media_use_received_transport, rtp_timeout` (02c SQL + canlı).
  Uygulamadan ÖNCE eklenir; yoksa tenant'ın bütün projeksiyonu donar.
- **Commit:** `69ca8cca`

### 3. TURN rölesi (BR-AST-175'in parçası)
- **Ne yapıldı:** `WebRtc:Turn` ayarı (`WebRtcIceOptions.cs`), misafir ve panel telefonu röleyi sunucudan alır.
  Sunucu `.env`: `PBXTR_TURN_URLS/USERNAME/CREDENTIAL`. Yedek: `sifreler/GitHub/Pbxtr/pbxtr/.turn-expressturn.env`.
- **Sonuç:** 3478 UDP ve TCP çalışıyor; 443 yok.

### 4. Tanıtım sayfası
- `www.pbxtr.com`'a "Görüntülü görüşme" bölümü, 9 dil. Üretici `deploy/www-uret.py`; tr/en metni orada, diğerleri `www/i18n`.

### Yayın
```bash
bash deploy/yerel-yayin.sh --yayinla --testsiz   # demo-69ca8cca026c
# Kamailio: onbellekteki 6.0.8 imajina yalniz yeni kamailio.cfg -> pbxtr-kamailio:6.0.8-69ca8cca026c
```

### Doğrulama
- API takımı 8.197 test, mimari 1.028 geçti (1 kırmızı düzeltildi, sınıfı yeniden koşuldu). Entegrasyon: yalnız Telefon + VideoMeeting (17).
- Canlı: iki tarayıcı, görüntü iki yönde; aynı ölçüm yalnız TURN TCP rölesiyle de geçti. Misafirin dahili, dış numara,
  başka oda araması ve REGISTER'ı 403.
- Ölçülmeyen: panelden uçtan uca (dahililerin görüntü bayrağı kapalı), iPhone/Safari.

## Kararlar
- Link `#` ile taşınır (günlüğe düşmez); temsilci çıkınca görüşme biter; link 24 saat geçerli.

## Açık kalanlar / sonraki adım
- `demo.sahip` ile 1042/1043 görüntülü arama açılacak → BR-QA-136.
- BR-AST-175: e-posta/SMS, 443'ten TURN, link ömrü ayarı. BR-AST-172: görüntü kaydı.
