# generic — 2026-12-03

## PDKS (ZKBioTime, 10.250.1.1:8088) kişi dışa aktarmada 500
- **Belirti:** Kişileri export → HTTP 500. `C:\ZKBioTime1\logging\biotime_default.log`: "Exception inside application … Login failed for user 'sa'" (channels auth → yeni DB bağlantısı). SQL ERRORLOG: "Password did not match", CLIENT 127.0.0.1.
- **Kök neden:** sa şifresi 01.12 ~12:55'te değiştirildi, attsite.ini güncellendi, servisler 12:58'de yeniden başladı. Ama 20.11'den kalan **yetim** BioTime süreçleri (runserver 127.0.0.1:7497 PID 7752/18176 + 5 celery worker; ebeveyn iclockservice artık yok) çalışmaya devam etti. 7497'yi eski süreç tuttuğu için yeni runserver bağlanamadı; web istekleri eski şifreyi bilen süreçten geçti → yeni bağlantı gereken işlemler 500.
- **Düzeltme (09:01 sunucu / 10:01 yerel):** `srv02.cred` ile DCOM CIM: 20.11 tarihli 7 BioTime python sürecine Terminate; `sc stop/start bio-server`. 7497 artık 03.12 10:01 başlayan PID 22928'de; 8088 → 302, /login/ → 200; restart sonrası ERRORLOG'da yeni sa hatası yok.
- **Not:** Sunucu saati yerelden 1 saat geri. IKManager appsettings.Production.json'da SentezBaglantiCumlesi ve ServisPlanlamaAdres hâlâ 192.168.0.2 (değiştirilmedi).
