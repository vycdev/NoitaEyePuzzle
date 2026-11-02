"""Post-seal prefix-depth diagnostic; no keys, text or scoring emitted."""
from m61b_common import *
from m61b_search import array,native,tables
from m61b_models import SIZES
import numpy as np
ORDER60=['E1','E5','E3','E4','E2','N3','N7','N2','N6','N1']
def freeze_profile(passed):
 write(R/'PROFILE_FREEZE.json',dict(models60=ORDER60,models61=passed,rule='For each body d=Eye maximum legal-prefix length minus maximum of its four matched-null lengths. EYES_DEEPER iff at least6 positive d and no negative d; LIKE_NULLS iff all abs(d)<=2; otherwise MIXED. Any cap INCOMPLETE.',scope='Every body independently resets; maxima may be achieved by different keys/namings in different bodies. Not a joint-key depth or a ranking.',clauses=['opening fork','body reset','ordinary transition','no-double'],opening_fork='For deterministic injective emitters with same body reset, exact ciphertext prefix/fork equality implies identical decoded prefix/distinct fork whenever both legal. Validate ciphertext tree first. It cannot independently fail on an admitted prefix.',no_double='Check before each transition; t0 inverse failure is body reset, later inverse failure ordinary transition.',index='Depth is number of legal framed symbols; first failing zero-based framed position equals depth. Full body has no failure.',nulls='Each M60 machine: its four938 certified Eye-parent nulls; each M61 machine: its four943 certified nulls. Reconstruct938 nulls with original seeds and require exact certificate digest match; do not run old Eye runner.',cap_seconds=120,no_selection_pruning_changes=True,any_future_model_requires_fresh_gate=True,before_eye_access=True))
def profile(m,cipher,legacy=False):
 allowance_if=120
 from m61b_common import allowance
 allowance();start=time.monotonic();xs=array(flatten(cipher));ll=array(list(map(len,cipher)));out=np.zeros((len(ll),8),np.uint64)
 if legacy:
  from m61b_m60models import tables as t60,STATES
  em,nx,iv=t60(m);Ai=np.zeros(1,np.uint8);ns=len(STATES[m]);affine=0
 else:A,Ai,nx=tables(m);iv=np.zeros(1,np.int16);ns=SIZES[m];affine=int(m in ['A1','A2'])
 rc=native().profile943(xs.ctypes.data,ll.ctypes.data,len(ll),ns,Ai.ctypes.data,nx.ctypes.data,affine,int(legacy),iv.ctypes.data,120,out.ctypes.data);elapsed=time.monotonic()-start;charge('profile',elapsed)
 rows=[]
 for b,a in enumerate(out.tolist()):
  counts=dict(zip(['opening fork','body reset','ordinary transition','no-double','full body'],a[2:7]));clauses=[k for k,v in counts.items() if v]
  rows.append(dict(body=b,depth=a[0],length=int(ll[b]),maximizing_internal_settings=a[1],first_failure=clauses,first_failure_counts=counts))
 return dict(status='INCOMPLETE' if rc else 'EXHAUSTIVE',rows=rows,seconds=elapsed)
def controls():
 checkpoint('profile_synthetic_controls_before');rows=[]
 # Any affine naming can make the first symbol legal. A repeated second
 # ciphertext symbol universally violates no-double, independent of model.
 for legacy,models in [(False,list(SIZES)),(True,ORDER60)]:
  for m in models:
   a=profile(m,[[17,17]],legacy);assert a['status']=='EXHAUSTIVE';assert a['rows'][0]['depth']==1 and a['rows'][0]['first_failure']==['no-double']
   rows.append(dict(machine=('M60_' if legacy else 'M61_')+m,no_double_first_failure_at1=True))
 write(R/'PROFILE_CONTROLS.json',dict(label='PASS',rows=rows));checkpoint('profile_synthetic_controls_complete')
