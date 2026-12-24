import json,re,datetime,glob,os,sys
sys.path.insert(0,'.')
from parse import squeeze,n,S
d=json.load(open('parsed2.json'))
MES={'Ene':0,'Feb':1,'Mar':2,'Abr':3,'May':4,'Jun':5,'Jul':6,'Ago':7,'Sep':8,'Oct':9,'Nov':10,'Dic':11}
def off(lbl,m0):  # lbl 'Abr - 2026' or 'Abr-2026'
    a=re.match(r'(\w{3}) ?- ?(\d{4})',lbl); m,y=a.group(1),int(a.group(2))
    b=re.match(r'(\w{3})-(\d{4})',m0); m0m,m0y=b.group(1),int(b.group(2))
    return (y*12+MES[m])-(m0y*12+MES[m0m])
# raw files by key to get responsables and entidad
raw={}
for p in glob.glob(S+'/txt/*.txt'):
    raw[os.path.basename(p)[9:-4]]=open(p,encoding='utf-8').read()
def resp(k):
    L=raw[k].replace('\f','\n').split('\n')
    for i,l in enumerate(L):
        if 'Responsable de elaboración' in l:
            for j in range(i+1,i+4):
                if L[j].strip():
                    parts=re.split(r' {2,}',L[j].strip())
                    return parts
    return []
def head(k,key):
    t='\n'.join(squeeze(x) for x in raw[k].split('\f')[0].split('\n')[:25])
    pats={'modalidad':r'Modalidad: (.+?)(?: Estatus:|\n|$)','estatus':r'Estatus: (\w+)','tecnologia':r'Tecnología: (\w+)','ciclo':r'Ciclo: (.+?)(?:\n|$)'}
    m=re.search(pats[key],t); return m.group(1).strip() if m else ''
def entidad(k):
    L=[squeeze(x) for x in raw[k].split('\f')[0].split('\n') if x.strip()]
    for i,l in enumerate(L):
        if l.startswith('Resumen de costos'):
            nxt=L[i+1]; return re.split(r' Modalidad:',nxt)[0].strip()
    return None
ACR={'map','dap','kcl','uan','npk','tsp','od','sg','df','sc','ec','wg','sl','wp','sp','ga','fs','wdg','sa','ph'}
SMALL={'de','del','la','el','los','las','en','y','e','a','con','por','para','al','o','u'}
def pretty(s):
    s=re.sub(r'\s+',' ',s.strip())
    toks=s.lower().split(' ')
    out=[]
    for i,t in enumerate(toks):
        core=re.sub(r'[^\wáéíóúñü]','',t)
        if re.search(r'\d',t) and re.search(r'[a-z]',t) and len(core)<=6 and not re.match(r'^\(?\d+[-\d]*\)?$',t): t=t.upper() if re.search(r'\d[a-z]|[a-z]\d',t) else t
        if core in ACR: t=t.upper()
        out.append(t)
    r=' '.join(out)
    r=r[:1].upper()+r[1:]
    # close open parentheses
    if r.count('(')>r.count(')'): r+=')'
    return r
GR=['PREPARACIÓN DEL TERRENO','SIEMBRA','FERTILIZACIÓN','LABORES CULTURALES','RIEGOS','CONTROL DE PLAGAS, MALEZAS Y ENFERMEDADES','COSECHA, SELECCIÓN Y EMPAQUE','COMERCIALIZACIÓN','DIVERSOS']
NAMEPAT=re.compile(r'^[A-ZÁÉÍÓÚÑ][^\d$:]*( [^\d$:]+)+$')
def comlines(k):
    L=raw[k].split('\f')[0].split('\n'); out=[]; on=False
    for l in L:
        if 'Comentarios:' in l: on=True; rest=l.split('Comentarios:',1)[1]; rest=re.split(r' {3,}',rest.strip())[0].strip() if rest.strip() else ''; 
        elif on:
            if l.startswith(('Es necesario precisar','Los datos sobre')) or 'Responsable de elaboración' in l and l.startswith(' '*5) is False: break
            if not l.strip() or l[:1]==' ': continue
            rest=re.split(r' {3,}',l.strip())[0].strip()
        else: continue
        if rest and not rest.startswith('Cubre'): out.append(rest)
    return out
def resp2(k):
    L=raw[k].split('\f')[0].split('\n'); on=False
    best=[]
    for l in L:
        if 'Comentarios:' in l: on=True
        if not on: continue
        ch=[c.strip() for c in re.split(r' {3,}',l.strip()) if c.strip()]
        if len(ch)==2 and all(NAMEPAT.match(c) and not re.search(r'Responsable|Autorizado|Ministración|Cubre|Valor|Utilidad|Costo|Punto|Ingreso|Precio|Relación|Producción|Avío|Etapa|Siembra|Cosecha|Vencim',c) for c in ch):
            best=ch
    return best
def comments(lines):
    paras=[];cur=''
    for l in lines:
        if cur and re.search(r'[.:;]$',cur) and re.match(r'^[A-ZÁÉÍÓÚÑ¿¡0-9]',l): paras.append(cur);cur=l
        else: cur=(cur+' '+l).strip()
    if cur: paras.append(cur)
    return '\n'.join(paras)
