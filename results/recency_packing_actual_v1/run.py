import hashlib, json, time
from functools import lru_cache
from pathlib import Path

root=Path(__file__).resolve().parents[2]
cat=root/'results/recency_small_pool_root_v1/actual/result.json'
expected='3d8986299c0adc5ec6196b04dba0b2566723aa44728dd27ccc5a1b1909d93576'
started=time.perf_counter()
raw=cat.read_bytes()
actual=hashlib.sha256(raw).hexdigest()
if actual != expected:
    raise RuntimeError(f'catalog hash mismatch: {actual}')
d=json.loads(raw)
assert d['tested']==95367 and d['legal_counts']=={'1':3,'2':10,'3':77}
assert sum(map(len,d['legal_pools'].values()))==90
n=83
pools=[]
for size in ('1','2','3'):
    for p in d['legal_pools'][size]:
        p=tuple(sorted(p))
        assert len(p)==int(size) and len(set(p))==len(p) and all(0<=x<n for x in p)
        pools.append(p)
by=[[] for _ in range(n)]
for p in sorted(set(pools)):
    mask=sum(1<<x for x in p)
    for x in p: by[x].append((mask,4-len(p),p))
limit=started+54.0
max_states=250000
states=0
class Capped(Exception): pass
@lru_cache(None)
def solve(rem):
    global states
    states += 1
    if states>max_states or time.perf_counter()>limit: raise Capped()
    if rem==0: return 0
    bit=rem&-rem
    x=bit.bit_length()-1
    best=solve(rem^bit)
    for mask,w,_ in by[x]:
        if mask&rem==mask:
            best=max(best,w+solve(rem^mask))
    return best
status='COMPLETE'
try:
    W=solve((1<<n)-1)
except Capped:
    status='UNKNOWN_CAPPED'
    W=None
result={'schema':'recency-packing-actual-result-v1','status':status,'catalog_path':'results/recency_small_pool_root_v1/actual/result.json','catalog_sha256':actual,'catalog_tested':d['tested'],'universe_size':n,'legal_pool_counts':{k:len(v) for k,v in d['legal_pools'].items()},'solver':'exact memoized bitmask DP, lowest remaining label branch, omit or select a compatible legal pool','state_cap':max_states,'states_entered':states,'runtime_seconds':round(time.perf_counter()-started,6),'process_cap_seconds':55,'source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
if W is not None:
    rem=(1<<n)-1; witness=[]
    while rem:
        bit=rem&-rem; x=bit.bit_length()-1; target=solve(rem)
        if solve(rem^bit)==target:
            rem^=bit; continue
        chosen=None
        for mask,w,p in by[x]:
            if mask&rem==mask and w+solve(rem^mask)==target:
                chosen=(mask,p,w); break
        if chosen is None: raise AssertionError('reconstruction failed')
        mask,p,w=chosen; witness.append({'pool':list(p),'weight':w}); rem^=mask
    assert len({x for b in witness for x in b['pool']})==sum(len(b['pool']) for b in witness)
    assert sum(b['weight'] for b in witness)==W
    result.update(max_W=W,witness_disjoint_packing=witness,necessary_K_bound=(83+W)//4,attainability_claim=False)
Path(__file__).with_name('COMPUTED_RESULT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
