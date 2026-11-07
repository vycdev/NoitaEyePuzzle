"""One frozen framed Eye import; exact puzzle-key-set legality or gated decode."""
from ra1156_common import *
from ra1156_admin import before,bounded
from ra1156_solver import solve,independent,literal,CL
from ra1156_count import COPY_EQ
from ra1156_phase import phase
from ra1156_language import name
from ra1156_sources import TREE
MASK=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
def fork(i,j):return 24 if j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in [4,6,7,8] and j in [4,6,7,8] else 5
defs(ROOT/'scripts/fv1148_count.py',{'random_packet'},globals())

STAGES=['SUPPORT27','SUPPORT30','COPY']
def prepare():
 assert not (R/'EYE_IMPORT_STARTED1156.json').exists()
 write(R/'EYE_IMPORT_STARTED1156.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),original_framed_cache_reads=1,no_original_message_file_read=True))
 raw=(ROOT/'generated/fd3_1150/inputs/EYE1150.json').read_bytes();assert hashlib.sha256(raw).hexdigest()==PACKET_SHA
 (G/'inputs/Eye_0.json').write_bytes(raw);ct=json.loads(raw)['ciphertext'];assert list(map(len,ct))==L
 from ra1156_nulls import make
 nulls=[]
 for i in range(4):
  nc,cert=make(ct,1156300000+i);assert nc is not None,cert
  p=G/f'inputs/Eye_parent_null_{i}.json';write(p,dict(ciphertext=nc,seed=1156300000+i));nulls.append(dict(input=pin(p),certificate=cert))
 for i in range(64):
  for cond in [False,True]:write(G/f'inputs/{"opening_conditioned" if cond else "iid"}_{i}.json',dict(ciphertext=random_packet(1156260000+i,cond),seed=1156260000+i))
 write(R/'EYE_INPUT_SEAL1156.json',dict(parent=pin(G/'inputs/Eye_0.json'),nulls=nulls,random_inputs=[pin(G/f'inputs/{k}_{i}.json') for k in ['iid','opening_conditioned'] for i in range(64)]))

def phase_all():
 rows=[]
 for kind,count in [('Eye',1),('Eye_parent_null',4),('iid',64),('opening_conditioned',64)]:
  for i in range(count):
   ct=read(G/f'inputs/{kind}_{i}.json')['ciphertext'];p=G/f'outputs/phase_{kind}_{i}.json';o=phase(ct);write(p,o)
   rows.append(dict(kind=kind,case=i,max_z=o['max_z'],above_threshold=o['above_threshold'],connected=o['connected'],consistent=o['consistent'],dial_inference_accepted=o['dial_inference_accepted'],output=pin(p)))
 eye=rows[0];rates=[]
 for kind in ['Eye_parent_null','iid','opening_conditioned']:
  rr=[r for r in rows if r['kind']==kind];rates.append(dict(kind=kind,trials=len(rr),above_frozen_threshold=sum(r['max_z']>=6 for r in rr),connected_consistent=sum(r['dial_inference_accepted'] for r in rr),at_least_Eye_max_z=sum(r['max_z']>=eye['max_z'] for r in rr),max_z_min=min(r['max_z'] for r in rr),max_z_max=max(r['max_z'] for r in rr)))
 write(R/'EYE_PHASE1156.json',dict(status='REPORT_ONLY_PHASE_WEAK_PILOT',Eye=eye,rows=rows,rates=rates,dials_used_for_fitting=False,qualification='Frozen max statistic, no independent pvalue. All9Eyes and their opening/copy facts were previously exposed. Opening-conditioned and parent nulls preserve known structure. No statistical dials are supplied to a solver.'))

def name30(o):
 """Frozen report-only A30 naming using calibration A27fourgrams plus floor."""
 import numpy as np
 support=sorted(set(sum(o['coordinates'],[])));ix={v:i for i,v in enumerate(support)};xs=[np.array([ix[v] for v in r],np.int64) for r in o['coordinates']]
 lp=np.load(G/'naming4.npy');floor=float(lp.min());uni=np.r_[np.load(G/'naming1.npy'),[0.,0.,0.]];freq=collections.Counter(sum(([int(v) for v in r] for r in xs),[]));order=sorted(range(30),key=lambda i:(-freq[i],i));letters=sorted(range(30),key=lambda a:(-uni[a],a));base=np.zeros(30,np.int64)
 for i,a in zip(order,letters):base[i]=a
 def score(z):
  total=0.
  for row in xs:
   q=z[row];valid=(q[:-3]<27)&(q[1:-2]<27)&(q[2:-1]<27)&(q[3:]<27);a=q[:-3][valid];b=q[1:-2][valid];c=q[2:-1][valid];d=q[3:][valid];total+=float(lp[((a*27+b)*27+c)*27+d].sum())+floor*int((~valid).sum())
  return total
 best=base.copy();bs=score(best);rng=random.Random(1156)
 for run in range(8):
  z=base.copy() if run==0 else np.array(rng.sample(range(30),30),np.int64);sc=score(z)
  for step in range(2000):
   i,j=rng.sample(range(30),2);z[i],z[j]=z[j],z[i];ns=score(z);temp=8*(.1/8)**(step/1999)
   if ns>=sc or rng.random()<math.exp(min(0,(ns-sc)/temp)):sc=ns
   else:z[i],z[j]=z[j],z[i]
   if sc>bs:bs=sc;best=z.copy()
 mapping={v:int(best[ix[v]]) for v in support};bank=[-1]*30
 for v,a in mapping.items():bank[a]=v
 unused=iter(v for v in range(83) if v not in bank);bank=[next(unused) if v<0 else v for v in bank];plain=[[mapping[v] for v in r] for r in o['coordinates']];abc=ABC+'åäö'
 return o|dict(key=o['key']|dict(bank=bank),plaintext=plain,naming_status='FROZEN_A30_CALIBRATION_NGRAM_WITH_UNKNOWN_FLOOR',naming_score=bs,inspection_text=[''.join(abc[a] for a in r) for r in plain])

def worker(stage,kind,case,cap):
 case=int(case);cap=float(cap);ct=read(G/f'inputs/{kind}_{case}.json')['ciphertext'];A=30 if stage=='SUPPORT30' else 27
 eq=COPY_EQ if stage=='COPY' else [(i,0,j,0,f) for i,j,f in TREE] if stage=='GATED_R2' else []
 o=solve(ct,equalities=eq,A=A,cap=max(.005,cap-1))
 if o['status']=='SAT':
  o=name30(o) if o['support']>27 else name(o);assert independent(CL,o['key'],o['plaintext'])==ct==literal(CL,o['key'],o['plaintext'])
  for b,s,c,t,k in eq:assert o['plaintext'][b][s:s+k]==o['plaintext'][c][t:t+k]
  if o['support']<=27:
   from ra1156_readability import assess
   o['A27_v3']=assess(o['plaintext']);o['inspection_text']=[''.join(ABC[a] for a in row) for row in o['plaintext']]
  else:o['A27_v3']=dict(accepted_v3=False,status='A30_CONTACT_SUPPORT_EXCEEDS_A27')
 write(G/f'outputs/legal_{stage}_{kind}_{case}.json',o)

def invoke(stage,kind,case,cap):
 p=G/f'outputs/legal_{stage}_{kind}_{case}.json';c=bounded('ra1156_eye.py',['worker',stage,kind,str(case),str(cap)],seconds=cap+1)
 if c['status']=='CAPPED':write(p,dict(status='UNKNOWN',execution_status='CAPPED',reason='FOREGROUND_OUTER_CAP',seconds=c['seconds']))
 else:assert c['status']=='DONE',c
 o=read(p)
 if kind=='Eye' and o['status']=='SAT':print('SAT EYE WITNESS FOR READABILITY INSPECTION: '+json.dumps(o.get('inspection_text')),flush=True)
 return dict(stage=stage,kind=kind,case=case,status=o['status'],seconds=o['seconds'],outer_seconds=c['seconds'],output=pin(p),A27_v3=o.get('A27_v3'),exact_reencrypts=o.get('exact_reencrypts',False))

def random_batch(stage,kind,start,cap):
 for i in range(int(start),min(64,int(start)+8)):worker(stage,kind,str(i),cap)

def freeze():
 before('stage4_FREEZE1156')
 gate=read(R/'OWNER_GATE1156.json');gated=gate['Eye_decodes_authorized']==1
 write(R/'FREEZE1156.json',dict(status='FROZEN_BEFORE_ONE_EYE_IMPORT',route='GATED_R2' if gated else 'UNGATED_EXACT_KEY_SET_LEGALITY',owner_gate=pin(R/'OWNER_GATE1156.json'),ladder=pin(R/'LADDER1156.json'),reservations=pin(R/'RESERVATIONS1156.json'),sources=pin(R/'SOURCES1156.json'),controls=[pin(R/p) for p in ['ALGEBRA1156.json','FAULTS1156.json','DECODER_CONTROLS1156.json','FULLKEY_CONTROLS1156.json','LEGALITY_CONTROLS1156.json','FRESH_HASH_AUDIT1156.json']],model=CL,definition_pins=read(R/'PINS1156.json')['pins'],solver=pin(ROOT/'scripts/ra1156_solver.py'),eye_worker=pin(Path(__file__)),dependency_pins=[pin(ROOT/'scripts'/p) for p in ['ra1156_common.py','ra1156_admin.py','ra1156_language.py','ra1156_phase.py','ra1156_sources.py','ra1156_nulls.py','ra1156_metrics.cpp','ra1156_readability.py']],phase=pin(R/'PHASE_FREEZE1156.json'),phase_pilot=pin(R/'PHASE_PILOT1156.json'),naming=pin(R/'NAMING_MODEL1156.json'),A30_naming='Frozen alphabet a-z,space,åäö; same8x2000swap search; any4gram containing an extra letter receives the fixed minimum calibration4gram score. A27v3is alphabet-ineligible if more than27contacts occur.',A27v3=pin(R/'READABILITY1156.json'),packet_sha256=PACKET_SHA,packet_path='generated/fd3_1150/inputs/EYE1150.json',framing='933/959; c0excluded;9resets; lengths98,102,117,101,136,123,118,119,113.',Eye_imports=1,phase_order='Eye,4parentnulls,64iid,64openingconditioned before legality',phase_use='Report-only because fixed pilot null criterion failed.',legality_order=['GATED_R2'] if gated else STAGES,SUPPORT27='Exact whole1027cell forward1rotor mechanical legality, <=27 decoded bank contacts, no plaintext openings or copied-source premises.',SUPPORT30='Same exact mechanical test with<=30contacts.',COPY=dict(equalities=COPY_EQ,premise='All18pinned rd1155map-passage windows are literal equal plaintext, despite being observed relabelled isomorphs in ciphertext. This source premise is assumed, not inferred. Full1027emissions plusSUPPORT27, no additional opening equalities.',pin=pin(ROOT/'scripts/rd1155_eye.py')),budgets=dict(total_stage_seconds=1500,Eye_call=300,parent_null_call=15,random_call=1,random_batch_outer=25,stage_closeout_reserve=20),random_rates='For each settled Eye verdict, same exact model on64iid+64opening-conditioned strings. Unrun and CAPPED are explicit. Generate and replay all128inputs regardless of settlement.',expected_interpretation='UNSAT excludes the exact named key set only. An UNSAT shared by random strings is not mechanism evidence. COPYUNSAT excludes only its explicit copy-source premise within this model. CAPPED never means rejection.',no_fit_after_freeze=True,known_prior_all_nine_facts='83glyphrange, lengths, openings, map isomorphs,933/959framing; this is not fresh heldout validation.'))
 checkpoint('stage4 FREEZE1156 before one framed Eye import')
 assert subprocess.check_output(['git','show','HEAD:results/rotalg_1156_20261107/FREEZE1156.json'],timeout=60)==(R/'FREEZE1156.json').read_bytes()
 # Checkpoint returns only after the freeze was pushed successfully.

def grade():
 rows=read(R/'EYE_OUTPUT_SEAL1156.json')['rows'];rates=[]
 for stage in (['GATED_R2'] if read(R/'FREEZE1156.json')['route']=='GATED_R2' else STAGES):
  r=dict(stage=stage)
  for kind in ['iid','opening_conditioned']:
   ss=[]
   for i in range(64):
    p=G/f'outputs/legal_{stage}_{kind}_{i}.json';ss.append(read(p)['status'] if p.exists() else 'UNRUN')
   r[kind]=dict(SAT=ss.count('SAT'),UNSAT=ss.count('UNSAT'),CAPPED=ss.count('UNKNOWN'),UNRUN=ss.count('UNRUN'),trials=64)
  rates.append(r)
 write(R/'EYE_VERDICTS1156.json',dict(status='COMPLETE_WITH_EXPLICIT_CAPS_AND_UNRUN',rows=rows,random_rates=rates,readable=[r for r in rows if (r.get('A27_v3') or {}).get('accepted_v3')],qualification='Exact UNSAT is a key-set exclusion for this frozen mechanical/source model; rejection shared by random text is not evidence for the mechanism. CAPPED is UNKNOWN. All support calls use the complete1027cells. COPYassumes pinned literal plaintext passages.'))

def run():
 start=time.monotonic();before('stage4_before');freeze();c=bounded('ra1156_eye.py',['prepare'],seconds=60);assert c['status']=='DONE',c
 c=bounded('ra1156_eye.py',['phase_all'],seconds=60);assert c['status']=='DONE',c
 rows=[];settled=[];stages=['GATED_R2'] if read(R/'FREEZE1156.json')['route']=='GATED_R2' else STAGES
 for stage in stages:
  remaining=1500-(time.monotonic()-start)
  if remaining<330:break
  r=invoke(stage,'Eye',0,300);rows.append(r)
  if r['status'] in ['SAT','UNSAT']:settled.append(stage)
  for i in range(4):
   if 1500-(time.monotonic()-start)<40:break
   rows.append(invoke(stage,'Eye_parent_null',i,15))
  write(R/'EYE_PROGRESS1156.json',dict(rows=rows,seconds=time.monotonic()-start));checkpoint('stage4 '+stage+' Eye and parent null checkpoint')
 for stage in settled:
  for kind in ['iid','opening_conditioned']:
   for first in range(0,64,8):
    if 1500-(time.monotonic()-start)<30:break
    c=bounded('ra1156_eye.py',['random_batch',stage,kind,str(first),'1'],seconds=25)
    assert c['status'] in ['DONE','CAPPED'],c
    for i in range(first,first+8):
     p=G/f'outputs/legal_{stage}_{kind}_{i}.json'
     if p.exists():
      o=read(p);rows.append(dict(stage=stage,kind=kind,case=i,status=o['status'],seconds=o['seconds'],output=pin(p),A27_v3=o.get('A27_v3'),exact_reencrypts=o.get('exact_reencrypts',False)))
 write(R/'EYE_OUTPUT_SEAL1156.json',dict(status='SEALED_BEFORE_READOUT',rows=rows,seconds=time.monotonic()-start,settled_stages=settled,one_framed_parent_import=True));grade()
 before('stage4_complete');checkpoint('stage4 frozen phase and exact Eye support copy verdicts with random rates')
if __name__=='__main__':globals()[sys.argv[1]](*sys.argv[2:])
