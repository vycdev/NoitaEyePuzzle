print('789_SCRIPT_ENTRY', flush=True)
import faulthandler
faulthandler.enable()
import os, sys, json, hashlib, time, math, re, itertools, collections, datetime
from pathlib import Path
D=Path(__file__).resolve().parent
ROOT=D.parents[1]
G=D/'generated'
for k in ('TMPDIR','TMP','TEMP'): os.environ[k]=str(G/'tmp')
os.environ['XDG_CACHE_HOME']=str(G/'cache')
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'): os.environ[k]='1'
IDS=[1400,1342,5186,11940,13691,13920,36190,7000,45046]
OLD=ROOT/'results/word_alphabet_20261031'
START=datetime.datetime(2026,11,1,2,10,22,tzinfo=datetime.timezone.utc)
def sha(b): return hashlib.sha256(b).hexdigest()
def canonical(x): return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
def save(name,x): (D/name).write_text(json.dumps(x,ensure_ascii=False,sort_keys=True,indent=2)+'\n')
def load(name): return json.loads((D/name).read_text())
def checkpoint(stage):
    now=datetime.datetime.now(datetime.timezone.utc)
    elapsed=(now-START).total_seconds()
    assert elapsed<10800, 'hard awake deadline'
    with (D/'CHECKPOINTS.jsonl').open('a') as f: f.write(json.dumps(dict(stage=stage,utc=now.isoformat(),elapsed_seconds=elapsed,own_cpu_seconds=time.process_time()))+'\n')
    print(stage,now.isoformat(),round(elapsed,3),flush=True)
def tokens(text):
    m=list(re.finditer(r'\S+',text))
    return [x.group().casefold() for x in m],[(x.start(),x.end()) for x in m]
def sliding(a,width):
    if len(a)<width:return []
    c=collections.Counter(a[:width]);out=[len(c)]
    for i in range(width,len(a)):
        old=a[i-width];c[old]-=1
        if c[old]==0:del c[old]
        c[a[i]]+=1;out.append(len(c))
    return out
def direct(a,w): return [len(set(a[i:i+w])) for i in range(max(0,len(a)-w+1))]
def stats(a,w=1027):
    v=sliding(a,w)
    return dict(windows=len(v),minimum=min(v) if v else None,first_minimum=v.index(min(v)) if v else None,
      counts={str(k):sum(x<=k for x in v) for k in (41,82,83)},first={str(k):next((i for i,x in enumerate(v) if x<=k),None) for k in (41,82,83)})
def require_unfiltered(original,stream,positions):
    assert positions==list(range(len(original))) and stream==original,'filtered or position-changing stream'
def ic(a):
    c=collections.Counter(a);n=len(a)
    return sum(v*(v-1) for v in c.values())/(n*(n-1)) if n>=2 else None
