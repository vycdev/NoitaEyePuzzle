"""W615. Run with python3 -B from project root."""
import csv, hashlib, itertools, json, random, sys, time, unicodedata
from collections import Counter
from pathlib import Path
sys.path.insert(0,'scripts')
import corpus

OUT = Path('results/work/W615')
NAMES = 'E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()
A = 'WHAT IS ABOVE'.split()
B = 'IS NO LONGER EXACTLY LIKE WHAT IS BELOW'.split()
MODES = ['forward','letters','words']


def rng(arm,i):
    return random.Random(int.from_bytes(hashlib.sha256(f'W615|{arm}|{i}'.encode()).digest(),'big'))


def eyes():
    raw = corpus.load()
    rows = list(csv.DictReader(open('data/derived/trigrams.csv')))
    values = []
    for s in NAMES:
        k = ('east' if s[0]=='E' else 'west')+s[1]
        m = raw[k]
        ds = []
        for u,v in zip(m['rows'][::2],m['rows'][1::2]):
            up = list(zip(u[::3],u[1::3],v[::3]))
            dn = list(zip(v[2::3],v[1::3],u[2::3]))
            assert 3*(len(up)+len(dn))==len(u)+len(v)
            ds.extend(d for pair in itertools.zip_longest(up,dn) for d in pair if d)
        cs = [r for r in rows if r['message']==k]
        ts = corpus.triangles(m['rows'])
        assert len(ds)==len(cs)==len(ts)
        for j,(d,c,t) in enumerate(zip(ds,cs,ts)):
            assert list(d)==t['digits'] and c==dict(message=k,index=str(j),type=t['type'],
                row_pair=str(t['row_pair']),digits_base5=''.join(map(str,d)),value=str(t['value']))
        x = [int(c['digits_base5'],5) for c in cs]
        assert x==m['values'] and x[1]==66
        values.append(x[1:])
    chart = sorted(set(itertools.chain.from_iterable(values)))
    assert len(chart)==83 and sum(map(len,values))+9==len(rows)
    global HEAD
    HEAD = chart.index(66)
    return [[chart.index(v) for v in x[1:]] for x in values]


def shuffle(packet,i,arm='N'):
    r = rng(arm,i)
    ans = []
    for x in packet:
        while True:
            y=x[:]
            r.shuffle(y)
            if all(a!=b for a,b in zip([HEAD]+y,y)):
                ans.append(y)
                break
    return ans


def flags(s):
    return [(c,j%2) for c,g in itertools.groupby(unicodedata.normalize('NFC',s).upper())
            if c.isalpha() for j,_ in enumerate(g)]


def texts(i=0):
    r = rng('text',i)
    d = dict.fromkeys(A+B)
    for w in d:
        l=list(w)
        if i: r.shuffle(l)
        d[w]=''.join(l)
    a=flags(''.join(d[w] for w in A))
    v=[d[w] for w in B]
    b=''.join(v)
    return a,[flags(z) for z in [b,b[::-1],''.join(v[::-1])]]


def code(x):
    first={}
    return [first.setdefault(v,j) for j,v in enumerate(x)]


def prefix(x,y):
    return next((j for j,(a,b) in enumerate(zip(x,y)) if a!=b),len(x))


def conflict(t,y):
    for j in range(len(t)):
        for k in range(j):
            if (t[k]==t[j])!=(y[k]==y[j]):
                return j,k,'lost' if t[k]==t[j] else 'merged'
    return len(t),None,None


def windows(packet,m,n):
    for h,x in enumerate(packet):
        for j in range(len(x)-m-n+1):
            yield 'same',NAMES[h],j,NAMES[h],j+m,x[j:j+m+n]
    for h in range(0,8,2):
        z=packet[h+1]
        yield 'split',NAMES[h],0,NAMES[h+1],len(z)-n,packet[h][:m]+z[-n:]


def scan(packet,txt,detail=False):
    a,bs=txt
    m,n=len(a),len(bs[0])
    codes=[code(a+b) for b in bs]
    groups={}
    hits=best=0
    for kind,u,i,v,j,y in windows(packet,m,n):
        c=code(y)
        for mode,b,z in zip(MODES,bs,codes):
            p=prefix(z,c)
            hits+=p==m+n
            best=max(best,p)
            if detail:
                q,k,why=conflict(a+b,y)
                assert p==q
                g=groups.setdefault(kind+'_'+mode,dict(freq=Counter(),ties=[],max=-1,
                    predicted=[i for i,t in enumerate(b) if t in a]))
                g['freq'][p]+=1
                if p>g['max']:
                    g.update(max=p,ties=[],predicted_pass=sum(t in a for t in b[:max(0,p-m)]))
                if p==g['max']:
                    g['ties'].append([u,i,v,j,k,p,why])
    return (hits,max(0,best-m),best),groups


def plants(packet):
    a,bs=texts()
    m=len(a)
    for i in range(24):
        r=rng('plant',i+1)
        b=bs[i%3]
        t=a+b
        h=2*((i//3)%4)
        x=[v[:] for v in packet]
        n=len(x[h])-len(t)
        start=[0,n,n//2,0][i//6]
        w=h+(i>=18)
        end=len(x[w])-len(b) if w!=h else start+m
        avoid={HEAD,x[h][start-1] if start else HEAD,x[w][end-1],
               x[w][end+len(b)] if end+len(b)<len(x[w]) else HEAD}
        if w!=h: avoid.add(x[h][m])
        labels=r.sample(sorted(set(range(83))-avoid),len(set(t))+1)
        y=[labels[j] for j in [list(dict.fromkeys(t)).index(c) for c in t]]
        for broken in [False,True]:
            if broken:
                j=m+r.choice([j for j,c in enumerate(b) if c in a])
                y[j]=labels[-1]
            x[h][start:start+m]=y[:m]
            x[w][end:end+len(b)]=y[m:]
            assert all(l!=v for row in x for l,v in zip([HEAD]+row,row))
            z=next(row for _,u,s,v,e,row in windows(x,m,len(b))
                   if (u,s,v,e)==(NAMES[h],start,NAMES[w],end))
            assert prefix(code(t),code(z))==conflict(t,z)[0]==(j if broken else len(t))
            assert (scan(x,texts())[0][0]>0) or broken


def tails(vals,obs):
    return [(1+sum(v[i]>=o for v in vals))/(1+len(vals)) for i,o in enumerate(obs)]


if __name__=='__main__':
    start=time.monotonic()
    x=eyes()
    plants(x)
    txt=texts()
    obs,groups=scan(x,txt,True)
    result=dict(lengths=list(map(len,x)),head=HEAD,obs=obs,groups=groups,plants=[24,24])
    print(result,flush=True)
    for arm in ['N','text']:
        vals=[scan(shuffle(x,i),txt)[0] if arm=='N' else scan(x,texts(i))[0]
              for i in range(1,1000)]
        result[arm]=dict(tails=tails(vals,obs),freq=Counter(map(str,vals)))
        print(arm,result[arm],flush=True)
    result['seconds']=time.monotonic()-start
    (OUT/'crib.json').write_text(json.dumps(result,indent=1)+'\n')