def sens(v,k):
    t='\n'.join(squeeze(x) for x in raw[k].split('Análisis de sensibilidad')[-1].split('\n'))
    mn=re.findall(r'Mínimo ([\d.]+)',t); mx=re.findall(r'Máximo ([\d.]+)',t)
    pmn=re.findall(r'Mínimo \$([\d,]+)',t); pmx=re.findall(r'Máximo \$([\d,]+)',t)
    return (float(mn[0]),float(mx[0]),n(pmn[0]),n(pmx[0])) if mn and mx and pmn and pmx else None
seen={}
crops=[]
dup_note=[]
for k,v in d.items():
    sig=json.dumps([v['rows'],v['minis'],v['costo']],sort_keys=True)
    if sig in seen: dup_note.append((k,seen[sig])); continue
    seen[sig]=k
    m0=v['meses'][0]
    # credit params
    venc=datetime.date.fromisoformat(v['venc'])
    MESN=['Ene','Feb','Mar','Abr','May','Jun','Jul','Ago','Sep','Oct','Nov','Dic']
    def fdate(lbl):
        a,b=lbl.split('-'); return datetime.date(int(b),MESN.index(a)+1,1)
    def rate(t):
        rs=[]
        for m in v['minis']:
            x=m[t];days=(venc-fdate(m['fecha'])).days
            if x['cred'] and days: rs.append(x['int']/(x['cred']*days/360)*100)
        return sum(rs)/len(rs) if rs else 0
    pct=lambda t: (lambda x: float(round(x)) if abs(x-round(x))<0.05 else round(x,2))(v['minis'][0][t]['cred']/v['minis'][0]['fin']*100)
    cubre=[(off(a,m0),off(b,m0)) for (_,a,b) in v['cubre']]
    sv=sens(v,k)
    rp=resp(k)
    if len(rp)<2: rp=resp2(k)
    c={
      'key':k,'file':k,
      'meta':{'entidad':entidad(k) or '', 'cultivo':v['cultivo'],'zona':v['zona'],'modalidad':v.get('modalidad') or head(k,'modalidad'),'ciclo':v['ciclo'],'tecnologia':v['tecnologia'],'estatus':v.get('estatus') or head(k,'estatus'),
              'responsable':rp[0] if len(rp)>0 else '', 'autoriza':rp[1] if len(rp)>1 else '', 'comentarios':comments(comlines(k))},
      'params':{'rendMin':sv[0],'rendProb':v['rend'],'rendMax':sv[1],'precioMin':sv[2],'precioProb':v['precio'],'precioMax':sv[3],'subsidios':v['subsidios'] or 0,
                'mesInicio':None,'siembraDe':off(v['siembra'][0][0],m0),'siembraA':off(v['siembra'][0][1],m0),'cosechaDe':off(v['cosecha'][0][0],m0),'cosechaA':off(v['cosecha'][0][1],m0),
                'fechaVenc':v['venc'],'baseDias':360,'hastaPct':pct('h'),'hastaTasa':round(rate('h'),2),'mayorPct':pct('m'),'mayorTasa':round(rate('m'),2),
                'ventaTierra':v['venta'],'rentaHa':v['renta'],'ciclosAnio':round(v['renta']/v['rentac']) if v['rentac'] else 1},
      'meses0':m0,'minis':cubre,
      'rows':[{'g':GR.index(r['g']),'name':pretty(r['name']),'can':r['can'],'uni':r['uni'],'vec':r['vec'],'fin':r['fin'],'no':r['no'],'jor':r['jor'],'mes':next((i for i,x in enumerate(r['mon']) if x),0),'mon':r['mon']} for r in v['rows']],
      'pdf':{'fin':sum(r['fin'] for r in v['rows']),'costo':v['costo'],'ingreso':v['ingreso'],'util':v['util'],'bc':v['bc'],'cunit':v['cunit'],'pe':v['pe'],'avio':v['avio'],'directo':v['directo'],'minis':v['minis']},
    }
    mm=re.match(r'(\w{3})-(\d{4})',m0); c['params']['mesInicio']=f"{mm.group(2)}-{MESN.index(mm.group(1))+1:02d}"
    # fechaMin per ministración
    crops.append(c)
json.dump(crops,open('crops.json','w'),ensure_ascii=False,indent=1)
print('duplicados:',dup_note)
for c in crops:
    p=c['params']
    print(c['key'][:42].ljust(42),c['meta']['cultivo'][:8],c['meta']['entidad'][:12].ljust(12),c['meta']['tecnologia'],'ini',p['mesInicio'],'sie',p['siembraDe'],p['siembraA'],'cos',p['cosechaDe'],p['cosechaA'],'minis',c['minis'],'h%',p['hastaPct'],p['hastaTasa'],'m%',p['mayorPct'],p['mayorTasa'],'rend',p['rendMin'],p['rendProb'],p['rendMax'],'pr',p['precioMin'],p['precioProb'],p['precioMax'],'ciclos',p['ciclosAnio'],'subs',p['subsidios'])
    print('    resp:',c['meta']['responsable'],'|',c['meta']['autoriza'])
