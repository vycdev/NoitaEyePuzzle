"""Narrow prior inventory and exact public C1 stand-in replay; no Eye paths."""
from m60_common import *
import subprocess,ctypes as C
from m60_source import natural,BOOKS
from m60_legacy_encoder import encode,draw_key
from m60_readability import model,features
import numpy as np

def replay():
 checkpoint('stage0_before_c1_standin_replay');start=time.monotonic()
 subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/c1k1_keygate930_native.cpp'),'-o',str(G/'legacy930.dylib')],check=True,timeout=60)
 source=natural(98,930010201);pt=source['plaintext'];rng=random.Random(930011201)
 for group,starts in [([0,1,2],[45,48,51]),([3,4,5,6,7,8],[42,44,46,48,50,52])]:
  s,_=BOOKS[98].choose(34,False,rng,());passage=[ABC.index(c) for c in s]
  for b,t in zip(group,starts):pt[b][t:t+34]=passage
 key=draw_key('C1',random.Random(930800100));ct=encode('C1',key,pt)
 prior=ROOT/'results/c1k1_keygate_20261102/generated/standin_v2_C1'
 assert digest(ct)==read(prior/'INPUT_COMMITMENT.json')['parent_sha256']
 expected=read(prior/'C1_PARENT.json')
 lib=C.CDLL(str(G/'legacy930.dylib'));lib.init930();lib.census930.argtypes=[C.c_int,C.c_void_p,C.c_void_p,C.c_int,C.c_void_p,C.c_double,C.c_int,C.c_int,C.c_int,C.c_int,C.c_void_p,C.c_void_p,C.c_void_p,C.c_int,C.c_double,C.c_void_p]
 arr=lambda x,d=np.int32:np.ascontiguousarray(x,dtype=d)
 xs=arr(flatten(ct));ll=arr(L);lm=model()['lp'];keys=np.zeros((10000,5),np.int32);pts=np.zeros((10000,1027),np.int32);scores=np.zeros(10000);stats=np.zeros(10,np.uint64)
 n=lib.census930(0,xs.ctypes.data,ll.ctypes.data,9,lm.ctypes.data,model()['base']['ngram_floor'],0,6806,0,13122,keys.ctypes.data,pts.ctypes.data,scores.ctypes.data,10000,120,stats.ctypes.data)
 actual=sorted((tuple(keys[i].tolist()),digest(split(pts[i].tolist()))) for i in range(n))
 wanted=sorted((tuple(c['key']),digest(c['plaintext'])) for c in expected['candidates'])
 assert actual==wanted and not stats[5] and not stats[6]
 accepted=[]
 for i in range(n):
  pp=split(pts[i].tolist());f=features(pp)
  if f['accepted_v3']:accepted.append((f['score'],keys[i].tolist(),pp))
 chosen=min(accepted,key=lambda x:(-x[0],x[1]));assert chosen[2]==pt and encode('C1',chosen[1],pt)==ct
 row=dict(pass_replay=True,standin_correct=1027,ngram_pass=n,legal_keys=int(stats[2]),same_candidate_key_text_set=True,input_sha256=digest(ct),expected_output_sha256=sha(prior/'C1_PARENT.json'),seconds=time.monotonic()-start,actual_eye_read=False)
 write(R/'REPLAY.json',row);charge('stage0_c1_standin_compile_replay',row['seconds']);checkpoint('stage0_replay_complete',**row)

def inventory():
 paths=[f'results/marathon{n}_20261102/PROPOSALS.md' for n in range(50,58)]+['results/b2_eye_crib_20261102/MENU.md','results/marathon59_decode_20261102/PROPOSALS.md','results/marathon59_decode_20261102/NEXT_TESTS.md']
 rows=[]
 for p in paths:
  s=(ROOT/p).read_text();rows.append(dict(path=p,sha256=sha(ROOT/p),text_read=s))
 write(G/'prior_catalogues.json',rows)
 ledger=(ROOT/'notes/IDEAS.md').read_text()
 patterns={'N1':'sandpile|chip.fir','N2':'lattice.gas|exclusion.process','N3':'enzyme|receptor|binding.site','N4':'origami|crease|prefix.reversal|pancake','N5':'vacancy|sliding.tile|sliding.puzzle','N6':'coalition|set.partition|voter','E':'cumulativ|DIFF|finite.context|rotor|carry|source.memory'}
 matches={}
 for k,p in patterns.items():
  hits=[dict(line=i+1,text=line[:1600]) for i,line in enumerate(ledger.splitlines()) if re.search(p,line,re.I)]
  matches[k]=dict(pattern=p,count=len(hits),excerpts=hits[:8])
 write(R/'PRIOR_REVIEW.json',dict(catalogues=[{k:v for k,v in r.items() if k!='text_read'} for r in rows],ledger_sha256=sha(ROOT/'notes/IDEAS.md'),ledger_lines=len(ledger.splitlines()),matches=matches,M58='MENU.md contains the four persona/form lists; no PROPOSALS.md exists',M56_M57='mandatory stage0 stops; zero personas/proposals',novelty_scope='Exact complete state mechanisms relative to this focused local ledger, no worldwide claim'))
if __name__=='__main__':
 inventory();replay();checkpoint('stage0_complete')
