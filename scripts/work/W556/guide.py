"""W556. Run from repository root with python3 -B."""
import sys, random, json, hashlib, time
from pathlib import Path
from collections import Counter, defaultdict
sys.path.append('scripts/work/W483')
from screen import inputs, pattern
from blocks import physical

OUT = Path('results/work/W556')
H = 'LESSON TEN DEFEATING THE DRAGON'
S = ('THIS IS A STRATEGY GUIDE TO HELP YOU DEFEAT THE RED DRAGON THE SECRET '
     'SUPERBOSS YOU CAN FIND AT THE FIRE PEAKS AT THE END OF DISC FOUR')
NAMES = 'E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()
L = [98,102,117,101,136,123,118,119,113]
def rng(arm,i):
    return random.Random(int.from_bytes(hashlib.sha256(f'W556|{arm}|{i}'.encode()).digest(),'big'))

def load():
    data,br = inputs()
    assert (data,br) == physical()
    assert list(data)==[('east' if n[0]=='E' else 'west')+n[1] for n in NAMES]
    assert list(map(len,data.values()))==L
    table = sorted(set(sum(data.values(),[])))
    return {n:[table.index(x) for x in v] for n,v in zip(NAMES,data.values())}

def tag(t,p):
    c = Counter()
    r = []
    for x in t:
        r.append((x,c[x]%p))
        c[x]+=1
    return r

def texts(h=H,s=S):
    for sep in ('',' '):
        a,b = [sep.join(x.split()) for x in (h,s)]
        k = 'spaces' if sep else 'letters'
        yield 'S-'+k,'',b
        yield 'HS-'+k,a+sep,b
        yield 'split-'+k,a,b
        if sep:
            yield 'split-left',a+' ',b
            yield 'split-right',a,' '+b

def sites(d,k,a,b):
    if k.startswith('split'):
        for i,j in zip(NAMES,NAMES[1:]):
            if len(d[i])>len(a) and len(d[j])>len(b):
                yield ((i,len(d[i])-len(a),len(d[i])),(j,1,len(b)+1))
    else:
        for i in NAMES:
            for start in range(1,len(d[i])-len(a)-len(b)+1):
                yield ((i,start,start+len(a)+len(b)),)

def read(d,site):
    return sum([d[n][l:r] for n,l,r in site],[])

def simulate(d,i):
    rnd = rng('N1',i)
    out={}
    for n,v in d.items():
        w=v[1:]
        while True:
            rnd.shuffle(w)
            if all(x!=y for x,y in zip([v[0]]+w,w)):
                out[n]=[v[0]]+w
                break
    return out

def words(i):
    rnd=rng('words',i)
    a,b=H.split(),S.split()
    rnd.shuffle(a)
    rnd.shuffle(b)
    return ' '.join(a),' '.join(b)

def score(d,h=H,s=S,log=None):
    total=0
    for k,a,b in texts(h,s):
        pts = [pattern(tag(a+b,p)) for p in (1,2)]
        for site in sites(d,k,a,b):
            v=read(d,site)
            q=pattern(v)
            for p,r in enumerate(pts,1):
                total+=int(r==q)
                if log is not None:
                    j=next((j for j in range(len(r)) if r[j]!=q[j]),None)
                    conflict=None
                    if j is not None:
                        i=min(x for x in (r[j],q[j]) if x<j)
                        conflict=[i,j,r[j]==i]
                    log.append([k,p,site,conflict])
    return total

def plants(d):
    options=[(k,a,b,list(sites(d,k,a,b))) for k,a,b in texts() if list(sites(d,k,a,b))]
    for i in range(24):
        r=rng('plant',i)
        k,a,b,opts=options[i%len(options)]
        z=i//len(options)
        site=opts[0 if z==0 else -1] if z<2 else r.choice(opts)
        raw=pattern(tag(a+b,2))
        # Reserve outside neighbors (including the head) to avoid accidental doubles.
        avoid={d[n][j] for n,l,u in site for j in (l-1,u) if j<len(d[n])}
        alphabet=sorted(set(range(83))-avoid)
        r.shuffle(alphabet)
        x=[alphabet[sorted(set(raw)).index(t)] for t in raw]
        tie=[j for j,t in enumerate(raw) if j!=t]
        cross=[j for j in tie if raw[j]<len(a)<=j]
        j=r.choice(cross or tie)
        for err in (False,True):
            v=x.copy()
            if err:
                v[j]=next(c for c in alphabet if c not in x)
            packet={n:w.copy() for n,w in d.items()}
            off=0
            for n,l,u in site:
                packet[n][l:u]=v[off:off+u-l]
                off+=u-l
            assert all(w[0]==d[n][0] and all(c!=e for c,e in zip(w,w[1:])) for n,w in packet.items())
            assert (pattern(read(packet,site))==raw)==(not err)
            log=[]
            score(packet,log=log)
            assert [c is None for name,p,at,c in log if (name,p,at)==(k,2,site)]==[not err]
            yield packet,k,site,err,j

def main():
    t=time.monotonic()
    row=next(x for x in Path('notes/gather/GATHER_2259.md').read_text().splitlines() if x.startswith('| F2259-9 |'))
    assert H.replace('TEN','10:') in row and S.replace('DRAGON','DRAGON,').replace('FOUR','4') in row
    d=load()
    for k,a,b in texts():
        v=tag(a+b,1)
        assert pattern(v)==pattern(a+b)
        v[-1]=('!',0)
        assert pattern(v)!=pattern(a+b)
    checks=[[k,s,e,j] for _,k,s,e,j in plants(d)]
    log=[]
    total=score(d,log=log)
    nulls={'N1':[score(simulate(d,i)) for i in range(999)],
           'words':[score(d,*words(i)) for i in range(999)]}
    tails={k:(1+sum(x>=total for x in v))/1000 for k,v in nulls.items()}
    result=dict(total=total,log=log,checks=checks,nulls=nulls,tails=tails,seconds=time.monotonic()-t)
    (OUT/'primary.json').write_text(json.dumps(result)+'\n')
    print(total,len(log),Counter(x[0] for x in log),tails,{k:Counter(v) for k,v in nulls.items()},result['seconds'])
if __name__=='__main__':
    main()
