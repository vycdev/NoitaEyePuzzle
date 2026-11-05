"""Prospective ciphertext-only pass-through-mark screen, never a key fit."""
from ss1062_common import *
import ctypes as C
from fractions import Fraction
NAMES=['east1','west1','east2','west2','east3','west3','east4','west4','east5']
RAW_SHA='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
class Hit(C.Structure):
    _fields_=[(k,C.c_int) for k in ['i','j','s','t','u','v','d','n','rich','literal']]+[('f',C.c_int*83)]
def arr(x):return (C.c_int*len(x))(*x)
def load_eye():
    path=ROOT/'data/derived/messages.json';assert sha(path)==RAW_SHA
    rows=read(path)['messages'];rows=rows if isinstance(rows,dict) else {r['name']:r for r in rows}
    cipher=[rows[n]['values'][1:] for n in NAMES]
    raw=(json.dumps(dict(ciphertext=cipher),indent=2,sort_keys=True)+'\n').encode()
    assert hashlib.sha256(raw).hexdigest()==PACKET_SHA and list(map(len,cipher))==L
    (G/'inputs/framed_eye.json').write_bytes(raw)
    return cipher
LIB=None
def detect(rows):
    global LIB
    if LIB is None:
        LIB=C.CDLL(str(G/'detect.dylib'));LIB.discover1062.argtypes=[C.c_void_p,C.c_void_p,C.c_void_p,C.c_int]
    hits=(Hit*4096)();n=LIB.discover1062(arr(sum(rows,[])),arr(list(map(len,rows))),hits,4096);assert 0<=n<4096
    return [{k:getattr(h,k) for k in ['i','j','s','t','u','v','d','n','rich','literal']} for h in hits[:n]]
def independent(rows):
    def lcp(a,b):return next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
    cuts=[0]+[max(lcp(rows[i],rows[j]) for i in range(j)) for j in range(1,9)];out=[]
    for i,j in itertools.combinations(range(9),2):
        a,b=rows[i],rows[j]
        for d in range(24-len(a),len(b)-23):
            lo=max(cuts[i],cuts[j]-d);hi=min(len(a),len(b)-d)
            for s in range(lo,hi-23):
                f={};g={};end=s
                while end<hi:
                    x,y=a[end],b[end+d]
                    if (x in f and f[x]!=y) or (y in g and g[y]!=x):break
                    f[x]=y;g[y]=x;end+=1
                if end-s<24:continue
                if s>lo:
                    x,y=a[s-1],b[s-1+d]
                    if (x not in f or f[x]==y) and (y not in g or g[y]==x):continue
                n=end-s;lit=sum(x==y for x,y in zip(a[s:end],b[s+d:end+d]))
                if n-len(f)>=3 and 4*lit<=n:out.append(dict(i=i,j=j,s=s,t=end,u=s+d,v=end+d,d=d,n=n,rich=n-len(f),literal=lit))
    return sorted(out,key=lambda h:(h['i'],h['j'],h['s'],h['u'],h['t']))
def remove(rows,positions):
    kept=[[p for p in range(len(row)) if p not in set(pos)] for row,pos in zip(rows,positions)]
    child=[[row[p] for p in ks] for row,ks in zip(rows,kept)]
    return child,kept

def stats(rows,positions):
    child,kept=remove(rows,positions);hits=detect(child)
    joined=[h for h in hits if any(any(v!=u+1 for u,v in zip(kept[b][s:e],kept[b][s+1:e])) for b,s,e in [(h['i'],h['s'],h['t']),(h['j'],h['u'],h['v'])])]
    doubles=[dict(body=NAMES[b],left_framed=kept[b][p],right_framed=kept[b][p+1],label=x,removed_between=[k for k in positions[b] if kept[b][p]<k<kept[b][p+1]]) for b,row in enumerate(child) for p,(x,y) in enumerate(zip(row,row[1:])) if x==y]
    return dict(total_passage_length=sum(h['n'] for h in hits),windows=len(hits),window_joins=len(joined),joined_passage_length=sum(h['n'] for h in joined),doubles=doubles,hits=hits,lengths=list(map(len,child)))
