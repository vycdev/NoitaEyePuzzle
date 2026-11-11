"""Replay the old frozen phase instrument before the PHASEFIT pilot."""
from pf1295_common import *
from pf1295_run import guard, IX, OLD

guard('stage0_before')
pins=[]
for p in read(OLD/'PROTOCOL.json')['code_pins']+read(OLD/'STAGE0.json')['pins']:
    assert pin(ROOT/p['path'])==p; pins.append(p)
assert pin(ROOT/read(OLD/'STAGE0.json')['geometry']['path'])==read(OLD/'STAGE0.json')['geometry']
assert len(CELLS)==918
roundtrips=[]
for i in range(3):
    rng=random.Random(1293000000000+i);pt=[[rng.randrange(A) for _ in range(n)] for n in L]
    for d,children in NODES:
        parent=pt[children[0][0]][:];used=set()
        for child in children:
            prefix=parent[:d];v=next(x for x in range(A) if x not in used);used.add(v)
            for b in child:pt[b][:d]=prefix;pt[b][d]=v
    key,rs,moves,_=draw_key(1293000100000+i)
    ct=encode(pt,key,rs,moves);check(ct,pt,key,rs,moves)
    assert base['encrypt'](pt,key,N)==ct and base['decrypt'](ct,key,N)==pt
    roundtrips.append(dict(seed=1293000100000+i,characters=sum(L),passed=True))
key,rs,moves,_=draw_key(1293000200000,'ADVANCE')
dense=[[(b+t)%A for t in range(2*N)] for b in range(A)]
ct=encode(dense,key,rs,moves);assert decode(ct,key,rs,moves)==dense
for g in range(N):
    observed={t for row in ct for t,y in enumerate(row) if y==g}
    candidates=[p for p in range(N) if {t for t in range(2*N) if (p-t)%N in rs}==observed]
    assert candidates==[key['q'].index(g)]
# Read only the public puzzle glyph positions, after committed statistic freeze.
x=read(ROOT/'data/derived/messages.json')['messages']
eye=[x[k]['values'][1:] for k in ('east1','west1','east2','west2','east3','west3','east4','west4','east5')]
assert list(map(len,eye))==L and all(lcp(eye[i],eye[j])==d for i,j,d in PAIRS)
frozen=read(OLD/'EYE.json');values=statistics(eye)
assert np.array_equal(values,np.asarray(frozen['values']))
oldns=dict(globals());defs(ROOT/'scripts/pp1293_common.py',{'statistics'},oldns)
assert np.array_equal(oldns['statistics'](eye),values)
direct=[]
for w in WINDOWS:
    ev=[(eye[b][t],t) for b,t in CELLS if t<w];ex=collections.Counter(t%3 for y,t in ev);counts=collections.Counter(y for y,t in ev)
    v=0
    for g,n in counts.items():
        obs=collections.Counter(t%3 for y,t in ev if y==g)
        for r in range(3):
            e=n*ex[r]/len(ev);v+=(obs[r]-e)**2/e
    direct.append(v)
mod3=[float(values[FEATURES.index(f'w{w}:mod3')]) for w in WINDOWS]
assert np.max(abs(np.array(direct)-mod3))<1e-10
dump('STAGE0',dict(passed=True,pins=pins,three_p83_roundtrips=roundtrips,advance_only_starting_positions=83,opening_nodes=len(CELLS),all144_eye_statistics_exact=True,eye_fourier28_t48=float(values[IX[0]]),eye_mod3_three_windows=mod3,independent_mod3_max_error=float(max(abs(np.array(direct)-mod3))),eye_vector=values[IX].tolist(),eye_measurements=1,decoder=False,key_fit=False,prior_eye_receipt=pin(OLD/'EYE.json')))
guard('stage0_complete')
print(json.dumps(read(R/'STAGE0.json'),indent=2))
