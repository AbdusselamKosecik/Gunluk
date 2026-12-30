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

### SentezLive2027: "0" depoları, depo yerleri, varyant tipleri
- **Neden:** Kullanıcı üç şirket için "0" depolarını, depo yerlerini ve varyant tiplerini istedi; ödeme kartı, proses ve rota aktarılmayacak (01'deki hazır kayıtlara dokunulmadı).
- **Yapılan:** 3 depo; 4.893 depo yeri (01: 1787, 03: 1692, 04: 1414); varyant tipleri 13 (01: 5, 03: 4, 04: 4). Kod, açıklama, barkod karşılaştırması farksız. Kaynağa yazılmadı.
- **Kararlar:** 04 Tokat deposunun bitiş tarihi 31.12.2026 → 31.12.2027. 01'de Sentez'in açtığı üç tip kartlarıyla korundu; 3. tipin adı 2026'daki "03-Beden (Satır Varyant)" yapıldı.
- **Betik:**

```sql
use SentezLive2027
set nocount on; set xact_abort on;
begin try
begin tran;
if exists(select 1 from dbo.Erp_Warehouse with(tablockx,holdlock)) or exists(select 1 from dbo.Erp_WarehouseLocation with(tablockx,holdlock)) throw 50001,'depo tablolari bos degil',1;
if (select count(*) from dbo.Erp_VariantType with(tablockx,holdlock))<>3 or not exists(select 1 from dbo.Erp_VariantType where RecId=3 and CompanyId=1) throw 50001,'varyant tipleri beklenen durumda degil',1;
create table #s(e int,y int); insert #s select e.RecId,y.RecId from SentezCore2026.dbo.Erp_Company e join dbo.Erp_Company y on y.CompanyCode collate Latin1_General_BIN=e.CompanyCode collate Latin1_General_BIN where e.RecId in(2,5,7);
if (select count(*) from #s)<>3 throw 50001,'sirket esleme',1;
declare @c nvarchar(max),@sql nvarchar(max);
-- depolar: 04 deposunun gecerlilik donemi 2027'ye cekilir
select @c=string_agg(cast(quotename(a.name) as nvarchar(max)),',') from sys.columns a where a.object_id=object_id('dbo.Erp_Warehouse') and a.is_computed=0 and a.is_identity=0 and a.name not in('CompanyId','EndDate') and exists(select 1 from SentezCore2026.sys.columns b where b.object_id=object_id('SentezCore2026.dbo.Erp_Warehouse') and b.name collate Latin1_General_BIN=a.name collate Latin1_General_BIN);
set @sql='insert dbo.Erp_Warehouse(CompanyId,EndDate,'+@c+') select (select y from #s where e=w.CompanyId),case when w.EndDate is null then null else ''20271231'' end,'+@c+' from SentezCore2026.dbo.Erp_Warehouse w where w.CompanyId in(2,5,7) and w.WarehouseCode=''0'' order by w.CompanyId'; exec(@sql);
create table #d(e int,y int); insert #d select w.RecId,t.RecId from SentezCore2026.dbo.Erp_Warehouse w join #s s on s.e=w.CompanyId join dbo.Erp_Warehouse t on t.CompanyId=s.y and t.WarehouseCode='0' where w.WarehouseCode='0';
if (select count(*) from #d)<>3 throw 50002,'depo esleme',1;
-- depo yerleri
select @c=string_agg(cast(quotename(a.name) as nvarchar(max)),',') from sys.columns a where a.object_id=object_id('dbo.Erp_WarehouseLocation') and a.is_computed=0 and a.is_identity=0 and a.name<>'WarehouseId' and exists(select 1 from SentezCore2026.sys.columns b where b.object_id=object_id('SentezCore2026.dbo.Erp_WarehouseLocation') and b.name collate Latin1_General_BIN=a.name collate Latin1_General_BIN);
set @sql='insert dbo.Erp_WarehouseLocation(WarehouseId,'+@c+') select (select y from #d where e=l.WarehouseId),'+@c+' from SentezCore2026.dbo.Erp_WarehouseLocation l where l.WarehouseId in(select e from #d) order by l.WarehouseId,l.RecId'; exec(@sql);
if exists(select 1 from #d d where (select count(*) from dbo.Erp_WarehouseLocation where WarehouseId=d.y)<>(select count(*) from SentezCore2026.dbo.Erp_WarehouseLocation where WarehouseId=d.e)) throw 50003,'yer sayisi',1;
if exists(select d.y,l.LocationCode collate Latin1_General_BIN a,l.Explanation collate Latin1_General_BIN b,l.Barcode collate Latin1_General_BIN c,l.InUse from SentezCore2026.dbo.Erp_WarehouseLocation l join #d d on d.e=l.WarehouseId except select WarehouseId,LocationCode collate Latin1_General_BIN,Explanation collate Latin1_General_BIN,Barcode collate Latin1_General_BIN,InUse from dbo.Erp_WarehouseLocation) throw 50004,'yer icerigi',1;
-- varyant tipleri: 01'deki uc hazir kayit (kartlari var) korunur, 3. kayit 2026 adini alir
update t set TypeName=s.TypeName,UpdatedAt=getdate(),UpdatedBy=1 from dbo.Erp_VariantType t join SentezCore2026.dbo.Erp_VariantType s on s.RecId=2 where t.RecId=3;
insert dbo.Erp_VariantType(CompanyId,TypeName,TypeUsage,DataType,SpecialCode,AccessCode,InUse,InsertedAt,InsertedBy,IsDeleted)
select m.y,v.TypeName,v.TypeUsage,v.DataType,v.SpecialCode,v.AccessCode,v.InUse,getdate(),1,0 from SentezCore2026.dbo.Erp_VariantType v join #s m on m.e=v.CompanyId where isnull(v.IsDeleted,0)=0 and not exists(select 1 from dbo.Erp_VariantType t where t.CompanyId=m.y and t.TypeName collate Latin1_General_BIN=v.TypeName collate Latin1_General_BIN) order by m.y,v.RecId;
if exists(select m.y,v.TypeName collate Latin1_General_BIN n,v.TypeUsage,v.DataType,v.InUse from SentezCore2026.dbo.Erp_VariantType v join #s m on m.e=v.CompanyId where isnull(v.IsDeleted,0)=0 except select CompanyId,TypeName collate Latin1_General_BIN,TypeUsage,DataType,InUse from dbo.Erp_VariantType) or (select count(*) from dbo.Erp_VariantType)<>13 throw 50005,'varyant tipi',1;
commit; select 'TAMAM' sonuc;
end try begin catch if @@trancount>0 rollback; select 'GERI ALINDI' sonuc,error_number() no,error_line() satir,error_message() mesaj; end catch
```

### SentezLive2027: depo adı "Merkez", depo yerleri 01 ile aynı
- **Neden:** Kullanıcı kararı. Önceki adımdaki 03/04'e özel depo yerlerinin yerine geçer.
- **Yapılan:** Üç "0" deposunun adı `Merkez`. 03 ve 04'te 01'de olmayan yerler silindi, eksikler eklendi; her depoda 1.787, toplam 5.361 yer. Bütün sütunlar 01 ile karşılaştırıldı, fark 0. 2026'ya dokunulmadı.
- **Çıktı ve betik:**

```
sonuc
TAMAM

depo | cikarilan | ornek1 | ornek2
2 | 92 | 1D017 | 3C050
3 | 40 | 1C011 | 5C043

CompanyCode | RecId | WarehouseCode | WarehouseName | yer
01 | 1 | 0 | Merkez | 1787
03 | 2 | 0 | Merkez | 1787
04 | 3 | 0 | Merkez | 1787

```

```sql
use SentezLive2027
set nocount on; set xact_abort on;
begin try
begin tran;
if (select count(*) from dbo.Erp_Warehouse with(tablockx,holdlock))<>3 or exists(select 1 from (values(1,1),(2,2),(3,3)) v(w,c) where not exists(select 1 from dbo.Erp_Warehouse x where x.RecId=v.w and x.CompanyId=v.c and x.WarehouseCode='0')) throw 50001,'depolar beklenen durumda degil',1;
if (select count(*) from dbo.Erp_WarehouseLocation with(tablockx,holdlock))<>4893 throw 50001,'depo yerleri bu arada degismis',1;
if exists(select 1 from dbo.Erp_WarehouseLocationTotal) throw 50001,'depo yerlerinde stok toplami var',1;
update dbo.Erp_Warehouse set WarehouseName='Merkez',UpdatedAt=getdate(),UpdatedBy=1;
declare @sil table(w int,k nvarchar(100)); declare @ekle table(w int);
delete l output deleted.WarehouseId,deleted.LocationCode into @sil from dbo.Erp_WarehouseLocation l where l.WarehouseId in(2,3) and not exists(select 1 from dbo.Erp_WarehouseLocation a where a.WarehouseId=1 and a.LocationCode collate Latin1_General_BIN=l.LocationCode collate Latin1_General_BIN);
declare @c nvarchar(max),@u nvarchar(max),@sql nvarchar(max);
select @c=string_agg(cast(quotename(name) as nvarchar(max)),','),@u=string_agg(cast('l.'+quotename(name)+'=a.'+quotename(name) as nvarchar(max)),',') from sys.columns where object_id=object_id('dbo.Erp_WarehouseLocation') and is_identity=0 and is_computed=0 and name<>'WarehouseId';
set @sql='update l set '+@u+' from dbo.Erp_WarehouseLocation l join dbo.Erp_WarehouseLocation a on a.WarehouseId=1 and a.LocationCode collate Latin1_General_BIN=l.LocationCode collate Latin1_General_BIN where l.WarehouseId in(2,3)'; exec(@sql);
set @sql='insert dbo.Erp_WarehouseLocation(WarehouseId,'+@c+') select d.w,a.'+replace(@c,',',',a.')+' from dbo.Erp_WarehouseLocation a cross join (values(2),(3)) d(w) where a.WarehouseId=1 and not exists(select 1 from dbo.Erp_WarehouseLocation l where l.WarehouseId=d.w and l.LocationCode collate Latin1_General_BIN=a.LocationCode collate Latin1_General_BIN) order by d.w,a.RecId'; exec(@sql);
declare @f int; set @sql='select @f=count(*) from (values(2),(3)) d(w) cross apply (select '+@c+' from dbo.Erp_WarehouseLocation where WarehouseId=1 except select '+@c+' from dbo.Erp_WarehouseLocation where WarehouseId=d.w) x'; exec sp_executesql @sql,N'@f int output',@f output;
if @f<>0 or exists(select 1 from dbo.Erp_WarehouseLocation group by WarehouseId having count(*)<>1787) or (select count(*) from dbo.Erp_WarehouseLocation)<>5361 throw 50002,'yerler 01 ile ayni degil',1;
commit; select 'TAMAM' sonuc; select w depo,count(*) cikarilan,min(k) ornek1,max(k) ornek2 from @sil group by w;
end try begin catch if @@trancount>0 rollback; select 'GERI ALINDI' sonuc,error_line() satir,error_message() mesaj; end catch
```

### SentezLive2027: özel alanlar
- **Neden:** Kullanıcı özel alanların tanımlarıyla taşınıp ilgili tablolarda açılmasını istedi.
- **Yapılan:** 16 tabloda 127 kolon (UD_* ve Meta_DataField'da tanımlı Shopify*/Parent* alanları; aynı UDT tipleri, NULL), 125 yeni tanım (toplam 162), seçim listeleri (toplam 196). Kolon tipleri ve liste değerleri kaynakla karşılaştırıldı.
- **Kararlar:** Tanımlar yeni RecId aldı, liste değerleri yeni FieldId'ye bağlandı. Şirkete özel 8 tanımda CompanyIds 2→1. Sentez'in kurduğu 37 tanıma dokunulmadı. `Meta_City.UD_Nufus` değerleri dolduruldu.
- **Dikkat:** Shopify kolonlarının sonundaki sayı (1,3,4,5,7) 2026'daki iş yeri RecId'si; 2027'de yalnız 1 (Merkez) var.
- **Betik:**

```sql
use SentezLive2027
set nocount on; set xact_abort on; set lock_timeout 20000;
begin try
begin tran;
if (select count(*) from dbo.Meta_DataField with(tablockx,holdlock))<>37 or (select count(*) from dbo.Meta_DataFieldValue with(tablockx,holdlock))<>10 throw 50001,'tanim tablolari beklenen durumda degil',1;
-- 1) kolonlar
select t.name collate Latin1_General_CI_AS tablo,c.name collate Latin1_General_CI_AS kolon,ty.name collate Latin1_General_CI_AS tip,ty.is_user_defined ud,c.column_id sira,b.name collate Latin1_General_CI_AS taban,c.max_length ml,c.precision pr,c.scale sc into #k
from SentezCore2026.sys.columns c join SentezCore2026.sys.tables t on t.object_id=c.object_id join SentezCore2026.sys.types ty on ty.user_type_id=c.user_type_id join SentezCore2026.sys.types b on b.user_type_id=c.system_type_id
where t.name not like 'zz%' and exists(select 1 from sys.tables y where y.name collate Latin1_General_CI_AS=t.name collate Latin1_General_CI_AS)
 and (c.name collate Latin1_General_CI_AS like 'UD[_]%' or exists(select 1 from SentezCore2026.dbo.Meta_DataField f where f.TableName collate Latin1_General_CI_AS=t.name collate Latin1_General_CI_AS and f.FieldName collate Latin1_General_CI_AS=c.name collate Latin1_General_CI_AS))
 and not exists(select 1 from sys.columns x join sys.tables y on y.object_id=x.object_id where y.name collate Latin1_General_CI_AS=t.name collate Latin1_General_CI_AS and x.name collate Latin1_General_CI_AS=c.name collate Latin1_General_CI_AS);
if exists(select 1 from #k where ud=0 and tip not in('bit','int','bigint','smallint','tinyint','datetime')) throw 50002,'beklenmeyen kolon tipi',1;
declare @sql nvarchar(max),@t sysname;
declare k cursor local static for select tablo,'alter table dbo.'+quotename(tablo)+' add '+string_agg(cast(quotename(kolon)+' '+case when ud=1 then 'dbo.'+quotename(tip) else tip end+' null' as nvarchar(max)),', ') within group(order by sira) from #k group by tablo;
open k; fetch next from k into @t,@sql; while @@fetch_status=0 begin exec(@sql); fetch next from k into @t,@sql; end close k; deallocate k;
if exists(select 1 from #k k where not exists(select 1 from sys.columns c join sys.types b on b.user_type_id=c.system_type_id where c.object_id=object_id('dbo.'+k.tablo) and c.name collate Latin1_General_BIN=k.kolon collate Latin1_General_BIN and b.name collate Latin1_General_CI_AS=k.taban and c.max_length=k.ml and c.precision=k.pr and c.scale=k.sc)) throw 50003,'kolon tipi tutmuyor',1;
-- 2) tanimlar
declare @c nvarchar(max),@s nvarchar(max);
select @c=string_agg(cast(quotename(a.name) as nvarchar(max)),','),@s=string_agg(cast(case when a.name='CompanyIds' then 'case when f.CompanyIds=''2'' then ''1'' else f.CompanyIds end' else 'f.'+quotename(a.name) end as nvarchar(max)),',') from sys.columns a where a.object_id=object_id('dbo.Meta_DataField') and a.name<>'RecId' and exists(select 1 from SentezCore2026.sys.columns b where b.object_id=object_id('SentezCore2026.dbo.Meta_DataField') and b.name collate Latin1_General_BIN=a.name collate Latin1_General_BIN);
if exists(select 1 from SentezCore2026.dbo.Meta_DataField where isnull(cast(CompanyIds as nvarchar(max)),'') not in('','2') or isnull(cast(WorkplaceIds as nvarchar(max)),'')<>'' or isnull(cast(UserIds as nvarchar(max)),'')<>'') throw 50004,'cevrilemeyen sirket/isyeri/kullanici listesi',1;
declare @id bit=(select is_identity from sys.columns where object_id=object_id('dbo.Meta_DataField') and name='RecId');
set @sql='insert dbo.Meta_DataField('+case when @id=1 then '' else 'RecId,' end+@c+') select '+case when @id=1 then '' else '(select max(RecId) from dbo.Meta_DataField)+row_number() over(order by f.RecId),' end+@s+' from SentezCore2026.dbo.Meta_DataField f where isnull(f.IsDeleted,0)=0 and not exists(select 1 from dbo.Meta_DataField x where x.TableName collate Latin1_General_CI_AS=f.TableName collate Latin1_General_CI_AS and x.FieldName collate Latin1_General_CI_AS=f.FieldName collate Latin1_General_CI_AS) order by f.RecId'; exec(@sql);
select f.RecId e,x.RecId y into #m from SentezCore2026.dbo.Meta_DataField f join dbo.Meta_DataField x on x.TableName collate Latin1_General_CI_AS=f.TableName collate Latin1_General_CI_AS and x.FieldName collate Latin1_General_CI_AS=f.FieldName collate Latin1_General_CI_AS;
if (select count(*) from #m)<>162 or (select count(*) from dbo.Meta_DataField)<>162 throw 50005,'tanim sayisi',1;
-- 3) secim listeleri (Sentez'in kurdugu 36 ve 37 haric)
select @c=string_agg(cast(quotename(a.name) as nvarchar(max)),','),@s=string_agg(cast('v.'+quotename(a.name) as nvarchar(max)),',') from sys.columns a where a.object_id=object_id('dbo.Meta_DataFieldValue') and a.is_identity=0 and a.name not in('RecId','FieldId') and exists(select 1 from SentezCore2026.sys.columns b where b.object_id=object_id('SentezCore2026.dbo.Meta_DataFieldValue') and b.name collate Latin1_General_BIN=a.name collate Latin1_General_BIN);
set @sql='insert dbo.Meta_DataFieldValue(FieldId,'+@c+') select m.y,'+@s+' from SentezCore2026.dbo.Meta_DataFieldValue v join #m m on m.e=v.FieldId where not exists(select 1 from dbo.Meta_DataFieldValue z where z.FieldId=m.y and z.FieldId in(36,37)) order by v.RecId'; exec(@sql);
if (select count(*) from dbo.Meta_DataFieldValue)<>196 or exists(select m.y,v.ItemOrder,cast(v.CodeValue as nvarchar(max)) collate Latin1_General_BIN a,cast(v.Explanation as nvarchar(max)) collate Latin1_General_BIN b from SentezCore2026.dbo.Meta_DataFieldValue v join #m m on m.e=v.FieldId where m.y not in(36,37) except select FieldId,ItemOrder,cast(CodeValue as nvarchar(max)) collate Latin1_General_BIN,cast(Explanation as nvarchar(max)) collate Latin1_General_BIN from dbo.Meta_DataFieldValue) throw 50006,'liste degerleri',1;
if exists(select 1 from dbo.Meta_DataField f where not exists(select 1 from sys.columns c where c.object_id=object_id('dbo.'+f.TableName) and c.name collate Latin1_General_CI_AS=f.FieldName collate Latin1_General_CI_AS)) throw 50007,'kolonsuz tanim',1;
exec('update y set UD_Nufus=e.UD_Nufus from dbo.Meta_City y join SentezCore2026.dbo.Meta_City e on e.RecId=y.RecId where e.UD_Nufus is not null');
commit; select 'TAMAM' sonuc,(select count(*) from #k) yeni_kolon,(select count(distinct tablo) from #k) tablo_sayisi; select tablo,count(*) kolon from #k group by tablo order by 1;
end try begin catch if @@trancount>0 rollback; select 'GERI ALINDI' sonuc,error_number() no,error_line() satir,error_message() mesaj; end catch
```

### SentezLive2027: birim setleri, vergi, ödeme planı, indirim, ortak listeler
- **Neden:** Kullanıcı 2026'daki dolu tablo listesinden yalnızca bunları seçti (kartlar bunlara bağlı).
- **Ne yapıldı:** SentezCore2026 (192.168.1.3) → SentezLive2027, tek transaction:
  - Aynı RecId ile: Meta_UnitSet 13, Meta_UnitSetItem 59, Meta_Bank 48, Meta_Sector 124, Meta_Town 53.130, Meta_Ctsp 32.289. Hazır 27 birimin UniversalCode değeri 2026'dan güncellendi.
  - Yeni RecId ile, 01/03/04: Erp_Tax 6/6/5, Erp_PaymentPlan 14/3/2, Erp_Discount 19/1/2.
- **Karar:** Hesap planı henüz yok. Erp_Discount.GLAccountId boş bırakıldı (2026'da 1 kayıtta dolu: şirket 7, kod 20), Erp_TaxIA (164 satır, 40'ı hesaplı) aktarılmadı. İkisi hesap planından sonra tamamlanacak.
- **Sonuç / doğrulama:** Sayılar ve tüm kolonlar iki yönlü EXCEPT ile eşit (GLAccountId ve birim setlerinde InsertedAt hariç). İlk deneme InsertedAt farkı yüzünden geri alındı, ikincisi TAMAM. Sentez ekranında bakılmadı.
- **Betik:**
```sql
use SentezLive2027
set nocount on; set xact_abort on;
begin try
begin tran;
declare @t sysname,@c nvarchar(max),@v nvarchar(max),@sql nvarchar(max),@n int,@k nvarchar(200),@bos int;
create table #s(e int,y int); insert #s select e.RecId,y.RecId from SentezCore2026.dbo.Erp_Company e join dbo.Erp_Company y on y.CompanyCode collate Latin1_General_BIN=e.CompanyCode collate Latin1_General_BIN where e.RecId in(2,5,7);
if (select count(*) from #s)<>3 throw 50001,'sirket esleme',1;
-- hedefler bos olmali (birim setleri haric)
declare h cursor local static for select n from (values('Meta_Bank'),('Meta_Sector'),('Meta_Town'),('Meta_Ctsp'),('Erp_Tax'),('Erp_PaymentPlan'),('Erp_Discount'))x(n);
open h; fetch h into @t; while @@fetch_status=0 begin
 set @sql='select @n=count(*) from dbo.'+@t+' with(tablockx,holdlock)'; exec sp_executesql @sql,N'@n int output',@n output; if @n<>0 throw 50001,'hedef bos degil',1; fetch h into @t; end; close h;
-- birim setleri: hazir 1-5 / 1-27 ayni kayitlar olmali
if (select count(*) from dbo.Meta_UnitSet with(tablockx,holdlock))<>5 or (select count(*) from dbo.Meta_UnitSetItem with(tablockx,holdlock))<>27
 or (select count(*) from dbo.Meta_UnitSet a join SentezCore2026.dbo.Meta_UnitSet b on b.RecId=a.RecId and b.SetCode collate Latin1_General_BIN=a.SetCode collate Latin1_General_BIN)<>5
 or (select count(*) from dbo.Meta_UnitSetItem a join SentezCore2026.dbo.Meta_UnitSetItem b on b.RecId=a.RecId and b.UnitSetId=a.UnitSetId and b.UnitCode collate Latin1_General_BIN=a.UnitCode collate Latin1_General_BIN)<>27 throw 50001,'birim setleri beklenen durumda degil',1;
update a set UniversalCode=b.UniversalCode,UpdatedAt=b.UpdatedAt,UpdatedBy=b.UpdatedBy from dbo.Meta_UnitSetItem a join SentezCore2026.dbo.Meta_UnitSetItem b on b.RecId=a.RecId;
-- ortak tablolar: ayni RecId
declare g cursor local static for select n from (values(1,'Meta_UnitSet'),(2,'Meta_UnitSetItem'),(3,'Meta_Bank'),(4,'Meta_Sector'),(5,'Meta_Town'),(6,'Meta_Ctsp'))x(i,n) order by i;
open g; fetch g into @t; while @@fetch_status=0 begin
 select @c=string_agg(cast(quotename(name) as nvarchar(max)),',') within group(order by column_id) from sys.columns where object_id=object_id('dbo.'+@t) and is_computed=0;
 set @sql='set identity_insert dbo.'+@t+' on; insert dbo.'+@t+'('+@c+') select '+@c+' from SentezCore2026.dbo.'+@t+' b where not exists(select 1 from dbo.'+@t+' a where a.RecId=b.RecId) order by RecId; set identity_insert dbo.'+@t+' off;'; exec(@sql);
 fetch g into @t; end; close g;
-- sirket tablolari: yeni RecId, yeni sirket no; muhasebe hesabi bos
declare f cursor local static for select n from (values('Erp_Tax'),('Erp_PaymentPlan'),('Erp_Discount'))x(n);
open f; fetch f into @t; while @@fetch_status=0 begin
 select @c=string_agg(cast(quotename(name) as nvarchar(max)),',') from sys.columns where object_id=object_id('dbo.'+@t) and is_computed=0 and is_identity=0 and name not in('CompanyId','GLAccountId');
 set @sql='insert dbo.'+@t+'(CompanyId,'+@c+') select s.y,'+@c+' from SentezCore2026.dbo.'+@t+' b join #s s on s.e=b.CompanyId order by s.y,b.RecId'; exec(@sql);
 fetch f into @t; end; close f;
-- dogrulama: tum kolonlar, iki yonlu
declare d cursor local static for select n,o from (values('Meta_UnitSet',1),('Meta_UnitSetItem',1),('Meta_Bank',1),('Meta_Sector',1),('Meta_Town',1),('Meta_Ctsp',1),('Erp_Tax',0),('Erp_PaymentPlan',0),('Erp_Discount',0))x(n,o);
open d; fetch d into @t,@bos; while @@fetch_status=0 begin
 select @c=string_agg(cast(quotename(name)+case when collation_name is not null then ' collate Latin1_General_BIN' else '' end as nvarchar(max)),',') from sys.columns where object_id=object_id('dbo.'+@t) and is_computed=0 and (@bos=1 or name not in('RecId','CompanyId','GLAccountId')) and not (@t like 'Meta_UnitSet%' and name='InsertedAt');
 set @k=case when @bos=1 then '' else 's.y,' end;
 declare @src nvarchar(max)='select '+@k+@c+' from SentezCore2026.dbo.'+@t+' b'+case when @bos=1 then '' else ' join #s s on s.e=b.CompanyId' end,
         @dst nvarchar(max)='select '+case when @bos=1 then '' else 'CompanyId,' end+@c+' from dbo.'+@t;
 -- sayi
 set @sql='select @n=(select count(*) from SentezCore2026.dbo.'+@t+' b'+case when @bos=1 then '' else ' join #s s on s.e=b.CompanyId' end+')-(select count(*) from dbo.'+@t+')'; exec sp_executesql @sql,N'@n int output',@n output; if @n<>0 begin set @k='sayi '+@t; throw 50003,@k,1; end;
 set @sql='if exists('+@src+' except '+@dst+') or exists('+@dst+' except '+@src+') set @n=1 else set @n=0'; 
 exec sp_executesql @sql,N'@n int output',@n output; if @n<>0 begin set @k='icerik '+@t; throw 50004,@k,1; end;
 fetch d into @t,@bos; end; close d;
commit; select 'TAMAM' sonuc;
end try begin catch if @@trancount>0 rollback; select 'GERI ALINDI' sonuc,error_number() no,error_line() satir,error_message() mesaj; end catch
GO
use SentezLive2027
GO
select 'birim seti|'+cast((select count(*) from Meta_UnitSet) as varchar)+'|birim|'+cast((select count(*) from Meta_UnitSetItem) as varchar)+'|banka|'+cast((select count(*) from Meta_Bank) as varchar)+'|sektor|'+cast((select count(*) from Meta_Sector) as varchar)+'|mahalle|'+cast((select count(*) from Meta_Town) as varchar)+'|gtip|'+cast((select count(*) from Meta_Ctsp) as varchar) s
union all select CompanyCode+'|vergi '+cast((select count(*) from Erp_Tax where CompanyId=c.RecId) as varchar)+'|plan '+cast((select count(*) from Erp_PaymentPlan where CompanyId=c.RecId) as varchar)+'|indirim '+cast((select count(*) from Erp_Discount where CompanyId=c.RecId) as varchar) from Erp_Company c
union all select '2026 hesapli indirim|'+cast(count(*) as varchar) from SentezCore2026.dbo.Erp_Discount where CompanyId in(2,5,7) and GLAccountId is not null
union all select '2026 hesapli vergi baglantisi|'+cast(count(*) as varchar) from SentezCore2026.dbo.Erp_TaxIA i join SentezCore2026.dbo.Erp_Tax t on t.RecId=i.TaxId where t.CompanyId in(2,5,7) and i.GLAccountId is not null
union all select 'guvenilmeyen FK|'+cast(count(*) as varchar) from sys.foreign_keys where is_not_trusted=1
```

### Ev interneti: OPNsense DNS yönlendirme ve yükleme sınırı
- **Neden:** Ev interneti yavaş geliyordu. Hat kayıpsız ve 3 ms; ilk DNS sorguları yavaştı, yükleme sırasında gecikme 162 ms'ye çıkıyordu.
- **Ne yapıldı** (http://192.168.250.1, OPNsense 26.7.11p2):
  - Services → Unbound DNS → Query Forwarding: 1.1.1.1:53 ve 8.8.8.8:53, domain boş. Apply (shaper'ın Apply'ından ayrı).
  - Firewall → Shaper: pipe `Yukleme` 45 Mbit/s FlowQueue-CoDel; queue `Yukleme-Kuyruk` ağırlık 100; rule `Yukleme siniri` INTERNET_PPPOE, ip, any→any, yön Out.
- **Sonuç / doğrulama:** Yüklerken ping ort. 162 → 6-7 ms, yükleme ~50 → ~43 Mbps. `nslookup -type=TXT o-o.myaddr.l.google.com 192.168.250.1` artık Cloudflare adresi gösteriyor. Önbellekte olmayan ad ~200-260 → ~46 ms (ilk sorgu hariç; ilk sorgudaki ~1 sn büyük olasılıkla PowerShell'in açılış süresi).
- **Açık kalan:** İndirme değişiklikten önce tek ölçümde 552, sonra 264-409 Mbps. Sebep belli değil; shaper kapatılıp karşılaştırılmadı. Yönlendirici 2 çekirdekli sanal makine, Intrusion Detection ve Maltrail açık.
- **Geri alma:** Eklenen kayıtları sil, iki sayfada da Apply.
