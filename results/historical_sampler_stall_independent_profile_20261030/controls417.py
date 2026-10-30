"""Pre-pilot finite and full-pipeline adversarial rehearsals."""
import copy,itertools,json,math,struct,tempfile
from fractions import Fraction as Q
from pathlib import Path
import profile417 as x, report417 as r
from source_helpers417 import old
ROOT=Path(__file__).resolve().parent;GEN=ROOT/'generated'
x.probability=lambda p,t:Q(1);r.probability=x.probability
C=Q(7836693,500000000)

def fails(f):
    try:f()
    except (ValueError,AssertionError,IndexError,KeyError):return
    raise AssertionError('corruption accepted')

# Condition on the first label in the reader bank: enumerate all reader sets.
for n in range(4,8):
 for a in range(2,min(n,4)):
    for first in range(n):
        banks=list(itertools.combinations(range(n),a)); accepted=[b for b in banks if first in b]
        assert len(accepted)*n==len(banks)*a
        assert len(accepted)==math.comb(n-1,a-1)
# Compare unordered-pair probability law to explicit ordered x/y draws and
# independently sum m1/m2 action rejection normalizers for every small S/R.
n=4;F={0,1};G={2,3};pairs=list(itertools.combinations(range(n),2));weights={}
for x0,y0 in pairs:
    ordered=Q(0)
    for u,v in ((x0,y0),(y0,x0)):
        crossing=(u in F)!=(v in F); group=G if u in F else F
        if not crossing:group=F if u in F else G
        ordered+=Q(1,n)*(C if crossing else 1-C)/len(group-{u})
    formula=C*Q(1,n)*(Q(1,len(F))+Q(1,len(G))) if (x0 in F)!=(y0 in F) else (1-C)*Q(2,n*(len(F)-1))
    assert ordered==formula;weights[x0,y0]=ordered
assert sum(weights.values())==1
checks=0
for S in itertools.permutations(range(n)):
 for R in itertools.combinations(sorted(F),2):
  for m in (1,2):
   for letter in range(2):
    z=Q(0);z2=Q(0)
    for seq in itertools.product(pairs,repeat=m):
        u=list(S);mass=Q(1)
        for a,b in seq:u[a],u[b]=u[b],u[a];mass*=weights[a,b]
        if R[letter] not in [u[t] for t in R]:z+=mass
    for seq in itertools.product(range(4),range(4),repeat=m):
        mass=Q(1);u=list(S);valid=True
        for a,b in zip(seq[::2],seq[1::2]):
            if a==b:valid=False;break
            crossing=(a in F)!=(b in F);group=(G if a in F else F) if crossing else (F if a in F else G)
            mass*=Q(1,n)*(C if crossing else 1-C)/len(group-{a});u[a],u[b]=u[b],u[a]
        if valid and R[letter] not in [u[t] for t in R]:z2+=mass
    assert z==z2 and z>0;checks+=1
# Legal small factors, all short ciphertexts, and independent scatter decoder.
p={'n':4,'a':2,'f':2,'m':1,'lengths':[1]*9};keys=[]
for S in itertools.permutations(range(4)):
 for a,b in itertools.product(pairs,repeat=2):
    fields=[','.join(map(str,S)),'0,1','0,1',','.join(map(str,a)),','.join(map(str,b))]
    try:keys.append((fields,x.parse(fields,p)))
    except ValueError:pass
assert keys

def ref(k,ct):
    _,R,_,_,U=k; total=0;rows=[]
    for row in ct:
        positions=list(range(4));out=[]
        inv=[[u.index(i) for i in range(4)] for u in U]
        for c in row:
            sites=[positions.index(i) for i in R]
            if c not in sites:return total,None
            a=sites.index(c);total+=1;out.append(a);positions=[inv[a][v] for v in positions]
        rows.append(out)
    return total,rows
count=0
for fields,k in keys:
 for L in range(5):
  for row in itertools.product(range(4),repeat=L):
   ct=[list(row),[]];d,pt=x.decode(k,ct,4);assert (d,pt)==ref(k,ct)
   if pt is not None:assert x.physical(k,pt,4)==ct
   count+=1
# Tiny input-only artificial cases exercise actual native sampler through reports.
def packet(rows):return {'tag':'tiny','params':{**p,'lengths':list(map(len,rows))},'ciphertext':rows}
cases={'zero':[[0,0]]+[[] for _ in range(8)],'all':[[0] for _ in range(9)],'mixed':[[0,1,2,3]]+[[0] for _ in range(8)]}
results={}
for name,ct in cases.items():
    w=GEN/('control_'+name);w.mkdir(parents=True,exist_ok=True)
    s,t=x.run(packet(ct),417000100,256,w);r.check_timing(t);assert r.reconstruct(packet(ct),w,417000100,256)==s
    results[name]={'hits':s['hits'],'witnesses':s['witnesses'],'classes':len(s['classes']),'histogram':s['histogram']}