def chance(counts,covered,N):
    # Uniform multiset reassignment to the N fixed sites. Exact inclusion-exclusion
    # P(K>=2)=sum_{k>=2}(-1)^k(k-1) sum_{|S|=k} choose(N-c(S),M)/choose(N,M).
    cs=[c for c in counts.values() if c>=7];A=[1];B=[0]
    for c in cs:
        oldA=A[:];oldB=B[:];A += [0]*c;B += [0]*c
        for s,(a,b) in enumerate(zip(oldA,oldB)):A[s+c]-=a;B[s+c]-=b+a
    num=sum((B[s]-A[s]+(1 if s==0 else 0))*math.comb(N-s,covered) for s in range(min(len(A),N-covered+1)))
    p=Fraction(num,math.comb(N,covered));assert 0<=p<=1
    return dict(probability=float(p),exact_numerator=str(p.numerator),exact_denominator=str(p.denominator),qualifying_labels=len(cs),covered_positions=covered,uncovered_positions=N-covered,N=N,
      law='Uniform shuffle of fixed per-label multiplicities across1027 fixed sites; copy-position mask fixed. No conditioning on repeated-label copy equalities or no-doubles. This is site reassignment,not a permutation of glyph names,which leaves the event invariant and has probability1.',formula='sum_{k>=2}(-1)^k(k-1) sum_{|S|=k} C(N-sum(c_i),M)/C(N,M)')
def freeze():
    clock('stage1_freeze_before_packet')
    source=(ROOT/'scripts/cl1030_null_detect.cpp').read_text()
    source=source.replace('int discover881(const int* flat,Hit* out,int cap)','int discover1062(const int* flat,const int* L,Hit* out,int cap)').replace('int L[]={98,102,117,101,136,123,118,119,113},O[9]={0};','int O[9]={0};')
    (ROOT/'scripts/ss1062_detect.cpp').write_text(source)
    write(R/'FACTS_FREEZE1062.json',dict(before_packet_access=True,code=pin(Path(__file__)),detector=pin(ROOT/'scripts/ss1062_detect.cpp'),prior_detector=pin(ROOT/'scripts/cl1030_null_detect.cpp'),packet_sha256=PACKET_SHA,
      marks=[28,35],chance='Exact P(at least2 count>=7 labels absent from union of all frozen-detector passage sites) under uniform multiset/site reassignment,counts and mask fixed. Name-only exchangeability is invariant and gives1; report both interpretations.',
      remove='Delete every28/35; preserve label names and per-body order. Any adjacent equality is DOUBLE_CONFLICT and stops P1 Stages2-4 without fitting.',
      decoys='200 seed1062100000+i deletions,exact same per-body deletion counts. Within each body sample uniformly without replacement from nonmark sites whose global label counts are nearest7: start exact7,expand absolute count distance only if needed to fill quota. Record expansions and removed multiplicities; approximate matching explicitly disclosed if needed.',
      metrics=['sum of maximal detected passage lengths','number of maximal windows containing at least one deletion gap on either side'],
      join_rule='JOIN_GAIN only if BOTH real metrics strictly exceed their decoy nearest-rank95th percentiles(order190 of200);otherwise JOIN_NONE. One predeclared conjunction,no posthoc metric selection.',
      detector_law='Unchanged1061/1030 min length24,rich>=3,literal<=1/4,opening cuts,bidirectional bijection,maximal sliding windows; only row lengths become arguments. Independent exhaustive detector agrees on parent,real removal,first decoy.',
      prior_disclosure='Task already supplies labels/counts/81+1+1 and E4/E5 position26. Prospective computation,not unseen discovery.',model_fits=0))
    subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/ss1062_detect.cpp'),'-o',str(G/'detect.dylib')],check=True)
