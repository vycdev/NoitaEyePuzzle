"""One wider window, paired exactly to the five exchange-count draws."""
import json,struct,math,sys,subprocess,time
from shared import BASE,TMP,OUT,dump,table,seed,digest
from controls import label,rank
from target import samples
ns=[1027-9*(24+d) for d in range(2,25,2)]
den=math.lcm(*ns)
unit=[den//n for n in ns]
settings=(2,3,4,6,8)
def analyze(v):
    # All parts use the same pooled per-lag G/N.
    parts=[]
    for k in range(4):
        early=short=long=0
        for j in range(12):
            i=k*72+6*j
            a,b,c,h,g,x=v[i:i+6]
            G=b+g
            early+=c*den-a*G*unit[j]
            term=x*den-h*G*unit[j]
            if j<6:short+=term
            else:long+=term
        parts.append([early,short,long])
    return parts

def practice(lang):
    info={}
    for phase,n,target in [('ref',23000,4999),('own',2800,500),('fixed',2800,500)]:
        start=time.monotonic()
        old=TMP/('ext'+phase+lang)
        path=TMP/('wide'+phase+lang+'.tsv')
        buf=TMP/('tempwide'+lang)
        with buf.open('wb') as out:
            p=subprocess.run([TMP/'wide',str(27 if lang=='EN' else 30),str(n),str(target),
                  str(int(phase=='fixed')),str(seed('class',phase,lang))],
                  input=b''.join(map(bytes,BASE))+old.with_suffix('.bin').read_bytes(),stdout=out,stderr=subprocess.PIPE)
        if p.returncode:raise RuntimeError(p.stderr)
        totals=[list(map(int,r.split())) for r in p.stderr.splitlines()]
        assert totals==json.loads((OUT/('extended'+lang+'.json')).read_text())[phase]['totals']
        counts=[0]*40
        with old.with_suffix('.counts').open('rb') as previous,buf.open('rb') as f,path.open('w') as out:
            for _ in range(40*target):
                row=f.read(289)
                assert previous.read(289)==row
                c=row[0]
                v=struct.unpack('<288H',f.read(576))
                parts=analyze(v)
                vals=[sum(q) for q in parts]
                where=2*(c&1)+counts[c]//2%2
                print(c,vals[where],max(vals),*parts[where],file=out)
                counts[c]+=1
            assert not previous.read(1) and not f.read(1)
        assert counts==[target]*40
        buf.unlink()
        info[phase]=dict(digest(path),seconds=round(time.monotonic()-start,3))
        print(lang,phase,info[phase],flush=True)
    dump('wide'+lang+'.json',info)

def controls():
    dist={}
    for lang in ('EN','FI'):
        for phase in ('ref','own','fixed'):
            path=TMP/('wide'+phase+lang+'.tsv')
            for row in path.read_text().splitlines():
                cell,x,y,u,v,w=map(int,row.split())
                assert x==u+v+w and x<=y
                key=(settings[cell//8],label(lang,cell%8))
                d=dist.setdefault(key,dict(ref=[],own=[],fixed=[],parts=[0,0,0]))
                d[phase].append(x if phase=='ref' else y)
                if phase=='ref':
                    for j,t in enumerate((u,v,w)):d['parts'][j]+=t
    for d in dist.values():
        d['ref'].sort()
        d['ab']=[sum(z<d['ref'][49] for z in d[k]) for k in ['own','fixed']]
    return dist

def evaluate():
    tic=time.monotonic()
    dist=controls()
    result={}
    for tag,rows,B in samples():
        raw=subprocess.check_output([TMP/'wide','1999',str(seed('wide',tag,'head')),str(seed('wide',tag,'body'))],
                input=b''.join(map(bytes,B+rows)))
        assert (TMP/(tag+'.nulls')).read_bytes()[:288]==raw[:288]
        allv=[analyze(v) for v in struct.iter_unpack('<288x288H',raw)]
        assert len(allv)==3999
        best=[max(map(sum,v)) for v in allv]
        x=best[0]
        arms=[best[1:2000],best[2000:]]
        hi=[1+sum(s>=x for s in a) for a in arms]
        low=[max(rank(d['ref'],x) for (value,_),d in dist.items() if value==k) for k in settings]
        result[tag]=dict(parts=allv[0],maximum=x,upper=hi,worst=low)
        print(tag,x/den,hi,low,flush=True)
        if tag=='eyes':
            result[tag]['arms']=arms
            detail=[]
            for (k,name),d in sorted(dist.items()):
                r=d['ref']
                a,b=d['ab']
                detail.append([k,name,rank(r,x),a,b,int(a<=10 and b>=450),r[9],r[49],r[2499],
                               *[round(t/den/4999,5) for t in d['parts']]])
            table('wide.tsv','k law rank own fixed power cut002 cut01 median early short long'.split(),detail)
    dump('wide.json',dict(den=den,data=result,seconds=round(time.monotonic()-tic,3)))
if __name__=='__main__':
    if sys.argv[1]=='eyes':evaluate()
    else:practice(sys.argv[1])
