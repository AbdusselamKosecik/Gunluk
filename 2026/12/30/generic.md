# generic — 2026-12-30

## İstanbul ofisi → Düzce 1.4 RDP kopması (teşhis, ayar değişmedi)
- **Durum:** PC İstanbul ofisinde, `eticaret_5G` Wi-Fi, 192.168.4.44; ağ geçidi 192.168.4.1. 192.168.1.x'e siteler arası tünelle (~42-50 ms) gidiliyor. RDP 08:58:40'ta düştü (4360).
- **Ölçüm (0,5 sn'de bir, 450 ms zaman aşımı):**
  - PC → 192.168.4.1, 1.1.1.1: 0-1 kayıp. PC → 192.168.1.1/1.3/1.4: 147'de 14-18, 167'de 16-24 kayıp; hepsi aynı anda, ~20 sn'de bir 1,5-3 sn.
  - PC → 85.96.181.209 (Düzce genel IP): 167'de 6-7 kayıp, aynı anlarda.
  - Düzce 1.4 → FortiGate, modem, 1.1.1.1, TT DNS: 0/170. 1.4 → 192.168.4.1: 1/170.
  - 1.4'te ham soket ile sayım: PC'den 129 istek gitti, 129'u ulaştı, 129 cevap çıktı, 15'i 450 ms içinde dönmedi → sorun DÖNÜŞ yolunda (Düzce → İstanbul).
  - Son 70 sn'lik pencerede (4 sn zaman aşımı) 138'de 1 kayıp: sorun aralıklı; önceki kayıpların ne kadarı gecikme bilinmiyor.
- **Sonuç:** 1.4 ve PC'nin interneti değil. Aday: Düzce çıkışı/FortiGate tüneli veya İstanbul FortiGate'in tüneli. Kesinleştirmek için FortiGate log'ları gerekli (İstanbul: 192.168.4.1:4443, Düzce: 192.168.1.1:443).
- **Düzeltme:** 28.12'deki "ev ISS'si ↔ TT güzergâhı" sonucu tek başına yeterli olmayabilir; İstanbul ofisi TT üzerinden gittiği hâlde Düzce'ye benzer kayıp var.

### İstanbul FortiGate (MODASIMA-FW01, FGT80E) incelemesi — salt okunur
- CPU %2, bellek %54, 419 oturum; wan1/port1 hata sayacı 0. wan1 → modem 192.168.2.1.
- Tünel `IST-DZC-VPN`: wan1 → 178.244.240.218 (Düzce'nin ikinci hattı), 3,3 gündür kesintisiz, p2 up. DPD on-demand 3x20 sn. Rota 192.168.1.0/24 → IST-DZC-VPN.
- Tünelde toplam gelen 18,6 GB / giden 0,6 GB. Hat dolması varsayımı ÇÜRÜDÜ: kopma anlarında tünel trafiği ~0, wan1 < 1 Mbit/s, gecikme önceden artmıyor; 3-4 sn ani susma.
- Hem 85.96.181.209 hem 178.244.240.218 üstündeki tünel birlikte susuyor; Düzce'nin dışarı çıkışı temiz → en güçlü aday Düzce FortiGate/modem (dışarıdan gelen oturumların cevap yolu). Düzce paneli görülmeden kesin değil.
- **Güvenlik:** SSL VPN (port 10443, kaynak `all`) 11 dakikada 225 başarısız giriş, 198 farklı IP, 185 farklı kullanıcı adı. Dağıtık şifre denemesi. Değişiklik yapılmadı, kullanıcı onayı bekliyor.

## SentezLive2027: 01/03/04 şirketleri ve parametreler (192.168.1.3)
- **Neden:** Kullanıcı 2027 veritabanında 01'i açtı; 03 ve 04'ün yeni RecId ile açılmasını, şirket içeriklerinin ve parametrelerin SentezCore2026'dan alınmasını istedi. "Sentez2027" = `SentezLive2027`.
- **RecId eşlemesi (2026→2027):** 01: 2→1, 03: 5→2, 04: 7→3. Kaynak asıl şirketler (2/5/7), "-2" kopyalar (8/9/10) değil.
- **Kararlar:** ad "2026"→"2027", dönem 01.01–31.12.2027; genel (CompanyId NULL) 1.282 parametre de alındı; parametre değerleri birebir (yıl parametresi grup 32/1 = 2026 kaldı). Kullanıcı yedek istemedi, yedek ALINMADI.
- **Ek kayıtlar:** Meta_Country 258, Meta_City 91, Meta_District 1051, Meta_TaxOffice 1446 (aynı RecId), Erp_Workplace 1 (01 Merkez).
- **Sonuç:** 3.178 parametre (01: 755, 03: 428, 04: 713, genel: 1.282), değer karşılaştırması 0 fark. SentezCore2026'ya yazılmadı.
- **Dikkat:** 2/5/7 kullanan programlar 2027'ye geçmeden uyarlanmalı; 2027'de servis başlatılırsa sipariş çift çekilebilir.
- **Betik:**

```sql
use SentezLive2027
set nocount on; set xact_abort on;
begin try
begin tran;
declare @n int;
select @n=count(*) from dbo.Erp_Company with(tablockx,holdlock); if @n<>1 throw 50001,'Erp_Company 1 satir degil',1;
if not exists(select 1 from dbo.Erp_Company where RecId=1 and CompanyCode='01') throw 50001,'01 bulunamadi',1;
if exists(select 1 from dbo.Erp_Parameter with(tablockx,holdlock)) or exists(select 1 from dbo.Meta_Country) or exists(select 1 from dbo.Meta_City) or exists(select 1 from dbo.Meta_District) or exists(select 1 from dbo.Meta_TaxOffice) or exists(select 1 from dbo.Erp_Workplace) throw 50001,'hedef tablolardan biri bos degil',1;
declare @t sysname,@c nvarchar(max),@s nvarchar(max),@sql nvarchar(max),@null nvarchar(200);
-- arama tablolari: ayni RecId ile
declare k cursor local fast_forward for select t from (values(1,N'Meta_Country'),(2,N'Meta_City'),(3,N'Meta_District'),(4,N'Meta_TaxOffice'),(5,N'Erp_Workplace')) v(o,t) order by o;
open k; fetch next from k into @t;
while @@fetch_status=0 begin
 select @c=string_agg(cast(quotename(a.name) as nvarchar(max)),','),
  @s=string_agg(cast(case when @t='Erp_Workplace' and a.name='CompanyId' then '1' when @t='Meta_District' and a.name='WorkplaceId' then 'null' when a.name in('InsertedBy','UpdatedBy','DeletedBy') then 'case when '+quotename(a.name)+' is null then null else 1 end' else quotename(a.name) end as nvarchar(max)),',')
 from sys.columns a where a.object_id=object_id('dbo.'+@t) and a.is_computed=0 and type_name(a.system_type_id)<>'timestamp' and exists(select 1 from SentezCore2026.sys.columns b where b.object_id=object_id('SentezCore2026.dbo.'+@t) and b.name collate Latin1_General_BIN=a.name collate Latin1_General_BIN);
 set @sql='set identity_insert dbo.'+@t+' on; insert dbo.'+@t+'('+@c+') select '+@s+' from SentezCore2026.dbo.'+@t+case when @t='Erp_Workplace' then ' where RecId=1' else '' end+'; set identity_insert dbo.'+@t+' off;';
 exec(@sql); fetch next from k into @t; end
close k; deallocate k;
-- sirketler
declare @u nvarchar(max);
select @c=string_agg(cast(quotename(a.name) as nvarchar(max)),','),@u=string_agg(cast(quotename(a.name)+'=s.'+quotename(a.name) as nvarchar(max)),',')
from sys.columns a where a.object_id=object_id('dbo.Erp_Company') and a.is_computed=0 and a.is_identity=0 and type_name(a.system_type_id)<>'timestamp'
 and a.name not in('RecId','CompanyCode','CompanyName','StartDate','EndDate','InsertedAt','InsertedBy','UpdatedAt','UpdatedBy','IsDeleted','DeletedAt','DeletedBy','Password')
 and exists(select 1 from SentezCore2026.sys.columns b where b.object_id=object_id('SentezCore2026.dbo.Erp_Company') and b.name collate Latin1_General_BIN=a.name collate Latin1_General_BIN);
set @sql='update d set '+@u+',CompanyName=replace(s.CompanyName,''2026'',''2027''),StartDate=''20270101'',EndDate=''20271231'',UpdatedAt=getdate(),UpdatedBy=1 from dbo.Erp_Company d join SentezCore2026.dbo.Erp_Company s on s.RecId=2 where d.RecId=1;'; exec(@sql);
set @sql='insert dbo.Erp_Company('+@c+',CompanyCode,CompanyName,StartDate,EndDate,InsertedAt,InsertedBy,IsDeleted,Password) select '+@c+',CompanyCode,replace(CompanyName,''2026'',''2027''),''20270101'',''20271231'',getdate(),1,0,Password from SentezCore2026.dbo.Erp_Company where RecId=5;'; exec(@sql);
set @sql=replace(@sql,'RecId=5','RecId=7'); exec(@sql);
create table #m(e int null,y int null);
insert #m select 2,RecId from dbo.Erp_Company where CompanyCode='01' union all select 5,RecId from dbo.Erp_Company where CompanyCode='03' union all select 7,RecId from dbo.Erp_Company where CompanyCode='04' union all select null,null;
if (select count(*) from #m)<>4 throw 50002,'sirket esleme hatali',1;
-- parametreler
insert dbo.Erp_Parameter(CompanyId,WorkplaceId,PrmGroup,PrmId,PrmValue,Condition,InsertedAt,InsertedBy,IsDeleted,UpdatedAt,UpdatedBy,DeletedAt,DeletedBy)
select m.y,p.WorkplaceId,p.PrmGroup,p.PrmId,p.PrmValue,p.Condition,p.InsertedAt,p.InsertedBy,p.IsDeleted,p.UpdatedAt,p.UpdatedBy,p.DeletedAt,p.DeletedBy
from SentezCore2026.dbo.Erp_Parameter p join #m m on m.e=p.CompanyId or (m.e is null and p.CompanyId is null) order by p.RecId;
set @n=@@rowcount;
-- dogrulama
declare @src int=(select count(*) from SentezCore2026.dbo.Erp_Parameter where CompanyId is null or CompanyId in(2,5,7));
if @n<>@src throw 50003,'parametre sayisi tutmuyor',1;
select 'fark' k,(select count(*) from (
 select isnull(m.y,0) c,isnull(p.WorkplaceId,0) w,p.PrmGroup,p.PrmId,convert(varbinary(32),hashbytes('SHA2_256',convert(varbinary(max),cast(p.PrmValue as nvarchar(max))))) h from SentezCore2026.dbo.Erp_Parameter p join #m m on m.e=p.CompanyId or(m.e is null and p.CompanyId is null)
 except select isnull(CompanyId,0),isnull(WorkplaceId,0),PrmGroup,PrmId,convert(varbinary(32),hashbytes('SHA2_256',convert(varbinary(max),cast(PrmValue as nvarchar(max))))) from dbo.Erp_Parameter) x) deger_farki into #f;
if (select deger_farki from #f)<>0 throw 50004,'parametre degerleri tutmuyor',1;
commit;
select 'TAMAM' sonuc,@n yazilan_parametre,(select deger_farki from #f) deger_farki;
end try begin catch if @@trancount>0 rollback; select 'GERI ALINDI' sonuc,error_number() no,error_line() satir,error_message() mesaj; end catch
```