def run():
    clock('stage1_before_packet_access');f=read(R/'FACTS_FREEZE1062.json');assert sha(Path(__file__))==f['code']['sha256']
    cipher=load_eye();ct=collections.Counter(sum(cipher,[]));hits=detect(cipher);assert hits==independent(cipher)
    positions=[[p for p,x in enumerate(row) if x in [28,35]] for row in cipher]
    mask={(b,p) for h in hits for b,s,e in [(h['i'],h['s'],h['t']),(h['j'],h['u'],h['v'])] for p in range(s,e)}
    absent=[x for x in range(83) if all(cipher[b][p]!=x for b,p in mask)]
    real=stats(cipher,positions);assert real['hits']==independent(remove(cipher,positions)[0]);decoys=[];matching=[]
    for i in range(200):
        rng=random.Random(1062100000+i);ps=[]
        for b,(row,pos) in enumerate(zip(cipher,positions)):
            need=len(pos);distance=0;pool=[]
            while len(pool)<need:
                pool=[p for p,x in enumerate(row) if x not in [28,35] and abs(ct[x]-7)<=distance]
                if len(pool)<need:distance+=1
            sample=sorted(rng.sample(pool,need));ps.append(sample)
            if i==0:matching.append(dict(body=NAMES[b],quota=need,count_distance=distance,pool_positions=len(pool)))
        rec=stats(cipher,ps);rec.update(seed=1062100000+i,positions=ps,removed_counts=[ct[cipher[b][p]] for b,pos in enumerate(ps) for p in pos]);decoys.append(rec)
        if i==0:assert rec['hits']==independent(remove(cipher,ps)[0])
    fields=['total_passage_length','window_joins'];q={k:sorted(d[k] for d in decoys)[189] for k in fields}
    gain=all(real[k]>q[k] for k in fields)
    write(G/'decoys.json',decoys)
    result=dict(packet=pin(G/'inputs/framed_eye.json'),counts=dict(sorted(ct.items())),mark_positions=[dict(label=x,count=ct[x],positions=[dict(body=NAMES[b],framed_index=p,raw_values_index=p+1) for b,row in enumerate(cipher) for p,y in enumerate(row) if y==x]) for x in [28,35]],
      detector_parent_windows=len(hits),parent_total_passage_length=sum(h['n'] for h in hits),absent_from_copies=absent,qualifying_absent=[x for x in absent if ct[x]>=7],chance=chance(ct,len(mask),sum(L)),
      remove_verdict='DOUBLE_CONFLICT' if real['doubles'] else 'REMOVE_FEASIBLE',real=real,decoy_matching=matching,decoy95=q,
      decoy_ranges={k:[min(d[k] for d in decoys),max(d[k] for d in decoys)] for k in fields},
      upper_tail_plus1={k:(1+sum(d[k]>=real[k] for d in decoys))/201 for k in fields},join_verdict='JOIN_GAIN' if gain else 'JOIN_NONE',decoys=pin(G/'decoys.json'),
      report_only_E4_E5=[dict(body=NAMES[b],raw_values_index=26,framed_index=25,label=cipher[b][25],opening_shared=20,offset_after_opening=5) for b in [6,8]],
      P1_status='SKIPPED_DOUBLE_CONFLICT' if real['doubles'] else 'PILOT_REQUIRED',fitted_keys=0)
    write(R/'FACTS1062.json',result);clock('stage1_complete',remove=result['remove_verdict'],join=result['join_verdict'],chance=result['chance']['probability'],doubles=real['doubles'],real_metrics={k:real[k] for k in fields},decoy95=q)
    checkpoint('checkpoint frozen mark-removal facts and decoy join screen')
if __name__=='__main__':{'freeze':freeze,'run':run}[sys.argv[1]]()