def legal_namings(m,cipher):
 # Independent report, no production output or language selection changes.
 import ctypes as C
 xs=array(flatten(cipher));ll=array(list(map(len,cipher)));A,Ai,nx=tables(m);out=np.zeros(2,np.uint64)
 lib=native();lib.namings943.argtypes=[C.c_void_p,C.c_void_p,C.c_int,C.c_int,C.c_void_p,C.c_void_p,C.c_void_p,C.c_double,C.c_void_p]
 start=time.monotonic();rc=lib.namings943(xs.ctypes.data,ll.ctypes.data,len(ll),SIZES[m],A.ctypes.data,Ai.ctypes.data,nx.ctypes.data,120,out.ctypes.data);charge('independent_naming_report',time.monotonic()-start);assert rc==0,'INCOMPLETE naming report';return int(out[0])
def execute():
 checkpoint('stage4_before_profile');fr=read(R/'PROFILE_FREEZE.json');assert (R/'ALL_EYE_OUTPUTS_SEAL.json').exists(),'Stage3 must be globally sealed'
 from m61b_eye import INPUT,EXPECTED
 from m61b_nulls import null904
 assert sha(INPUT)==EXPECTED;parent=read(INPUT)['ciphertext'];validate_framing(parent)
 rows=[]
 for legacy,models in [(True,fr['models60']),(False,fr['models61'])]:
  for m in models:
   name=('M60_' if legacy else 'M61_')+m;checkpoint('stage4_before_machine',machine=name)
   certpath=(ROOT/'results/m60_eye_run_20261102' if legacy else R)/f'EYE_{m}_NULL_CERTIFICATES.json';old=read(certpath)['rows'];children=[];certchecks=[]
   for cert in old:
    child,c=null904(parent,cert['seed']);assert child is not None and digest(child)==cert['null_sha256'] and c['parent_sha256']==cert['parent_sha256'];children.append(child);certchecks.append(dict(seed=cert['seed'],sha256=digest(child),original_certificate_sha256=sha(certpath),exact_digest_match=True))
   assert len(children)==4
   outputs=[profile(m,c,legacy) for c in [parent]+children];eyes=outputs[0];nulls=outputs[1:];delta=[eyes['rows'][b]['depth']-max(n['rows'][b]['depth'] for n in nulls) for b in range(9)];label='INCOMPLETE' if any(o['status']!='EXHAUSTIVE' for o in outputs) else 'EYES_DEEPER' if sum(d>0 for d in delta)>=6 and all(d>=0 for d in delta) else 'LIKE_NULLS' if all(abs(d)<=2 for d in delta) else 'MIXED'
   row=dict(machine=name,label=label,eyes=eyes,nulls=nulls,deltas=delta,null_certificates=certchecks);write(R/f'PROFILE_{name}.json',row);rows.append(row);write(R/'PROFILE_RESULTS.json',dict(rows=rows));checkpoint('stage4_machine_complete',machine=name,label=label,depths=[r['depth'] for r in eyes['rows']])
 lines=['# Legality-depth profile, diagnostic only\n','Depths count legal framed symbols from each independent body reset. Different maxima can use different keys; no joint-key survival is implied. Null columns are the four matched938/943 certified nulls. Nothing is selected, pruned or changed.\n','|Machine|Body|Eye|Null0|Null1|Null2|Null3|First failing clause on Eye|Label|','|---|---|---:|---:|---:|---:|---:|---|---|']
 for r in rows:
  for b in range(9):lines.append('|'+ '|'.join(map(str,[r['machine'],b,r['eyes']['rows'][b]['depth']]+[n['rows'][b]['depth'] for n in r['nulls']]+[','.join(r['eyes']['rows'][b]['first_failure']),r['label']]))+'|')
 (R/'PROFILE_TABLE.md').write_text('\n'.join(lines)+'\n');checkpoint('stage4_complete',counts=dict(collections.Counter(r['label'] for r in rows)))
if __name__=='__main__':
 import argparse
 p=argparse.ArgumentParser();p.add_argument('stage',choices=['controls','execute']);a=p.parse_args();globals()[a.stage]()