def controls():
    checkpoint('stage1_controls_start')
    inject=[];tuples=0
    for n in range(2,7):
      for a in range(1,n+2):
        counts=[]
        for previous in range(n):
          count=0
          for x in itertools.permutations(range(n),a):
            tuples+=1
            count+=previous not in x
          assert count==(math.perm(n-1,a) if a<=n-1 else 0)
          counts.append(count)
        inject.append(dict(N=n,A=a,admissible_per_previous=counts))
    assert tuples<100000
    banks=[]
    for n in range(2,8):
      for a in range(n+1):
        got=sum(not(set(r)&{(x+1)%n for x in r}) for r in itertools.combinations(range(n),a))
        expected=n*math.comb(n-a,a)//(n-a) if 2*a<=n else 0
        assert got==expected;banks.append(dict(N=n,A=a,count=got))
    arrays=0;comparisons=0
    for size in range(9):
      for arr in itertools.product(range(3),repeat=size):
        arrays+=1
        for w in range(1,10):
          assert sliding(arr,w)==direct(arr,w);comparisons+=1
    fixtures=[]
    for types in (41,82,83):
      a=[i%types for i in range(1027)]
      assert stats(a)['minimum']==types and stats(a)['windows']==1
      fixtures.append(dict(types=types,result=stats(a)))
    # Same full histogram: 83 types each repeated26 times. Clustered halves
    # have <=41 types in some windows, interleaving has83 in every window.
    clustered=[v for v in range(83) for _ in range(26)]
    interleaved=list(range(83))*26
    assert collections.Counter(clustered)==collections.Counter(interleaved)
    assert stats(clustered)['counts']['41']>0 and stats(interleaved)['counts']['82']==0
    assert sliding([0]*1027+[1],1027)==[1,2]
    assert stats([])['minimum'] is None and stats([0]*1026)['windows']==0
    assert ic([]) is None and ic([0]) is None and ic([0,1])==0
    for k in (41,82,83):
      a=list(range(k))+[0]*(1027-k)+[k]
      assert sliding(a,1027)==direct(a,1027)==[k,k+1]
    text='ÄITI  äiti\nÖY äyri ÅBO åbo'
    ts,sp=tokens(text)
    assert ts==['äiti','äiti','öy','äyri','åbo','åbo']
    assert all(text[a:b].casefold()==t for t,(a,b) in zip(ts,sp))
    rejected=False
    try:require_unfiltered([0,1,2,0],[0,0],[0,3])
    except AssertionError:rejected=True
    assert rejected
    save('CONTROLS.json',dict(status='PASS',injection_tuples=tuples,injections=inject,banks=banks,arrays=arrays,scanner_comparisons=comparisons,fixtures=fixtures,concentration=dict(clustered=stats(clustered),interleaved=stats(interleaved)),unicode_tokens=ts,unicode_spans=sp,filtered_as_unfiltered_rejected=rejected))
    checkpoint('stage1_controls_complete')
def theorem():
    assert load('CONTROLS.json')['status']=='PASS'
    checkpoint('stage2_theorem_start')
    closed=[];alternatives=[]
    for n in range(2,7):
      tested=legal=0
      for u in itertools.permutations(range(n)):
        inv=[u.index(i) for i in range(n)]
        for h in range(n):
          rset=set(range(n))-{h}
          for r in rset:
            lhs=r not in {u[x] for x in rset};rhs=u[h]==r
            assert lhs==rhs;tested+=1;legal+=lhs
            # Pulling emitted card at r places it at h.
            if lhs: assert inv[r]==h
      assert tested<25000
      closed.append(dict(N=n,triples=tested,legal=legal))
      count=0
      for s in itertools.permutations(range(n)):
        for h in range(n):
          for r in range(n):
            if r==h:continue
            q=s.index(r);t=list(range(n));t[h],t[q]=t[q],t[h]
            assert s[t[h]]==r
            assert (q==h)==all(t[x]==x for x in range(n))
            count+=1
      alternatives.append(dict(N=n,CIH789_legal_actions=count))
    resets=0;replays=0
    for n in range(2,7):
      h=n-1;read=list(range(n-1))
      for deck in itertools.permutations(range(n)):
        assert deck[h] not in [deck[r] for r in read];resets+=1
        for c in itertools.product(range(n),repeat=3):
          if c[0]==deck[h] or c[0]==c[1] or c[1]==c[2]:continue
          d=list(deck)
          for x in c:
            r=next(r for r in read if d[r]==x)
            d[h],d[r]=d[r],d[h]
            assert d[h]==x
          replays+=1
    save('THEOREM.json',dict(status='PASS',closed=closed,CIH789=alternatives,reset_decks=resets,continuation_replays=replays,reset_counterexample=dict(N=3,deck=[0,1,2],readers=[0,1],ciphertext=[2],admitted=False),universal_cap=82,independent_bank_cap=41,literal_H82='NOT_BUILT',new_law='CIH789 theoretical only'))
    checkpoint('stage2_theorem_complete')
if __name__=='__main__':
    {'controls':controls,'theorem':theorem}[sys.argv[1]]()
