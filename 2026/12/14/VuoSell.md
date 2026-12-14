# VuoSell — 2026-12-14

## Bağlam
WhatsApp hattı (wp.vuo.app) mesaj almaya hazırlandıktan sonra kullanıcı, `agy` ile satış yapan bir sohbet botu istedi. `vuo-app/VuoSell` reposu boş duruyordu, açıklaması bu işe uyuyordu.

## Yapılanlar

### 1. Araştırma ve repo iskeleti
- **Ne yapıldı:** Yalnız `README.md` (akış, planlanan yapı, kurallar) ve `.gitignore`; `dev` dalına gönderildi. Bot kodu yok.
- **Ölçüm:** `agy --print "<istem>" --sandbox --disable-slash-commands --model gemini-4-hydrogen-low --output-format json < /dev/null` ~4 sn, medium ~6 sn. Talimatsız denemede komut çalıştırmak istedi, cevap boş döndü. Bilgi verilmeyince fiyat ölçütü uydurdu.

### 2. Tasarım yazıldı (23:20), onay bekliyor
- **Dosya:** `docs/superpowers/specs/2026-12-14-whatsapp-satis-botu-design.md`
- **Bulgu:** VuoApp `POST api/v1/crm/leads` yalnız `RequirePermission` taşıyor, API anahtarına kapalı; `[ApiKeyScope("crm", "create")]` gerekiyor.
- **Bulgu:** WhatsApp hesabında ödeme yöntemi hatası var (141006), işletmenin başlattığı konuşmaları engelliyor.
- **Ön koşul tamam:** İlk gerçek WhatsApp mesajı 23:05'te sunucuya düştü.

## Kararlar
- Siparişler VuoApp CRM'e müşteri adayı olarak yazılır; bot fiyat vermez, siparişi kesinleştirmez.
- `agy` araçsız ve sırsız, ayrı container'da çalışacak; model çağrısı tek arayüzün arkasında kalacak.

## Açık kalanlar / sonraki adım
- Kullanıcının tasarım onayı, sonra uygulama planı.
- Gizlilik politikası canlıya çıkmadan güncellenmeli (Google'a aktarım).
