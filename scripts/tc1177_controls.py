"""Independent finite puzzle oracles and exposed full-size supplied-key controls."""
from tc1177_common import *
from tc1177_decoder import solve,independent_encrypt
from tc1177_reference import encrypt,phase_value,public_charts

def key(seed):
 r=random.Random(seed);return[[r.randrange(64),r.randrange(83)]for _ in range(19)]
def naming(seed):
 s=list(range(83));random.Random(seed^0x11690000).shuffle(s);return s

def admitted(ct,k,sigma,crib=None):
 # Exhaustive independent oracle: invert each exact 27-letter physical row.
 charts=public_charts()
 for b,row in enumerate(ct):
  for t,g in enumerate(row):
   p=(t if t<49 else t-ALIGN[b])%19;v=[sigma[(phase_value(a,*k[p])if t<49 else charts[b][phase_value(a,*k[p])])]for a in range(27)]
   if g not in v:return False
   if crib is not None and crib[b][t]is not None and v[crib[b][t]]!=g:return False
 return True

def controls():
 rows=[]
 import ctypes
 lib=ctypes.CDLL(str(G/'engine.dylib'));lib.tc1177_map.argtypes=[ctypes.c_int]*3;lib.tc1177_map.restype=ctypes.c_int
 for k,w,a in itertools.product(range(64),range(83),range(27)):assert lib.tc1177_map(a,k,w)==phase_value(a,k,w)
 for k in range(64):
  from tc1177_reference import boolean_gate
  assert len({boolean_gate(x,k)for x in range(83)})==83
 rows.append(dict(test='independent_complete_phase_map_census',cells=64*83*27,gate_permutations=64,status='PASS'))
 U64=ctypes.c_uint64;lib.tc1177_hall.argtypes=[ctypes.POINTER(U64),ctypes.POINTER(U64)];lib.tc1177_hall.restype=ctypes.c_int
 for case in range(24):
  rng=random.Random(1177205000+case);ds=[sum(1<<q for q in range(5)if rng.random()<.52)for g in range(5)]
  valid=[v for v in itertools.permutations(range(5))if all(ds[g]>>v[g]&1 for g in range(5))]
  expect=[sum(1<<q for q in set(v[g]for v in valid))for g in range(5)]
  dom=ds+[1<<g for g in range(5,83)];lo=(U64*83)(*[d&((1<<64)-1)for d in dom]);hi=(U64*83)(*[d>>64 for d in dom]);rc=lib.tc1177_hall(lo,hi);assert bool(rc)==bool(valid)
  if valid:assert [int(lo[g])|(int(hi[g])<<64)for g in range(5)]==expect
 rows.append(dict(test='Hall_SCC_exhaustive_support',reduced_domain_sets=24,permutations_per_set=120,status='PASS'))
 for i in range(4):
  rng=random.Random(1177200000+i);k=key(1177200100+i);s=naming(1177200200+i);pt=[[rng.randrange(27)for _ in range(60)]for b in range(2)];ct=encrypt(pt,k,s,public_charts());restricted=[[v]for v in k]
  for p in (0,1):restricted[p]=[k[p],[(k[p][0]+1)%64,(k[p][1]+17)%83]]
  ss=[s,naming(1177200300+i),naming(1177200400+i)];target=ct if i%2==0 else [r[:]for r in ct]
  if i%2:target[0][0]=(target[0][0]+1)%83
  witnesses=[]
  for x,y,si in itertools.product(range(2),range(2),range(3)):
   kk=[v[:]for v in k];kk[0]=restricted[0][x];kk[1]=restricted[1][y]
   if admitted(target,kk,ss[si]):witnesses.append([x,y,si])
  z=solve(target,restricted=restricted,naming_options=ss,seconds=290);expected='SAT'if witnesses else'UNSAT';assert z['status']==expected,(i,z,expected)
  write(G/f'inputs/control_reduced_{i}.json',dict(ct=target));write(G/f'outputs/control_reduced_{i}.json',z)
  rows.append(dict(case=i,tuples=12,brute_witnesses=witnesses,expected=expected,actual=z['status'],output=z))
 # Two independently proved impossible premises with fixed key and naming.
 k=key(1177201000);s=naming(1177201001);pt=[[0]*40];ct=encrypt(pt,k,s,public_charts());bad=[r[:]for r in ct];image={s[phase_value(a,*k[0])]for a in range(27)};bad[0][0]=next(g for g in range(83)if g not in image)
 z=solve(bad,supplied_key=k,supplied_sigma=s,seconds=290);assert z['status']=='UNSAT';rows.append(dict(test='fault_outside_fixed_phase_image',premise='changed glyph outside independently enumerated27letter image',status=z['status']))
 crib=[[None]*40];crib[0][0]=1;assert s[phase_value(0,*k[0])]!=s[phase_value(1,*k[0])];z=solve(ct,crib=crib,supplied_key=k,supplied_sigma=s,seconds=290);assert z['status']=='UNSAT';rows.append(dict(test='fault_injective_wrong_letter',premise='independent image(a0)!=image(a1)',status=z['status']))
 # The same source letter at one phase cannot emit two distinct printed glyphs.
 k=[[0,0]for _ in range(19)];ct=[[0]*20];ct[0][19]=1;crib=[[None]*20];crib[0][0]=crib[0][19]=0
 p=solve(ct,crib=crib,supplied_key=k,seconds=290);m=solve(ct,crib=crib,supplied_key=k,matching=False,seconds=290);assert p['status']=='UNSAT'and m['status']=='RELAXED_ACCEPT';rows.append(dict(test='matching_disabled_mutant',production=p['status'],mutant=m['status'],independent_UNSAT='two distinct glyphs forced to same inverse-naming coordinate'))
 ans=read(ROOT/'generated/m100_1169/answers/ladder_TOFFOLI19_0.json');assert encrypt(ans['plaintext'],ans['key'],ans['sigma'],public_charts())==ans['ciphertext'];z=solve(ans['ciphertext'],supplied_key=ans['key'],supplied_sigma=ans['sigma'],seconds=290);correct=sum(a==b for x,y in zip(z.get('plaintext',[]),ans['plaintext'])for a,b in zip(x,y));assert correct==1027 and z['exact_reencryption'];write(G/'outputs/control_K.json',z);write(G/'inputs/control_K.json',dict(ct=ans['ciphertext']));rows.append(dict(test='exposed1169_K',correct=correct,total=1027,output=pin(G/'outputs/control_K.json')))
 write(R/'CONTROLS1177.json',dict(status='PASS',reduced_sets=4,exhaustive_tuples=48,proved_faults=2,matching_disabled_mutant=True,K_correct=correct,rows=rows));print('CONTROLS_PASS',flush=True)
if __name__=='__main__':controls()
