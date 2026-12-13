"""CSV-only comparison via last occurrence, plus Follow-up A."""
import csv,json,random,hashlib,time
from collections import Counter
import crib as c

names='E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()
starts=[21,5,5]
orders=[list(range(6)),list(reversed(range(6))),[4,5,0,1,2,3]]


def raw():
    rows={k:[] for k in names}
    for r in csv.DictReader(open('data/derived/trigrams.csv')):
        k=r['message'][0].upper()+r['message'][-1]
        if int(r['index'])>1:
            rows[k].append(int(r['value']))
    return rows


def controls(i,arm,rows):
    r=random.Random(int(hashlib.sha256(f'W615|{arm}|{i}'.encode()).hexdigest(),16))
    out={}
    for k,row in rows.items():
        y=row[:]
        if arm=='N':
            while True:
                y=list(row)
                r.shuffle(y)
                if y[0]!=66 and all(y[j-1]!=y[j] for j in range(1,len(y))):
                    break
        out[k]=y
    w={}
    for word in 'WHAT IS ABOVE NO LONGER EXACTLY LIKE BELOW'.split():
        l=list(word)
        if arm=='text': r.shuffle(l)
        w[word]=''.join(l)
    def flag(t):
        result=''
        for v in t:
            result+=v.lower() if result.endswith(v) else v
        return result
    a=flag(w['WHAT']+w['IS']+w['ABOVE'])
    z=[w[t] for t in 'IS NO LONGER EXACTLY LIKE WHAT IS BELOW'.split()]
    b=''.join(z)
    bs=[flag(b),flag(b[::-1]),flag(''.join(reversed(z)))]
    if not i:
        assert bs==['ISNOLONGEREXACTLYLIKEWHATISBELOW','WOLEBSITAHWEKILYLTCAXEREGNOLONSI',
                    'BELOWISWHATLIKEeXACTLYLONGERNOIS']
    return out,a,bs


def prev(y):
    last={}
    ds=[]
    for j,k in enumerate(y):
        ds.append(j-last.get(k,-1000))
        last[k]=j
    return ds


def length(t,y,s):
    for j,d in enumerate(t):
        v=y[s+j]
        if d!=v and min(d,v)<=j:
            return j
    return len(t)


def placements(rows):
    for k,r in rows.items():
        d=prev(r)
        for s in range(len(r)-42):
            yield 'same',k,s,k,s+11,d,s
    for j in '1234':
        u,v='E'+j,'W'+j
        yield 'split',u,0,v,len(rows[v])-32,prev(rows[u][:11]+rows[v][-32:]),0


def repeat(x,y,o):
    return sum(x[j]==z for j,z in zip(o,y))


def replay(rows,a,bs,receipt=None):
    td=[prev(a+b) for b in bs]
    hit=best=0
    freq=Counter()
    ties=[]
    relaxed=[Counter() for _ in bs]
    intact=[Counter() for _ in bs]
    for kind,u,s,v,j,d,pos in placements(rows):
        x=rows[u][s:s+6]
        for l,(t,o,off) in enumerate(zip(td,orders,starts)):
            z=length(t,d,pos)
            group=kind+'_'+c.MODES[l]
            if receipt:
                freq[group,z]+=1
                g=receipt['groups'][group]
                if z==g['max']:
                    q=next(m for m in g['ties'] if m[:4]==[u,s,v,j])
                    k=q[4]
                    y=rows[u][s:s+11]+rows[v][j:j+32]
                    assert ((a+bs[l])[k]==(a+bs[l])[z]) != (y[k]==y[z])
            hit+=z==43
            best=max(best,z)
            m=repeat(x,rows[v][j+off:j+off+6],o)
            relaxed[l][m]+=1
            if z>=11: intact[l][m]+=1
            if receipt: ties.append([m,group,u,s,v,j])
    if receipt:
        assert freq==Counter({(k,int(i)):n for k,g in receipt['groups'].items() for i,n in g['freq'].items()})
    mx=max(map(max,relaxed))
    return (hit,max(0,best-11),best),(sum(q[6] for q in relaxed),mx),dict(
        relaxed=relaxed,intact=intact,ties=[t for t in ties if t[0]==mx])


def all_locations(rows,a,bs):
    out=[]
    loc=[(k,i,y[i:i+11]) for k,y in rows.items() for i in range(len(y)-10)]
    good=[(k,i,x) for k,i,x in loc if length(prev(a),prev(x),0)==11]
    valid={(k,i) for k,i,x in good}
    right=[(k,i,y[i:i+32]) for k,y in rows.items() for i in range(len(y)-31)]
    for b in bs:
        t=prev(a+b)
        alone=Counter(length(prev(b),prev(y),0) for _,_,y in right)
        joint=Counter()
        ties=[]
        total=0
        for u,i,x in loc:
            for v,j,y in right:
                if u==v and max(i,j)<min(i+11,j+32): continue
                total+=1
                if (u,i) not in valid: continue
                z=length(t,prev(x+y),0)-11
                if not joint or z>max(joint): ties=[]
                joint[z]+=1
                if z==max(joint): ties.append([u,i,v,j])
        out.append(dict(total=total,alone=alone,joint=joint,ties=ties))
    return dict(first=len(loc),valid=sorted(valid),second=len(right),
                diversity=Counter(len(set(y)) for k,i,y in right),modes=out)


if __name__=='__main__':
    start=time.monotonic()
    rows=raw()
    for o in orders:
        assert repeat(range(6),o,o)==6 and repeat(range(6),[9]+o[1:],o)==5
    receipt=json.loads((c.OUT/'crib.json').read_text())
    _,a,bs=controls(0,'E',rows)
    obs,rep,detail=replay(rows,a,bs,receipt)
    assert list(obs)==receipt['obs']
    result=dict(obs=obs,repeat=rep,detail=detail,wide=all_locations(rows,a,bs))
    print(result,flush=True)
    for arm in ['N','text']:
        vals=[]
        f=Counter()
        for i in range(1,1000):
            x,y,_=replay(*controls(i,arm,rows))
            vals.append(y)
            f[str(x)]+=1
        assert f==receipt[arm]['freq']
        result[arm]=dict(freq=Counter(map(str,vals)),tails=c.tails(vals,rep))
        print(arm,result[arm],flush=True)
    result['seconds']=time.monotonic()-start
    (c.OUT/'replay.json').write_text(json.dumps(result,indent=1)+'\n')
