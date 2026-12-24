import re, json, glob, os, sys
sys.path.insert(0,'../work')
from parse import parse, squeeze, n, S
MIN=re.compile(r'^(\d+) (\w{3}-\d{4}) \$([\d,]+) \$([\d,]+) \$([\d,]+) \$([\d,]+) \$([\d,]+) \$([\d,]+) \$([\d,]+) \$([\d,]+) \$([\d,]+) \$([\d,]+) \$([\d,]+)')
def extra(path):
    o=parse(path)
    raw=open(path,encoding='utf-8').read()
    p1=raw.split('\f')[0]
    lines=p1.split('\n'); sq=[squeeze(l) for l in lines]
    full='\n'.join(sq)
    o['minis']=[]
    for l in sq:
        m=MIN.match(l)
        if m:
            g=[n(x) if i!=1 else x for i,x in enumerate(m.groups())]
            o['minis'].append({'n':int(g[0]),'fecha':g[1],'fin':g[2],'h':{'cred':g[3],'apo':g[4],'int':g[5],'no':g[6],'tot':g[7]},'m':{'cred':g[8],'apo':g[9],'int':g[10],'no':g[11],'tot':g[12]}})
    def f(rx,cast=str):
        m=re.search(rx,full); return cast(m.group(1)) if m else None
    o['venc']=f(r'Vencimiento (\d{4}-\d{2}-\d{2})')
    o['rend']=f(r'Rendim\. Prob\. \(ton/ha\) ([\d.]+)',float)
    o['precio']=f(r'Precio Prob\. \(\$/ton\) \$([\d,]+)',n)
    o['ingreso']=f(r'Ingreso Prob\. \(\$/ha\) \$(-?[\d,]+)',n)
    o['bc']=f(r'Relación beneficio-costo ([\d.]+)',float)
    o['costo']=f(r'Costo total \(\$\) \$([\d,]+)',n)
    o['util']=f(r'Utilidad prob\. \(\$/ha\) \$(-?[\d,]+)',n)
    o['cunit']=f(r'Costo unitario \(\$/ton\) \$([\d,]+)',n)
    o['pe']=f(r'Punto de equilibrio \(ton/ha\) ([\d.]+)',float)
    o['avio']=f(r'Avío \+ intereses ([\d.]+)',float)
    o['directo']=f(r'Costo directo ([\d.]+)',float)
    o['subsidios']=f(r'Ingresos por subsidios \$([\d,]+)',n)
    o['venta']=f(r'Compra-venta \(\$/ha\) \$([\d,]+)',n)
    o['renta']=f(r'Renta \(\$/ha\) \$([\d,]+)',n)
    o['rentac']=f(r'Renta \(\$/ha/ciclo\) \$([\d,]+)',n)
    o['siembra']=re.findall(r'Siembra (\w{3} - \d{4}) (\w{3} - \d{4})',full)[:1]
    o['cosecha']=re.findall(r'Cosecha (\w{3} - \d{4}) (\w{3} - \d{4})',full)[:1]
    o['cubre']=re.findall(r'(Primera|Segunda|Tercera|Cuarta|Quinta|Sexta|Séptima|Octava) (\w{3} - \d{4}) (\w{3} - \d{4})',full)
    o['resp']=None
    m=re.search(r'Responsable de elaboración\s+Autorizado por\n\s*(.+?)\n',  '\n'.join(squeeze(l) if False else l for l in lines))
    # responsables: line after the 'Responsable' line
    for i,l in enumerate(sq):
        if l.startswith('Responsable de elaboración'):
            nxt=sq[i+1]
            o['resp_line']=nxt
            break
    # comments: left chunk of lines between 'Comentarios:' and 'Responsable'
    com=[];on=False
    for l in lines:
        if 'Comentarios:' in l: on=True; continue
        if on and 'Responsable de elaboración' in l: break
        if on and 'Valor de la tierra' in l: pass
        if on:
            chunk=re.split(r' {3,}',l.strip())[0].strip() if l.strip() else ''
            if chunk and not re.match(r'^(Ministración|Primera|Segunda|Tercera|Cuarta|Quinta|Compra-venta|Renta|Valor de la tierra|Ingresos por|Producción|Avío|Costo|Cubre|Utilidad|Punto|Relación|Precio|Rendim|Ingreso|Vencimiento|Siembra|Cosecha|Etapa)',chunk) :
                com.append(chunk)
    o['com_lines']=com
    # sensibilidad
    ss=full.find('Análisis de sensibilidad')
    sens='\n'.join(sq).split('Análisis de sensibilidad')[-1] if 'Análisis de sensibilidad' in full else ''
    o['sens_text']=sens[:900]
    return o
if __name__=='__main__':
    res={}
    for p in sorted(glob.glob(S+'/txt/*.txt')):
        k=os.path.basename(p)[9:-4]; res[k]=extra(p)
    json.dump(res,open(S+'/work/parsed2.json','w'),ensure_ascii=False,indent=1)
    # validation
    for k,v in res.items():
        rows=v['rows']
        bad=[]
        for g in v['groups']:
            rs=[r for r in rows if r['g']==g]
            sf=sum(r['fin'] for r in rs); sn=sum(r['no'] for r in rs); sj=sum(r['jor'] for r in rs)
            sub=v['subs'].get(g)
            if sub is None: bad.append((g,'sin subtotal')); continue
            if abs(sf-sub[0])>2 or abs(sn-sub[1])>2: bad.append((g,'sum',round(sf),sub[0],round(sn),sub[1]))
            for i in range(12):
                sm=sum(r['mon'][i] for r in rs)
                if abs(sm-sub[4+i])>2: bad.append((g,'mes',i,round(sm),sub[4+i]))
        # row consistency: tot=fin+no
        for r in rows:
            if abs(r['fin']+r['no']-r['tot'])>1.5: bad.append(('row',r['name'],r['fin'],r['no'],r['tot']))
            if abs(sum(r['mon'])-r['fin'])>1.5: bad.append(('rowmon',r['name'],r['fin'],sum(r['mon'])))
        tf=sum(r['fin'] for r in rows); tn=sum(r['no'] for r in rows)
        print(k[:45].ljust(45),'cult',v['cultivo'][:12],'rows',len(rows),'fin',round(tf),'no',round(tn),'| minis',len(v['minis']),'venc',v['venc'],'rend',v['rend'],'precio',v['precio'],'costo',v['costo'],'util',v['util'],'| bad',bad[:4])
