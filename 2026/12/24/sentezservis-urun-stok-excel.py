import json,re,sys,pyodbc,pandas as pd
cfg=open(sys.argv[1],encoding='utf-8-sig').read()
cs=re.search(r'"(Server=192\.168\.1\.3;Database=SentezCore2026;User ID=sa;[^"]*ERP-Okuma[^"]*)"',cfg).group(1)
p=dict(kv.split('=',1) for kv in cs.split(';') if '=' in kv)
cn=pyodbc.connect(f"DRIVER={{ODBC Driver 18 for SQL Server}};SERVER={p['Server']};DATABASE={p['Database']};UID={p['User ID']};PWD={p['Password']};Encrypt=yes;TrustServerCertificate=yes")
urun=pd.read_sql("""
SELECT i.InventoryCode [Ürün Kodu], i.InventoryName [Ürün Adı], r.ItemCode [Renk], b.ItemCode [Beden],
 (SELECT STRING_AGG(x.Barcode,', ') FROM Erp_InventoryBarcode x WHERE x.InventoryVariantId=v.RecId AND ISNULL(x.IsDeleted,0)=0) [Barkod],
 v.RecId VarId, i.RecId InvId
FROM Erp_InventoryVariant v JOIN Erp_Inventory i ON i.RecId=v.InventoryId AND i.CompanyId=2
LEFT JOIN Erp_VariantItem r ON r.RecId=v.Variant1Id LEFT JOIN Erp_VariantItem b ON b.RecId=v.Variant2Id""",cn)
stok=pd.read_sql("""
SELECT t.VarId, w.WarehouseCode+' '+w.WarehouseName Depo, SUM(t.Q) Stok FROM (
 SELECT InventoryVariantId VarId, InWarehouseId W, Quantity Q FROM Erp_InventoryReceiptItemVariant WHERE ReceiptType<100
 UNION ALL SELECT InventoryVariantId, OutWarehouseId, -Quantity FROM Erp_InventoryReceiptItemVariant WHERE ReceiptType>100 AND ReceiptType<199) t
JOIN Erp_Warehouse w ON w.RecId=t.W AND w.CompanyId=2 GROUP BY t.VarId, w.WarehouseCode, w.WarehouseName""",cn)
fy=pd.read_sql('''
SELECT InventoryId InvId, PriceCode, Price, f.ForexCode FROM (
 SELECT p.*, ROW_NUMBER() OVER (PARTITION BY p.InventoryId, p.PriceCode ORDER BY p.PriceType DESC, p.InsertedAt DESC) rn
 FROM Erp_InventoryPriceList p JOIN Erp_Inventory i ON i.RecId=p.InventoryId AND i.CompanyId=2
 WHERE p.PriceCode IN ('MLYT','KONS') AND ISNULL(p.IsDeleted,0)=0) x
LEFT JOIN Meta_Forex f ON f.RecId=x.ForexId WHERE rn=1''',cn)
fy['Price']=fy['Price'].astype(float).round(4)
fw=fy.pivot(index='InvId',columns='PriceCode',values='Price').reindex(columns=['MLYT','KONS'])
fw.columns=['MLYT Fiyatı','KONS Fiyatı']
fd=fy.pivot(index='InvId',columns='PriceCode',values='ForexCode').reindex(columns=['MLYT','KONS']).bfill(axis=1).iloc[:,0].rename('Fiyat Döviz')
urun=urun.merge(fw,left_on='InvId',right_index=True,how='left').merge(fd,left_on='InvId',right_index=True,how='left')
print('fiyat dovizleri',fy['ForexCode'].value_counts(dropna=False).to_dict(),'mlyt',fw['MLYT Fiyatı'].notna().sum(),'kons',fw['KONS Fiyatı'].notna().sum())
pv=stok.pivot_table(index='VarId',columns='Depo',values='Stok',aggfunc='sum').fillna(0)
pv=pv.loc[:,(pv!=0).any()]; pv.insert(0,'Toplam Stok',pv.sum(axis=1))
df=urun.merge(pv,left_on='VarId',right_index=True,how='left').drop(columns=['VarId','InvId']).fillna({c:0 for c in pv.columns})
df=df.sort_values(['Ürün Kodu','Renk','Beden'])
with pd.ExcelWriter(sys.argv[2],engine='openpyxl') as xw:
    df.to_excel(xw,index=False,sheet_name='Urunler'); ws=xw.sheets['Urunler']
    ws.freeze_panes='A2'; ws.auto_filter.ref=ws.dimensions
    for col in ws.columns: ws.column_dimensions[col[0].column_letter].width=min(45,max(10,len(str(col[0].value))+2))
print(len(df),'satir;',(df['Toplam Stok']>0).sum(),'stoklu;',(df['Toplam Stok']<0).sum(),'eksi; barkodsuz',df['Barkod'].isna().sum(),'; toplam',df['Toplam Stok'].sum(),'; depolar',list(pv.columns)[1:])
