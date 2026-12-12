"""Supply the panel multiset and the six semantic sign identities."""
from flanks import *
import sample,audit
from collections import defaultdict

def wordstreams():
    dev,test=audit.separate('FI')
    words=list(s.top(dev))
    seq=[audit.reconstruct(w,'W','FI',words,[]) for w in test]
    return (''.join(seq),[0]+list(itertools.accumulate(map(len,seq[:-max(s.L)]))))

def encode_key(v,mask,withname):
    pool=''.join(sorted(x for x in v if x.isdigit()))
    inside=''.join(c for l,h in mask for c in v[l:h] if c.isdigit())
    return pool,inside if withname else ''

def law(st,book,n,mask,runner):
    rows=defaultdict(list)
    keys=defaultdict(Counter)
    w,p=book.streams['W']
    v,pos=st['W']
    x,y=st['R']
    for i,j in enumerate(p):
        key,order=encode_key(w[j:j+n],mask,True)
        rows[key].append(x[y[i]:y[i]+n])
        keys[key][signature(v[j:j+n],mask),order]+=1
    data={'id':[],'pool':[]}
    for pool,counts in keys.items():
        t=len(pool)
        freq=Counter()
        for (k,a),m in counts.items():freq[k]+=m
        q=math.comb(n,t)
        hits=runner.count(rows[pool],freq)
        mass={}
        for k,r in zip(freq,hits):
            u=sum(z[2] for z in k)
            mass[k]=F(r*math.comb(n-sum(h-l for l,h in mask),t-u),q)
            data['pool'].append((pool,(k,''),freq[k],mass[k]/freq[k]))
        assert sum(mass.values())<=len(rows[pool])
        for (k,a),m in counts.items():
            numer=math.prod(math.perm(pool.count(c),j) for c,j in Counter(a).items())
            prob=F(numer,math.perm(t,len(a)))
            data['id'].append((pool,(k,a),m,mass[k]*prob/m))
    return data

def replay(seq,raw,tabs,rule,tag):
    r=rng('FI-name'+tag,0)
    w,p=seq
    x,y=raw
    tables=[]
    for n,mask,tab in zip(s.L,s.MASK,tabs):
        table={(pool,k):cert.floor_bin(q.numerator,q.denominator) if q else -10**8 for pool,k,m,q in tab}
        tables.append(table)
    def score(row,mask,table):
        # Recover identities from digit positions directly.
        sites=[j for j,c in enumerate(row) if c.isdigit()]
        pool=''.join(sorted(row[j] for j in sites))
        order=''.join(row[j] for j in sites if any(l<=j<h for l,h in mask)) if tag!='pool' else ''
        z=''.join('S' if c.isdigit() else c for c in row)
        return table.get((pool,(sample.event(z,mask),order)),10**8)
    def call(x):
        return x<rule['threshold'] or x==rule['threshold'] and r.random()<rule['fraction']
    N=100000
    yes=no=0
    # Draw once per panel at each independent start for W scoring,
    # use a fresh ordered injection of the same pool for each R row.
    full=[]
    for n,mask,table in zip(s.L,s.MASK,tables):
        t=[]
        for i,j in enumerate(p):
            row=w[j:j+n]
            signs=[c for c in row if c.isdigit()]
            if signs:
                v=''.join(c if c.isdigit() else 'V' if tag!='idC' and c in 'AEIOUYÄÖ' else 'C' for c in row)
                a=score(v,mask,table)
                assert a<10**8
                t.append((a,signs,x[y[i]:y[i]+n]))
            else:t.append(None)
        full.append((n,mask,table,t))
    for _ in range(N):
        a=b=0
        for n,mask,table,t in full:
            z=r.choice(t)
            if z:
                m,signs,rawrow=z
                a+=m
                row=list(rawrow)
                for j,c in zip(r.sample(range(n),len(signs)),signs):row[j]=c
                b+=score(row,mask,table)
        yes+=call(a)
        no+=call(b)
    print(tag,yes,no,flush=True)
    assert abs(yes/N-rule['value'])<.007 and no/N<=3/32+.007
    return yes,no

def coverage(book,tag):
    cut=sum(map(len,s.verse('FI')[16:33]))
    v,p=streams(book,tag!='idC')['W']
    w,_=book.streams['W']
    ans=[]
    for n,mask in zip(s.L,s.MASK):
        pairs=[]
        for region in [range(cut-max(s.L)+1),range(cut,len(p))]:
            f=Counter()
            for i in region:
                j=p[i]
                names=encode_key(w[j:j+n],mask,tag!='pool')
                f[names,signature(v[j:j+n],mask)]+=1
            pairs.append(f)
        ans.append([[sum(c for k,c in a.items() if k in b),sum(a.values()),
                     sum(c for k,c in a.items() if k in b and k[1]),
                     sum(c for k,c in a.items() if k[1])] for a,b in (pairs,pairs[::-1])])
    return ans

if __name__=='__main__':
    start=time.perf_counter()
    runner=Runner()
    roots=cert.table()
    b=s.Book('FI')
    seq=wordstreams()
    assert seq==b.streams['W']
    raw,pos=sample.corpus()['R']
    res={}
    for vowel in (True,False):
        st=streams(b,vowel)
        tabs=[law(st,b,n,m,runner) for n,m in zip(s.L,s.MASK)]
        for label in (['id','pool'] if vowel else ['id']):
            tag=label if vowel else label+'C'
            rows=[t[label] for t in tabs]
            a=power(rows,roots)
            print(tag,a['lower']['value'],a['upper']['value'],flush=True)
            a['check']=replay(seq,(raw if vowel else raw.replace('V','C'),pos),rows,a['lower'],tag)
            a['coverage']=coverage(b,tag)
            res[tag]=a
    runner.close()
    res['seconds']=time.perf_counter()-start
    (OUT/'names.json').write_text(json.dumps(res)+'\n')
