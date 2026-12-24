import json,re,datetime
C=json.load(open('crops.json'))
MESN=['Ene','Feb','Mar','Abr','May','Jun','Jul','Ago','Sep','Oct','Nov','Dic']
def fdate(l):
    a,b=l.split('-'); return datetime.date(int(b),MESN.index(a)+1,1)
def trate(c,t):
    venc=datetime.date.fromisoformat(c['params']['fechaVenc']); nu=de=0
    for m in c['pdf']['minis']:
        d=(venc-fdate(m['fecha'])).days; x=m[t]; nu+=x['int']; de+=x['cred']*d/360
    return nu/de*100 if de else 0
def snap(x):
    r=round(x); return float(r) if abs(x-r)<0.02 else round(x,2)
SMALL={'de','del','la','el','los','las','y','e','en'}
def tc(s):
    out=[]
    for i,x in enumerate(s.lower().split()):
        out.append(x if i>0 and x in SMALL else x[:1].upper()+x[1:])
    return ' '.join(out)
FIX={'Nuevo Leon':'Nuevo León','Yucatan':'Yucatán','Veracruz de Ignacio de la Llave':'Veracruz','Michoacán de Ocampo':'Michoacán'}
LAB=[('Sorgo_TMS_Tamaulipas','sorgo-tamaulipas-tms','Sorgo · Tamaulipas Norte · TMS','Sorgo'),
('Sorgo_GMF_Tamaulipas','sorgo-tamaulipas-gmf','Sorgo · Tamaulipas Norte · GMF','Sorgo'),
('Sorgo_TMF_Tamaulipas','sorgo-tamaulipas-tmf','Sorgo · Tamaulipas Norte · TMF','Sorgo'),
('Trigo_GMF_Sonora','trigo-sonora-gmf','Trigo · Sonora · GMF','Trigo'),
('Trigo_GMF_Baja_California','trigo-bc-gmf','Trigo · Baja California (Valle de Mexicali) · GMF','Trigo'),
('Sorgo_TMF_Veracruz','sorgo-veracruz-tmf','Sorgo · Veracruz · TMF','Sorgo'),
('Ma_z_GMF_San_Luis','slp-gmf','Maíz · San Luis Potosí (Huasteca) · GMF','Maíz'),
('Ma_z_GMF_Baja_California','bc-gmf','Maíz · Baja California · GMF','Maíz'),
('Cebada_BMF_Chihuahua','cebada-chihuahua-bmf','Cebada · Chihuahua · BMF','Cebada'),
('Chile_jalape_o_BMF_Nayarit','chile-jalapeno-nayarit-bmf','Chile jalapeño · Nayarit · BMF','Chile jalapeño'),
('Chile_jalape_o_BMF_Chihuahua','chile-jalapeno-chihuahua-bmf','Chile jalapeño · Chihuahua (Centro Sur) · BMF','Chile jalapeño'),
('Chile_chilaca_seco_BMF_Chihuahua','chile-chilaca-chihuahua-bmf','Chile chilaca seco · Chihuahua · BMF','Chile chilaca seco'),
('Sorgo_BMF_Chihuahua','sorgo-chihuahua-bmf','Sorgo · Chihuahua · BMF','Sorgo'),
('Cacahuate_BMF_Chihuahua','cacahuate-chihuahua-bmf','Cacahuate · Chihuahua (Centro Sur) · BMF','Cacahuate'),
('Sorgo_BMF_Guanajuato','sorgo-guanajuato-bmf','Sorgo · Guanajuato · BMF','Sorgo'),
('Sorgo_GMF_Guanajuato','sorgo-guanajuato-gmf','Sorgo · Guanajuato · GMF','Sorgo'),
('Tomate_rojo_jitomate_BMF_San_Luis','tomate-slp-bmf','Tomate rojo · San Luis Potosí (Altiplano) · BMF','Tomate rojo (jitomate)'),
('Chile_guajillo_seco_BCF_Zacatecas','chile-guajillo-zacatecas-bcf','Chile guajillo seco · Zacatecas · BCF','Chile guajillo seco'),
('Tomate_rojo_jitomate_BMF_Zacatecas','tomate-zacatecas-bmf','Tomate rojo · Zacatecas · BMF','Tomate rojo (jitomate)'),
('Chile_mulato_seco_BMF_San_Luis','chile-mulato-slp-bmf','Chile mulato seco · San Luis Potosí (Altiplano) · BMF','Chile mulato seco'),
('Ma_z_TMF_Nayarit','nayarit-tmf','Maíz · Nayarit · TMF','Maíz'),
('Algod_n_GMF_Baja','algodon-bc-gmf','Algodón · Baja California (Valle de Mexicali) · GMF','Algodón'),
('Algod_n_GMF_Coahuila','algodon-coahuila-gmf','Algodón · Coahuila · GMF','Algodón'),
('Algod_n_BMF_Chihuahua','algodon-chihuahua-bmf','Algodón · Chihuahua · BMF','Algodón'),
('Cacahuate_TMF_Chiapas','cacahuate-chiapas-tmf','Cacahuate · Chiapas (Valles Centrales) · TMF','Cacahuate'),
('Soya_TMF_Campeche','soya-campeche-tmf','Soya · Campeche (Hopelchén) · TMF','Soya'),
('Cebada_TMF_Hidalgo','cebada-hidalgo-tmf','Cebada · Hidalgo (Altiplano) · TMF','Cebada'),
('Frijol_TMF_Chiapas','frijol-chiapas-tmf','Frijol · Chiapas (Valles Centrales) · TMF','Frijol'),
('Tomate_rojo_jitomate_BMF_Puebla','tomate-puebla-bmf','Tomate rojo · Puebla · BMF','Tomate rojo (jitomate)'),
('Sorgo_BMF_Quer','sorgo-queretaro-bmf','Sorgo · Querétaro · BMF','Sorgo'),
('Arroz_GMF_Morelos','arroz-morelos-gmf','Arroz · Morelos · GMF','Arroz'),
('Soya_TMF_Quintana_Roo','soya-quintana-roo-tmf','Soya · Quintana Roo · TMF','Soya'),
('Ma_z_TMF_Guerrero_Tierra_Caliente','guerrero-tierra-caliente-tmf','Maíz · Guerrero (Tierra Caliente y Norte) · TMF','Maíz'),
('Ma_z_TMF_Guerrero_Costa_PV','guerrero-costa-tmf-pv','Maíz · Guerrero (Costa) · TMF','Maíz'),
('Ma_z_TMF_Guerrero_Monta','guerrero-montana-tmf','Maíz · Guerrero (Montaña) · TMF','Maíz'),
('Ma_z_TMF_Guerrero_Centro','guerrero-centro-tmf','Maíz · Guerrero (Centro) · TMF','Maíz'),
('Frijol_GCF_Durango','frijol-durango-gcf','Frijol · Durango · GCF','Frijol'),
('Frijol_TCF_Durango','frijol-durango-tcf','Frijol · Durango · TCF','Frijol'),
('Ajonjol__BMF_Sinaloa','ajonjoli-sinaloa-bmf','Ajonjolí · Sinaloa · BMF','Ajonjolí'),
('Ajonjol__TMF_Sinaloa','ajonjoli-sinaloa-tmf','Ajonjolí · Sinaloa · TMF','Ajonjolí'),
('Ma_z_BMF_Zacatecas','zacatecas-bmf','Maíz · Zacatecas · BMF','Maíz'),
('Ma_z_TMF_Tlaxcala','tlaxcala-tmf','Maíz · Tlaxcala · TMF','Maíz'),
('Ma_z_TMF_M_xico','mexico-tmf','Maíz · México (Valles Altos) · TMF','Maíz'),
('Ma_z_BMF_Durango','durango-bmf','Maíz · Durango · BMF','Maíz'),
('Ma_z_GMF_Hidalgo','hidalgo-gmf','Maíz · Hidalgo · GMF','Maíz'),
('Ma_z_TMF_Morelos','morelos-tmf','Maíz · Morelos · TMF','Maíz'),
('Chiapas_Centro','chiapas-centro-tmf','Maíz · Chiapas (Centro) · TMF','Maíz'),
('Ma_z_TMF_Campeche','campeche-tmf','Maíz · Campeche (Hopelchén) · TMF','Maíz'),
('Tomate_rojo_jitomate_BMF_Nuevo','tomate-nuevo-leon-bmf','Tomate rojo · Nuevo León · BMF','Tomate rojo (jitomate)'),
('Tomate_rojo_jitomate_BMF_Hidalgo','tomate-hidalgo-bmf','Tomate rojo · Hidalgo · BMF','Tomate rojo (jitomate)'),
('Brocoli','brocoli-aguascalientes','Brócoli · Aguascalientes · BMF','Brócoli'),
('Ma_z_TMF_Yucat','yucatan-tmf','Maíz · Yucatán · TMF','Maíz'),
('Ma_z_GMF_Puebla','puebla-gmf','Maíz · Puebla · GMF','Maíz'),
('Ma_z_BMF_Chihuahua','chihuahua-bmf','Maíz · Chihuahua · BMF','Maíz'),
('Papa_BMF_Nuevo','papa-nuevo-leon-bmf','Papa · Nuevo León · BMF','Papa'),
('Mel_n','melon-coahuila-bmf','Melón · Coahuila · BMF','Melón'),
('Meseta','chiapas-meseta-gmf','Maíz · Chiapas (Meseta Comiteca) · GMF','Maíz'),
('GMF_Jalisco','jalisco-gmf','Maíz · Jalisco · GMF','Maíz'),
('Fraylesca','chiapas-fraylesca-tmf','Maíz · Chiapas (Fraylesca) · TMF','Maíz'),
('Ajonjol__TMF_Guerrero','ajonjoli-guerrero-tmf','Ajonjolí · Guerrero · TMF','Ajonjolí'),
('forrajero_BMF_Durango','durango-forrajero-bmf','Maíz forrajero · Durango · BMF','Maíz forrajero'),
('Ma_z_TMF_Quintana_Roo_PV','quintana-roo-tmf','Maíz · Quintana Roo · TMF','Maíz'),
('TMF_Jalisco','jalisco-tmf','Maíz · Jalisco · TMF','Maíz'),
('Sorgo_TMF_Morelos','sorgo-morelos-tmf','Sorgo · Morelos · TMF','Sorgo'),
('Soya_TMF_Yucat','soya-yucatan-tmf','Soya · Yucatán · TMF','Soya'),
('Soya_TMF_Veracruz','soya-veracruz-tmf','Soya · Veracruz · TMF','Soya'),
('Sorgo_TMF_Puebla','sorgo-puebla-tmf','Sorgo · Puebla · TMF','Sorgo'),
('Frijol_TCF_Zacatecas','frijol-zacatecas-tcf','Frijol · Zacatecas · TCF','Frijol'),
('Ma_z_TMF_Puebla','puebla-tmf','Maíz · Puebla · TMF','Maíz'),
('Ma_z_BMF_Guanajuato','guanajuato-bmf','Maíz · Guanajuato · BMF','Maíz'),
('Ma_z_GMF_Guanajuato','guanajuato-gmf','Maíz · Guanajuato · GMF','Maíz'),
('Sand_a','sandia-sonora-bmf','Sandía · Sonora · BMF','Sandía'),
('Arroz_TMF_Campeche','arroz-campeche-tmf','Arroz · Campeche · TMF','Arroz'),
('forrajero_GMF_Coahuila','coahuila-forrajero-gmf','Maíz forrajero · Coahuila · GMF','Maíz forrajero'),
('Michoac','michoacan-gmf','Maíz · Michoacán · GMF','Maíz'),
('Ma_z_GMF_Tamaulipas_Norte','tamaulipas-norte-gmf','Maíz · Tamaulipas Norte · GMF','Maíz'),
('Ma_z_GMF_Tamaulipas_Centro_Sur','tamaulipas-centro-sur-gmf','Maíz · Tamaulipas Centro-Sur · GMF','Maíz'),
('Sorgo_TMF_Campeche','sorgo-campeche-tmf','Sorgo · Campeche · TMF','Sorgo'),
('Papa_BMF_Sinaloa','papa-sinaloa-bmf','Papa · Sinaloa · BMF','Papa'),
('Cebada_BMF_Durango','cebada-durango-bmf','Cebada · Durango · BMF','Cebada'),
('Ma_z_GMF_Sinaloa','sinaloa-gmf','Maíz · Sinaloa · GMF','Maíz'),
('Frijol_BMF_Nayarit','frijol-nayarit-bmf','Frijol · Nayarit · BMF','Frijol'),
('Sorgo_GMF_Sinaloa','sorgo-sinaloa-gmf','Sorgo · Sinaloa · GMF','Sorgo'),
('Arroz_GMF_Nayarit','arroz-nayarit-gmf','Arroz · Nayarit · GMF','Arroz'),
('Trigo_BMF','trigo-bcs-bmf','Trigo · Baja California Sur · BMF','Trigo'),
('Ma_z_TMF_Guerrero_Costa_OI','guerrero-costa-tmf','Maíz · Guerrero (Costa) · TMF','Maíz'),
('Chile_BMF_Sinaloa','chile-sinaloa-bmf','Chile · Sinaloa · BMF','Chile'),
('Ma_z_TMF_Quintana_Roo_OI','quintana-roo-tmf-oi','Maíz · Quintana Roo · TMF','Maíz'),
('Ma_z_TMF_Veracruz','veracruz-tmf','Maíz · Veracruz · TMF','Maíz'),
('Ma_z_GMF_Sonora','sonora-gmf','Maíz · Sonora · GMF','Maíz'),
('Frijol_GMF_Sinaloa','frijol-sinaloa-gmf','Frijol · Sinaloa · GMF','Frijol'),
('Trigo_GMF_Sinaloa','trigo-sinaloa-gmf','Trigo · Sinaloa · GMF','Trigo'),
('Sorgo_BMF_Nayarit','sorgo-nayarit-bmf','Sorgo · Nayarit · BMF','Sorgo'),
('Garbanzo_BMF_Sonora','garbanzo-sonora-bmf','Garbanzo · Sonora · BMF','Garbanzo'),
('Garbanzo_GMF_Sinaloa','garbanzo-sinaloa-gmf','Garbanzo · Sinaloa · GMF','Garbanzo'),
('Ma_z_BMF_Quer','queretaro-bmf','Maíz · Querétaro · BMF','Maíz')]
def lab(k):
    ms=[(s,i,l,cu) for s,i,l,cu in LAB if s in k]
    if len(ms)!=1: raise Exception(('lab',k,[m[1] for m in ms]))
    return ms[0][1:]
