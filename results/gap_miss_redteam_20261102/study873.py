print('STEP873 STUDY ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from core873 import *
from independent873 import decode,recount_gaps,windows
import numpy as np
from scipy import stats
def jsonlines(p):
 with Path(p).open() as f:
  for line in f:yield json.loads(line)
def cohort(stage,n,part):
 clock(stage+'_before',part=part,n=n);folder=G/stage;folder.mkdir(exist_ok=True)
 base={'rebuild':873100000,'pilot':873300000,'main':873500000}[stage]
 t0=time.monotonic();corners=0
 with (folder/f'rows{part}.jsonl').open('w') as rows,(folder/f'packets{part}.jsonl').open('w') as packets:
  for i in range(part,n,2):
   s=source(base+i,i);k=key(base+i,s['A']);ct=encode(s['pt'],k)
   assert lawful(k);assert decode(ct,k)==s['pt']
   m=metrics(ct);assert recount_gaps(ct)==m['gaps']
   corners+=m['CMm5'];row=dict(trial=base+i,index=i,language=s['language'],book=s['book'],A=s['A'],family='I_ARC',**m)
   rows.write(canon(row)+'\n');packets.write(canon(dict(trial=base+i,index=i,source=s,key=k,ct=ct))+'\n')
   if i%128==part:clock(stage+'_progress',part=part,completed=i//2+1,seconds=time.monotonic()-t0)
 write(D/f'{stage.upper()}_PART{part}.json',clock(stage+'_complete',part=part,n=n//2,seconds=time.monotonic()-t0,corners=corners))
def ownrows(stage):return sorted([r for part in range(2) for r in jsonlines(G/stage/f'rows{part}.jsonl')],key=lambda r:r['index'])
def historical():
 result={};pins=[]
 def load(name,p,arms):
  if not p.exists():result[name]=[];return
  pins.append(dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)))
  for r in jsonlines(p):
   a=r.get('arm',r.get('id'))
   if a not in arms:continue
   z=dict(r);z['gaps']=r.get('gaps',r.get('gap_counts'));z['family']=name+'/'+a
   if z['gaps'] is not None:result.setdefault(name+'/'+a,[]).append(z)
 for part in range(2):load('866',Path('/Users/vycdev/code/NoitaEyePuzzle/results/k0_lawful_support_parity_20261102/generated/main')/f'part{part}'/'rows.jsonl',{'I_ARC','K0P_F1L','K0P_FSL','K0P_F1','K0P_FS','K0P'})
 load('872',ROOT/'results/source_gap_shape_20261102/generated/main_C/rows.jsonl',{'SB3L_I_ARC','SB3L_K0P','C3_I_ARC','C2_I_ARC','C3_I_ARC_NULL'})
 load('868A',ROOT/'results/marathon50_20261102/generated/main_A/rows.jsonl',{'I_ARC','QUARANTINE','QUARANTINE_NULL','I_ARC_NULL'})
 load('868B',ROOT/'results/marathon50_20261102/generated/main_B/rows.jsonl',{'S1','S1_NULL','S1_REF','POTTS'})
 for part in range(2):
  p=Path('/Users/vycdev/code/NoitaEyePuzzle/results/arc_parity_20261101/generated/main')/f'part{part}'/'rows.jsonl'
  load('788',p,{'I_SCAT','I_ARC_NULL','I_ARC_RB_NULL'})
 write(D/'HISTORICAL_INPUTS.json',pins)
 return result
def comparison():
 clock('rebuild_comparison_before');new=ownrows('rebuild');old=historical();tests=[]
 for fam in ['866/I_ARC','872/SB3L_I_ARC']:
  rr=old.get(fam,[])
  if not rr:continue
  for name in [f'gap{g}' for g in range(2,13)]+['S2','R','J','M','closures','closures_m','CMm5','LATE5']:
   def value(r):return r['gaps'][int(name[3:])-2] if name.startswith('gap') else r[name]
   x=[value(r) for r in new];y=[value(r) for r in rr]
   p=float(stats.fisher_exact([[sum(x),len(x)-sum(x)],[sum(y),len(y)-sum(y)]]).pvalue) if name in ['CMm5','LATE5'] else float(stats.ks_2samp(x,y).pvalue)
   tests.append(dict(reference=fam,metric=name,n_new=len(x),n_old=len(y),new_mean=float(np.mean(x)),old_mean=float(np.mean(y)),p=p))
 order=sorted(range(len(tests)),key=lambda q:tests[q]['p']);prev=0
 for rank,q in enumerate(order):
  prev=max(prev,min(1.,tests[q]['p']*(len(tests)-rank)));tests[q]['holm_p']=prev
 out=dict(tests=tests,alpha=.002,disagreements=[r for r in tests if r['holm_p']<.002],n=len(new),references={k:len(v) for k,v in old.items()},minimum_adjusted_p=min((r['holm_p'] for r in tests),default=None))
 write(D/'REBUILD_COMPARISON.json',out);clock('rebuild_comparison_complete',minimum_adjusted_p=out['minimum_adjusted_p'],disagreements=len(out['disagreements']));return out
def handchecks():
 clock('handchecks_before');checks=[]
 # First clean-room packet preserved under its original key.
 for packet in jsonlines(G/'first_packets.jsonl'):
  k=packet['key'];ct=encode(packet['source']['pt'],k)
  assert ct==packet['ct'];assert decode(ct,k)==packet['source']['pt'];assert detect(ct)==[list(z) for z in detect(ct)]
  checks.append(dict(trial=packet['source']['trial'],original_key_replay=True,independent_windows_agree=windows(ct)==sorted(detect(ct))))
 # Exact committed map geometry: no ciphertext labels are read.
 w=[[h['i'],h['j'],h['offset'],h['start'],h['end']] for h in read(ROOT/'results/coded_input_deck_20261030/PASSAGE_POSITIONS.json')['passages']]
 assert closures(w)==69 and closures(merge(w))==7
 write(D/'HANDCHECKS.json',dict(first_rows=checks,committed_map_geometry=dict(raw=closures(w),merged=closures(merge(w))),corrections=['Reader bank is circular traversal order from sampled origin, not sorted physical order; start rotation is zero. First four development rows retired; replacement rebuild uses fresh873100000 IDs.','LATE5 is bins3<=24,bin4>=28,bin5<=24 together with S2/bin1/bin2 gates.','Triangle agreement is the maximum supported positional zero-offset body triangle, not a sum of arbitrary label-map compositions.','Noncommuting excludes pairs where both are among the five historical named maps.'],hand_example=dict(bank=[7,10,13,16],source=[0,1,2,3],shift_before_fourth=6,reader_index_fourth=(3+6)%4,reader_site_fourth=10,first_three_updates='C only',fourth_update='C composed with P_letter0')))
 clock('handchecks_complete')
if __name__=='__main__':
 cmd=sys.argv[1]
 if cmd=='cohort':cohort(sys.argv[2],int(sys.argv[3]),int(sys.argv[4]))
 elif cmd=='compare':comparison()
 elif cmd=='handchecks':handchecks()
 elif cmd=='schemas':
  h=historical();print({k:len(v) for k,v in h.items()})
  for k,v in h.items():
   if v:print(k,sorted(v[0]),v[0].get('arm',v[0].get('id')))
