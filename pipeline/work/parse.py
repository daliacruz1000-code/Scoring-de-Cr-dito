import re, json, sys, glob, os
S='..'
MONEY=r'\$(-?[\d,]+)'
ROW=re.compile(r'^(?P<name>.+?) (?P<can>[\d.]+) ?(?P<uni>[^\d\s]\S*) (?P<vec>[\d.]+) \$(?P<fin>-?[\d,]+) \$(?P<no>-?[\d,]+) \$(?P<tot>-?[\d,]+) (?P<jor>[\d.]+)(?P<mon>(?: \$-?[\d,]+){12})\s*$')
SUB=re.compile(r'^Subtotales: \$(-?[\d,]+) \$(-?[\d,]+) \$(-?[\d,]+) ([\d.]+)((?: \$-?[\d,]+){12})\s*$')
HEAD=re.compile(r'^[A-ZÁÉÍÓÚÑÜ][A-ZÁÉÍÓÚÑÜ ,\.\-/\(\)]+$')
def n(s): return float(s.replace(',',''))
def squeeze(l): return re.sub(r' {2,}',' ',l).strip()
def parse(path):
    raw=open(path,encoding='utf-8').read()
    pages=raw.split('\f')
    out={'rows':[], 'groups':[], 'subs':{}}
    lines=[l for p in pages for l in p.split('\n')]
    sq=[squeeze(l) for l in lines]
    full='\n'.join(sq)
    # header
    m=re.search(r'Cultivo: (.+?) Ciclo: (.+)',sq[0] if sq else '')
    for l in sq[:12]:
        m=re.search(r'Cultivo: (.+?) Ciclo: (.+)$',l)
        if m: out['cultivo']=m.group(1).strip(); out['ciclo']=m.group(2).strip()
        m=re.search(r'Zona: (.+?) Tecnología: (.+)$',l)
        if m: out['zona']=m.group(1).strip(); out['tecnologia']=m.group(2).strip()
        m=re.search(r'Modalidad: (.+?) Estatus: (.+)$',l)
        if m: out['modalidad']=m.group(1).strip(); out['estatus']=m.group(2).strip()
    # entidad: line after 'Resumen de costos'
    for i,l in enumerate(sq):
        if l.startswith('Resumen de costos'):
            out['entidad']=squeeze(lines[i+1]).split(' Modalidad:')[0].strip() if False else None
            break
    # find entity: third header line begins with entity then Modalidad:
    for l in sq[:8]:
        m=re.match(r'^(.+?) Modalidad: ',l)
        if m: out['entidad']=m.group(1).strip()
    # months header
    m=re.search(r'Concepto Finan\. No finan\. Total Jornales ((?:\w{3}-\d{4} ?)+)',full)
    out['meses']=m.group(1).split() if m else None
    # memoria
    ms=full.find('Memoria de cálculo'); ss=full.find('Análisis de sensibilidad')
    mem=full[ms:ss]
    grp=None
    for l in mem.split('\n'):
        if l.startswith('Es necesario') or l.startswith('Los datos') or l.startswith('correspondiente.') or 'Página' in l or l.startswith('Actualización'): continue
        r=ROW.match(l)
        if r:
            d=r.groupdict(); mon=[n(x) for x in re.findall(r'\$(-?[\d,]+)',d['mon'])]
            out['rows'].append({'g':grp,'name':d['name'],'can':n(d['can']),'uni':d['uni'],'vec':n(d['vec']),'fin':n(d['fin']),'no':n(d['no']),'tot':n(d['tot']),'jor':n(d['jor']),'mon':mon})
            continue
        s=SUB.match(l)
        if s:
            out['subs'][grp]=[n(s.group(1)),n(s.group(2)),n(s.group(3)),n(s.group(4))]+[n(x) for x in re.findall(r'\$(-?[\d,]+)',s.group(5))]
            continue
        if HEAD.match(l) and not l.startswith('MEMORIA'):
            grp=l; out['groups'].append(l)
        elif l and not l.startswith(('Sistema','Memoria','Cultivo','Zona','Costos','Concepto','Modalidad','Aguascal')) :
            out.setdefault('unparsed',[]).append(l)
    return out
if __name__=='__main__':
    res={}
    for p in sorted(glob.glob(S+'/txt/*.txt')):
        k=os.path.basename(p)[9:-4]
        res[k]=parse(p)
    json.dump(res,open(S+'/work/parsed1.json','w'),ensure_ascii=False,indent=1)
    for k,v in res.items():
        print(k,'|',v.get('cultivo'),v.get('entidad'),v.get('tecnologia'),'|rows',len(v['rows']),'|meses0',(v['meses'] or [None])[0])
        print('   groups:',v['groups'])
        if v.get('unparsed'): print('   UNPARSED:',v['unparsed'][:6])
