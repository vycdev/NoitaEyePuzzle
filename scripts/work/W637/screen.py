"""Run from repository root with python3 -B."""
import hashlib, random, re, sys, json, time, unicodedata
from pathlib import Path
from collections import Counter
sys.path.append('scripts/work/W621')
import link
from link import base, NAMES, K, transfers, scan

OUT = Path('results/work/W637')
def rng(arm,i):
    return random.Random(int.from_bytes(hashlib.sha256(f'W637|{arm}|{i}'.encode()).digest(),'big'))
link.rng=rng

def verses():
    chapters=[]
    for j,line in enumerate(K.read_text(encoding='utf-8-sig').splitlines(),1):
        if line.startswith('*** END OF THE PROJECT GUTENBERG'): break
        if (len(line)-len(line.lstrip(' ')) in (2,3,4) and line.strip().endswith(' runo')
            and line.split()[0].istitle() and len(line.split())==2):
            chapters.append({})
        elif chapters and line.strip():
            chapters[-1][j]=re.findall(r'[^\W\d_]+',unicodedata.normalize('NFC',line).upper())
    assert len(chapters)==50
    return chapters

def sources():
    book=verses()
    hits=[]
    for key in ['ENÄMPI ELÄVIN SILMIN','SILMÄN ISKU IKKUNOILTA']:
        hits.append([(k,i) for k,r in enumerate(book,1) for i,w in r.items()
                     if any(w[j:j+3]==key.split() for j in range(len(w)))])
    assert hits==[[(6,2390),(10,3712)],[(28,13766)]]
    return hits,[book[k-1][i]+book[k-1][i+1] for (k,i),*_ in hits]

def pattern(words,mode):
    t=[];free=[];last=None
    for w in words:
        for i,c in enumerate(w):
            z=c+('^' if mode and not i else '')
            flag=1-flag if z==last else 0
            last=z
            t.append((z,flag))
            free.append(not w.startswith('SILM'))
    return t,free

def info(a,b):
    d=transfers(a,b)
    d['common']=sorted(set(a[0])&set(b[0]))
    d['qualifies']=len(d['targets'])>=4 and len(d['outside'])>=2
    return d

def count(words,x):
    n=0
    for mode in range(2):
        a,b=[pattern(w,mode) for w in words]
        hits=scan(a[0],b[0],x)[0]
        if hits and info(a,b)['qualifies']: n+=len(hits)
    return n

def run():
    start=time.monotonic()
    hits,words=sources()
    x=base.eyes()
    assert base.HEAD==66 and all(a!=b for row in x for a,b in zip([66]+row,row))
    report=dict(occurrences=hits,words=words,lengths=list(map(len,x)),modes=[])
    for mode in range(2):
        a,b=[pattern(w,mode) for w in words]
        stripped=[pattern([v for v in w if not v.startswith('SILM')],mode) for w in words]
        plants=link.plants(a,b,x,mode)
        good,u,v=scan(a[0],b[0],x,True)
        menu=sum((len(r)+1-len(a[0]))*(len(s)+1-len(b[0]))
                 for i,r in enumerate(x) for j,s in enumerate(x) if i!=j)
        report['modes'].append(dict(mode=mode,plants=plants,placements=menu,hits=good,
            A=u,B=v,transfer=info(a,b),deleted=info(*stripped)))
    obs=count(words,x)
    report['obs']=obs
    for tag in ['N','text']:
        values=[]
        for i in range(1,1000):
            w,y=(words,link.shuffled(x,i)) if tag=='N' else (link.scrambled(words,i),x)
            values.append(count(w,y))
        report[tag]=dict(hist=Counter(values),tail=(1+sum(v>=obs for v in values))/1000)
    report['seconds']=time.monotonic()-start
    (OUT/'screen.json').write_text(json.dumps(report,ensure_ascii=False,indent=1)+'\n')
    print(report['seconds'],obs,report['N'],report['text'])
if __name__=='__main__': run()
