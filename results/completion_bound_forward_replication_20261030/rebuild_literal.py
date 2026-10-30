#!/Users/vycdev/eyeloop/venv/bin/python
"""Separate literal reconstruction: no imports from the primary numerical engine."""
import collections, hashlib, itertools, json, math, pathlib, sys, time
from fractions import Fraction as Q
sys.set_int_max_str_digits(0)
ROOT=pathlib.Path(__file__).parent

def masks(s):
    masks=[set() for row in s['S']]
    for link in s['H']:
        for key,start in [('i','start'),('j','other_start')]:
            masks[link[key]].update(range(link[start],link[start]+link['length']))
    fixed={s['S'][i][t] for i in range(len(masks)) for t in masks[i] if t<=s['OPEN'][i]}
    return masks,fixed

def make_rows(s,P,mask):
    return tuple(tuple(x if t<=s['OPEN'][i] else P[x] if t in mask[i] else None for t,x in enumerate(row)) for i,row in enumerate(s['S']))

def admissible(s,rows):
    for original,row in zip(s['S'],rows):
        for label in set(v for v in row if v is not None):
            if row.count(label)>original.count(label): return False
        for a,b in zip(row,row[1:]):
            if a is not None and b is not None and a==b: return False
    return True

def weight(n,M,j): return Q(((j+1)*M+n-1)//n-(j*M+n-1)//n,M)

def literal_row(source,row,M):
    bag=list(source)
    for x in row:
        if x is not None: bag.remove(x)
    bag.sort(); distinct=set(itertools.permutations(bag)); legal=set()
    for word in distinct:
        it=iter(word); finished=tuple(next(it) if x is None else x for x in row)
        if all(a!=b for a,b in zip(finished,finished[1:])): legal.add(finished)
    pathlaws=[]
    for uniform in (False,True):
        counts=collections.defaultdict(Q)
        for indices in itertools.product(*(range(n) for n in range(len(bag),1,-1))):
            a=bag[:]; mass=Q(1)
            for n,j in zip(range(len(bag),1,-1),indices):
                mass*=Q(1,n) if uniform else weight(n,M,j)
                a[n-1],a[j]=a[j],a[n-1]
            it=iter(a); finished=tuple(next(it) if x is None else x for x in row)
            if finished in legal and mass: counts[finished]+=mass
        pathlaws.append(dict(counts))
    assert sum(pathlaws[1].values(),Q(0))==Q(len(legal),len(distinct))
    return len(legal),len(distinct),pathlaws

def row_bound(K,D,m,M):
    u=Q(K,D); low=Q(1); high=Q(1); loss=Q(0)
    for n in range(2,m+1):
        low*=Q(n*(M//n),M); high*=Q(n*((M+n-1)//n),M)
        r=M%n; loss+=Q(r*(n-r),n*M)
    return u,max(Q(0),low*u,1-high*(1-u),u-loss)

def transitions(s,mask,fixed,P):
    N=s['N']; destinations=[]
    for a in range(N):
        for b in range(N):
            new=list(P)
            if a!=b and a not in fixed and b not in fixed:
                new[a],new[b]=new[b],new[a]
                if not admissible(s,make_rows(s,new,mask)): new=list(P)
            destinations.append(tuple(new))
    return destinations

def output_law(rows,s,C,row_cache,which):
    d={():Q(1)}
    for source,row in zip(s['S'],rows):
        key=(tuple(source),row)
        if key not in row_cache: row_cache[key]=literal_row(source,row,s['M'])
        choices=row_cache[key][2][which]; p=sum(choices.values(),Q(0)); factor=sum(((1-p)**k for k in range(C)),Q(0))
        result=collections.defaultdict(Q)
        for prefix,mass in d.items():
            for word,w in choices.items(): result[prefix+(word,)]+=mass*w*factor
        d=result
    d['FAIL']=1-sum(d.values(),Q(0)); return dict(d)

def read_archived_packets(v):
    return [{(k if isinstance(k,str) else tuple(tuple(x) for x in k)):Q(p) for k,p in law} for law in v]

def reconstruct(s):
    N,M=s['N'],s['M']; mask,fixed=masks(s); identity=tuple(range(N)); cache={}; results={}
    for which in (0,1):
        counts=[int(weight(N,M,j)*M) for j in range(N)] if which==0 else [1]*N
        divisor=M if which==0 else N; dist={identity:1}
        for h in range(max(s['h'])+1):
            if h in s['h']:
                denom=divisor**(2*h); results[which,h]={k:Q(v,denom) for k,v in dist.items() if v}
            if h==max(s['h']): break
            nxt=collections.defaultdict(int)
            for P,mass in dist.items():
                if P not in cache: cache[P]=transitions(s,mask,fixed,P)
                for idx,target in enumerate(cache[P]):
                    a,b=divmod(idx,N); nxt[target]+=mass*counts[a]*counts[b]
            dist=nxt
    arch=json.loads((ROOT/'generated'/('law_'+s['name']+'.json')).read_text())
    for v in arch['endpoints']:
        actual={tuple(k):Q(p) for k,p in v['distribution']}
        assert actual==results[v['law'],v['h']],(s['name'],'endpoint',v['law'],v['h'])
    cache_rows={}; cells=[]
    for h in s['h']:
      grouped=[]
      for which in (0,1):
        groups=collections.defaultdict(Q)
        for P,p in results[which,h].items(): groups[make_rows(s,P,mask)]+=p
        grouped.append(groups)
      for C in s['C']:
        law=[]; alpha=[]
        for which in (0,1):
          distribution=collections.defaultdict(Q); a=Q(0)
          for rows,mass in grouped[which].items():
            bounds=[]
            for source,row in zip(s['S'],rows):
                key=(tuple(source),row)
                if key not in cache_rows: cache_rows[key]=literal_row(source,row,M)
                K,D,weights=cache_rows[key]; m=sum(x is None for x in row); u,ell=row_bound(K,D,m,M)
                assert ell<=sum(weights[0].values(),Q(0))
                bounds.append(ell if which==0 else u)
            a+=mass*math.prod((1-(1-p)**C for p in bounds),start=Q(1))
            for word,p in output_law(rows,s,C,cache_rows,which).items(): distribution[word]+=mass*p
          assert sum(distribution.values(),Q(0))==1
          alpha.append(a);law.append(dict(distribution))
        saved=next(x for x in arch['packets'] if x['h']==h and x['C']==C)
        assert law==read_archived_packets(saved['laws']),(s['name'],'packet',h,C)
        def totalvariation(x,y): return sum((abs(x.get(k,Q(0))-y.get(k,Q(0))) for k in x.keys()|y.keys()),Q(0))/2
        alls=totalvariation(*law); success=[1-d['FAIL'] for d in law]; common=min(alpha)
        w=[weight(N,M,j) for j in range(N)]
        eps=sum((abs(w[a]*w[b]-Q(1,N*N)) for a in range(N) for b in range(N)),Q(0))/2
        loss=Q(0)
        for i,row in enumerate(s['S']):
            m=sum(t>s['OPEN'][i] and t not in mask[i] for t in range(len(row)))
            for n in range(2,m+1): r=M%n; loss+=Q(r*(n-r),n*M)
        B=min(Q(1),h*eps+C*loss); assert alls<=B
        if all(success):
            norm=[{k:v/success[i] for k,v in d.items() if k!='FAIL'} for i,d in enumerate(law)]
            conditional=totalvariation(*norm); upper=min(Q(1),B/common) if common else Q(1); assert conditional<=upper
        else: conditional=None; upper=None
        old=Q(1,N**h)
        for i,row in enumerate(s['S']):
            m=sum(t>s['OPEN'][i] and t not in mask[i] for t in range(len(row)))
            for n in range(2,m+1): old*=Q(M//n,M)
        old_upper=min(Q(1),B/old) if old else Q(1)
        cells.append({'old_alpha':old,'old_conditional_upper':old_upper,'h':h,'C':C,'actual_all_output_TV':alls,'actual_conditional_TV':conditional,'certified_conditional_upper':upper,'certified_common_alpha':common,'certified_floor_alpha':alpha[0],'certified_ideal_alpha':alpha[1],'exact_floor_success':success[0],'exact_ideal_success':success[1],'B':B})
    return cells

def encode(x):
    s=str(x)
    return s if len(s)<=240 else {'display_approx':float(x),'exact_rational_bytes':len(s),'exact_rational_sha256':hashlib.sha256(s.encode()).hexdigest()}

def main():
    dest=ROOT/'generated'/(sys.argv[1] if len(sys.argv)>1 else 'literal_reconstruction'); dest.mkdir(exist_ok=False)
    specs=json.loads((ROOT/'SPECIFICATIONS.json').read_text())['main']; original=json.loads((ROOT/'generated'/'census_progress.json').read_text())['records']; t=time.monotonic(); records=[]
    for s,prior in zip(specs,original):
        print('rebuild',s['name'],flush=True); cells=reconstruct(s)
        for a,b in zip(cells,prior['cells']):
            for k,v in a.items(): assert (encode(v) if isinstance(v,Q) else v)==b[k],(s['name'],k,a['h'],a['C'])
        records.append({'name':s['name'],'cells':[{k:encode(v) if isinstance(v,Q) else v for k,v in a.items()} for a in cells]})
        (dest/'partial.json').write_text(json.dumps(records,sort_keys=True,indent=2)+'\n')
    print('reconstructed',len(records)*9,'cells in',time.monotonic()-t,'seconds',flush=True)
if __name__=='__main__': main()