out=[];ver={};flags=[]
for c in C:
    i,l,cu=lab(c['key']); p=dict(c['params']); m=dict(c['meta'])
    zona=tc(m['zona']);
    for a,b in FIX.items(): zona=zona.replace(a,b)
    if i=='brocoli-aguascalientes': m['entidad']='Aguascalientes'
    if i=='brocoli-aguascalientes': zona='Agencias de Aguascalientes (Valle de Aguascalientes - Chicalote - Venadero)'
    m['zona']=zona; m['cultivo']=cu
    for a,b in FIX.items(): m['entidad']=m['entidad'].replace(a,b)
    starts=[d for d,a in c['minis']]
    p['m1']=starts[0]; p['m2']=starts[1] if len(starts)>1 else -1; p['m3']=starts[2] if len(starts)>2 else -1; p['m4']=starts[3] if len(starts)>3 else -1
    p.pop('fechaMin',None)
    p['hastaTasa']=snap(trate(c,'h')); p['mayorTasa']=snap(trate(c,'m')); p['tramo']='mayor'
    for k in ('rendMin','rendProb','rendMax','precioMin','precioProb','precioMax','subsidios','ventaTierra','rentaHa'): p[k]=float(p[k]) if p[k] is not None else 0
    starts0=[d for d,a_ in c['minis']]
    def mini_of(m):
        j=0
        for ii,st in enumerate(starts0):
            if st<=m: j=ii
        return j
    flag=[r for r in c['rows'] if r['fin']==0 and r['no']>0]
    fixmes={}
    if flag:
        oth=[0.0]*len(starts0)
        for r in c['rows']:
            if r['fin']!=0 or r['no']==0:
                oth[mini_of(next((j for j,x in enumerate(r['mon']) if x),0))]+=r['no']
        res=[pm['h']['no']-oth[j] for j,pm in enumerate(c['pdf']['minis'])]
        for r in sorted(flag,key=lambda r:-r['no']):
            j=min(range(len(res)),key=lambda j:abs(res[j]-r['no']))
            res[j]-=r['no']; fixmes[id(r)]=starts0[j]
            print('  no-fin sin mes:',i,r['name'],r['no'],'-> ministración',j+1,'(residuo',round(res[j]),')')
    rows=[]
    G=['PREPARACIÓN DEL TERRENO','SIEMBRA','FERTILIZACIÓN','LABORES CULTURALES','RIEGOS','CONTROL DE PLAGAS, MALEZAS Y ENFERMEDADES','COSECHA, SELECCIÓN Y EMPAQUE','COMERCIALIZACIÓN','DIVERSOS']
    for r in c['rows']:
        q=r['can']*r['vec']; mes=next((j for j,x in enumerate(r['mon']) if x),0)
        nm=r['name']
        if id(r) in fixmes: mes=fixmes[id(r)]
        if r['fin']==0 and r['no']>0: flags.append((i,r['name'],r['no']))
        rows.append([r['g'],nm,r['can'],r['uni'],r['vec'],round(r['fin']/q,8),round(r['no']/q,8),round(r['jor']/q,8),mes])
    out.append({'id':i,'label':l,'meta':m,'params':p,'rows':rows})
    ver[i]={'costo':c['pdf']['costo'],'util':c['pdf']['util'],'ingreso':c['pdf']['ingreso'],'bc':c['pdf']['bc'],'cunit':c['pdf']['cunit'],'pe':c['pdf']['pe'],'avio':c['pdf']['avio'],'directo':c['pdf']['directo'],'minis':c['pdf']['minis']}
out.sort(key=lambda x:(0 if x['meta']['ciclo'].startswith('PV') else 1,x['label']))
js='const CROPS=['+',\n'.join(json.dumps(o,ensure_ascii=False,separators=(',',':')) for o in out)+'];\n'
open('data.js','w',encoding='utf-8').write(js)
json.dump(ver,open('verify.json','w'),ensure_ascii=False)
print('bytes',len(js.encode()),'crops',len(out)); print('rows fin=0,no>0:',flags)
for o in out: print(o['id'].ljust(24),o['params']['m2'],o['params']['m3'],o['params']['m4'],'h',o['params']['hastaPct'],o['params']['hastaTasa'],'m',o['params']['mayorPct'],o['params']['mayorTasa'],'|',o['meta']['zona'])