assert results['zero']['hits']==0 and results['all']['hits']==256
assert len([v for v in results['mixed']['histogram'] if v])>=2
# All-hit one-cell bodies: repeated proposals and distinct witnesses collapse into the same global class.
assert results['all']['witnesses']<256 and results['all']['witnesses']>1 and results['all']['classes']==1
assert x.decode(keys[0][1],[[] for _ in range(9)],4)==(0,[[] for _ in range(9)])
fails(lambda:x.parse(['0,1,2,3','0,1','0,1','0,0','1,2'],p))
fails(lambda:x.parse(['0,1,2,3','0,1','0,1','0,5','1,2'],p))
# Multiple classes occur for the same ciphertext among legal factor witnesses.
classes={}
for fields,k in keys:
 for ct0 in itertools.product(range(4),repeat=4):
    d,pt=x.decode(k,[list(ct0)],4)
    if pt is not None:classes.setdefault(ct0,set()).add(x.canonical(pt[0]))
assert any(len(v)>1 for v in classes.values())
# Corruptions must fail reconstruction even when a superficial file hash is replaced.
w=GEN/'control_all';saved=json.loads((w/'science.json').read_text()); raw=(w/'hits.tsv').read_bytes()
def changed_science(mod):
    s=copy.deepcopy(saved);mod(s);(w/'science.json').write_text(json.dumps(s));
    try:r.reconstruct(packet(cases['all']),w,417000100,256)
    finally:(w/'science.json').write_text(json.dumps(saved))
for mod in (lambda s:s.update(draws=255,target=255),lambda s:s.update(hits=s['hits']-1),lambda s:s.update(status='PARTIAL'),lambda s:s['classes'][0].update(hits=1),lambda s:s['classes'].append(s['classes'][0])):fails(lambda:changed_science(mod))
for altered in (b'\n'.join(raw.splitlines()[:-1])+b'\n',raw+raw.splitlines()[0]+b'\n',raw.replace(b'\t0,1\t',b'\t0,3\t',1)):
    if altered==raw:continue
    (w/'hits.tsv').write_bytes(altered);s=copy.deepcopy(saved);s['witness_file_sha256']=x.sha(altered);(w/'science.json').write_text(json.dumps(s))
    fails(lambda:r.reconstruct(packet(cases['all']),w,417000100,256))
(w/'hits.tsv').write_bytes(raw);(w/'science.json').write_text(json.dumps(saved))
t=json.loads((w/'timing.json').read_text());del t['source'];fails(lambda:r.check_timing(t))
text=r.prose([saved]);assert text==r.prose([saved]);fails(lambda:r.verify_prose(text+'corruption',[saved]));assert r.verify_prose(text,[saved])
# A fresh directory reproduces the complete tiny pipeline and deterministic prose.
import shutil
repeat=GEN/'control_empty_repeat'
if repeat.exists():shutil.rmtree(repeat)
s2,t2=x.run(packet(cases['mixed']),417000100,256,repeat)
s1=json.loads((GEN/'control_mixed/science.json').read_text())
assert s2==s1 and r.reconstruct(packet(cases['mixed']),repeat,417000100,256)==s2
assert r.prose([s1])==r.prose([s2]);r.check_timing(t2)
# Planned size carrier exercises exact trace counter sensitivity, not inference power.
N=2**20;base=struct.pack('<H',1)*(N-16)+struct.pack('<H',4)*16
moved=struct.pack('<H',3)*(N-4096)+struct.pack('<H',4)*4096
b=x.reduce_trace(base,4);m=x.reduce_trace(moved,4);assert sum(b)==sum(m)==N and m[-1]>b[-1] and m[3]>b[3]
# Exercise the actual exact source scorer on an artificial, source-supported
# text generated in memory from the allowed source-only model; never save text.
import importlib.util,random,source_probability417
spec=importlib.util.spec_from_file_location('source_model417', '/Users/vycdev/code/NoitaEyePuzzle-lane5/results/differential_crib_solver_20261029/model.py')
model=importlib.util.module_from_spec(spec);spec.loader.exec_module(model)
real=json.loads((x.P/'generated/solver/profile197450000.input.json').read_text())['params'];rng=random.Random(417000200)
for tries in range(1000):
    source=model.source(real,rng)
    if source is not None:break
else:raise AssertionError('artificial source construction')
score=source_probability417.probability(real,source['pt']);assert score>0
receipt={'real_source_scorer_positive':True,'artificial_source_attempts':tries+1,'conditioning':'exhaustive n4..7','normalizer_checks':checks,'short_decoder_checks':count,'legal_factors':len(keys),'tiny_pipeline':results,'multiple_classes':True,'empty_directory_reconstruction':True,'tamper_checks':'pass','carrier_size':N,'carrier_hits':[b[-1],m[-1]],'status':'PASS'}
(ROOT/'CONTROLS.json').write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n');print(json.dumps(receipt))
