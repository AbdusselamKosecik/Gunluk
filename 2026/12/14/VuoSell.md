# VuoSell — 2026-12-14

## Bağlam
WhatsApp hattı (wp.vuo.app) mesaj almaya hazırlandıktan sonra kullanıcı, `agy` ile satış yapan bir sohbet botu istedi. `vuo-app/VuoSell` reposu boş duruyordu, açıklaması bu işe uyuyordu.

## Yapılanlar

### 1. Araştırma ve repo iskeleti
- **Ne yapıldı:** Yalnız `README.md` (akış, planlanan yapı, kurallar) ve `.gitignore`; `dev` dalına gönderildi. Bot kodu yok.
- **Ölçüm:** `agy --print "<istem>" --sandbox --disable-slash-commands --model gemini-4-hydrogen-low --output-format json < /dev/null` ~4 sn, medium ~6 sn. Talimatsız denemede komut çalıştırmak istedi, cevap boş döndü. Bilgi verilmeyince fiyat ölçütü uydurdu.

## Kararlar
- `agy` araçsız ve sırsız, ayrı container'da çalışacak; model çağrısı tek arayüzün arkasında kalacak.

## Açık kalanlar / sonraki adım
- Botun ne satacağı ve satışın hedefi (kullanıcıdan), sonra tasarım onayı ve plan.
- Gizlilik politikası canlıya çıkmadan güncellenmeli (Google'a aktarım).
