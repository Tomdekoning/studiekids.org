"""Leest de repo's Frederike en Olivier en schrijft één klein databestand voor het dashboard."""
import re,json,glob,os,sys
from datetime import datetime
from zoneinfo import ZoneInfo
B=sys.argv[1]; UIT=sys.argv[2]
DATUM=re.compile(r'\d{4}-\d\d-\d\d')
def minuten(kop):
    """Minuten uit begin/eind; 'actief ongeveer N minuten' gaat voor. None als een tijd ontbreekt."""
    a=re.search(r'actief ongeveer (\d+) minuten',kop)
    if a:return int(a[1])
    t=[]
    for k in('begin','eind'):
        r=re.search(rf'^{k}:(.*)$',kop,re.M); u=re.findall(r'(\d\d):(\d\d)',r[1].split('#')[0]) if r else []
        if not u or 'onbekend' in r[1].split('#')[0]:return None
        t.append(int(u[-1][0])*60+int(u[-1][1]))
    return t[1]-t[0] if t[1]>=t[0] else None
def kind(naam):
    R=f'{B}/{naam}'; ses=[]; nr={}
    for p in glob.glob(f'{R}/interactief/*/sessies/*.md')+glob.glob(f'{R}/leesboeken/*/sessies/*.md'):
        b=os.path.basename(p)
        if 'uploaden' in b:continue
        d=DATUM.search(b)[0]; vak='lezen' if '/leesboeken/' in p else p.split('/')[-3]
        m=re.search(r'sessie-(\d+)',b)
        if m:nr[vak,int(m[1])]=d
        ses.append([d,vak,minuten(open(p).read()[:1500]),'gesprek' if vak=='lezen' else 'sessie'])
    A=f'{R}/progressie/activiteiten.json'
    if os.path.exists(A):   # de lijst van alles wat het kind deed gaat voor de losse logs
        ses=[[a['datum'],a['vak'],a.get('minuten'),a.get('activiteit') or 'sessie'] for a in json.load(open(A))
             if a.get('activiteit') not in ('uploaden','overzicht')]   # score, max en gok blijven eruit
    ses.sort(key=lambda s:s[:2])
    ev=[];kaarten=[]
    for p in sorted(glob.glob(f'{R}/progressie/*-progressie.md')):
        vak=os.path.basename(p)[:-14]; hs={}
        blok=re.findall(r'^## (.+?) · Sessie (\d+)( \(rechtgezet\))?\n+(?:(?!## |```)[^\n]*\n+)*?```\n(.*?)```',open(p).read(),re.M|re.S)
        recht={int(n) for _,n,r,_ in blok if r}
        for h,n,r,t in reversed(blok):
            n=int(n)
            if n in recht and not r:continue
            d=nr[vak,n]; items=hs.setdefault(h,{}); sec='';nu=[]
            for l in t.split('\n'):
                if l.startswith('── '):sec=l.strip('─ ')
                m=re.match(r'(\S+)\s+(.*?)\s*\[.{10}\]\s+(\S+)(.*)',l)
                if not m:
                    v=re.match(r'   +([a-zà-ü].*)$',l)   # naam loopt door op de volgende regel
                    if v and nu:items[nu[-1]]['n']+=' '+v[1].strip()
                    continue
                c,nm,lv,rest=m[1],m[2],m[3],m[4]; lv=int(lv[0]) if lv[0].isdigit() else None
                nu.append(c); o=items.get(c); was=o['g'][-1][1] if o and o['g'] else None
                x=re.search(r'\((\d)→(\d)\)',rest); nieuw=bool(re.search(r'\b(nieuw|new)\b',rest))
                if nieuw:was=None
                if x:was=int(x[1])   # de pijl in de kaart geldt, ook als een code gesplitst is
                if r and lv is not None and was is not None and lv<was:   # rechtzetting, geen stap terug
                    o['g'][-1][1]=was=lv
                if x and (was!=int(x[1]) or lv!=int(x[2])):print('LET OP pijl past niet',naam,vak,n,c,was,lv,x[0])
                if not x and was is not None and lv!=was:print('LET OP verschil zonder pijl',naam,vak,n,c,was,lv)
                had=was is None and not nieuw   # stond al op dit level in een vorig hoofdstuk
                if lv is not None and lv!=was and not had:ev.append([d,vak,h,c,nm,was,lv])
                if nieuw or not o:o=items[c]={'g':[]}
                o.update(c=c,n=nm,s=sec)
                if lv is not None and (not o['g'] or o['g'][-1][1]!=lv):o['g'].append(['0' if had else d,lv])
            for c in list(items):
                if c not in nu:del items[c]
            hs[h]={c:items[c] for c in nu}
        for h,i in hs.items():kaarten.append({'vak':vak,'h':h,'items':list(i.values())})
    ev.sort(key=lambda e:e[0])
    toets={}
    for p in glob.glob(f'{R}/interactief/*/voortgang.md'):
        m=re.search(r'^toets: (.*)$',open(p).read()[:600],re.M)
        if m:toets[p.split('/')[-2]]=m[1]
    return {'sessies':ses,'stappen':ev,'kaarten':kaarten},toets
uit={}
for k in('frederike','olivier'):
    if not os.path.isdir(f'{B}/{k}'):sys.exit(f'repo {k} niet gevonden in {B}')
    uit[k],t=kind(k); K=uit[k]
    up=[e for e in K['stappen'] if e[5] is not None]
    print(k,'sessies',len(K['sessies']),'zonder tijd',sum(s[2] is None for s in K['sessies']),'min',sum(s[2] or 0 for s in K['sessies']),'max',max(s[2] or 0 for s in K['sessies']),'omhoog',sum(max(0,e[6]-e[5]) for e in up),'terug',[e for e in up if e[6]<e[5]],'nieuw',len(K['stappen'])-len(up),t)
nu=datetime.now(ZoneInfo('Europe/Amsterdam'))
uit['vandaag']=nu.strftime('%Y-%m-%d'); uit['gemaakt']=nu.strftime('%Y-%m-%dT%H:%M')
open(UIT,'w').write('window.VOORTGANG='+json.dumps(uit,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c')+';')
print(os.path.getsize(UIT))
