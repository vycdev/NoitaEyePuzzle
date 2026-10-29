"""Validate exact fixed-key moment recursions against independent physical decks."""
import os
os.environ['PYTHONDONTWRITEBYTECODE']='1'
import datetime,json,time,itertools
from pathlib import Path
from model import *
O=Path(__file__).resolve().parent;GEN=O/'generated';GEN.mkdir(exist_ok=True)
START=datetime.datetime.fromisoformat('2026-10-29T14:00:22+00:00')
def clock(stage):
 now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-START).total_seconds();assert elapsed<10800
 z={'stage':stage,'utc':now.isoformat(),'charged_elapsed_seconds':elapsed,'remaining_seconds':10800-elapsed}
 with (O/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(z)+'\n')
 print(json.dumps(z),flush=True)
def save(name,x):
 (O/name).write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def key_json(k):return {x:(v.tolist() if isinstance(v,np.ndarray) else v) for x,v in k.items() if x!='M'}
def exact_support_check(k):
 f=(delta(k)==ID).astype(float);M=k['M'];H=Hdelta(delta(k));errs=[]
 for _ in range(64):
  errs.append(float(np.max(abs(f-np.diag(H)))))
  f=M@f;H=step(H,k,False)
 assert max(errs)<1e-12
 # Enumerate the first three iid two-letter histories independently.
 U=k['U'];read=k['read'];d=delta(k);expected=[];physical=[]
 H=Hdelta(d)
 for t in range(1,4):
  expected.append(float(H[read[:2],read[:2]].mean()))
  vals=[]
  for word in itertools.product(range(2),repeat=t):
   D=ID.copy();E=d.copy()
   for q in word[:-1]:D=D[U[q]];E=E[U[q]]
   q=word[-1];vals.append(int(D[read[q]]==E[read[q]]))
  physical.append(float(np.mean(vals)));H=(H[U[0]][:,U[0]]+H[U[1]][:,U[1]])/2
 assert max(abs(np.array(physical)-expected))<1e-12
 return {'max_support_vector_vs_H_error':max(errs),'two_letter_exhaustive_expected':expected,'physical':physical,'enumerated_histories':14}
def main():
 clock('before_fixed_key_validation');out=[];keys={};audits=[];n=4000
 schedules={'shared':[],'early_three':[1,2,3],'spread_four':[4,12,20,28]}
 for z,kind in enumerate(['uniform','tc']):
  for m in MS:
   k=key(m,kind,122000000+z*100000+m);keys[f'{kind}{m}']=k;audits.append({'kind':kind,'m':m,**exact_support_check(k)})
   for s,edits in schedules.items():
    sid=len(out);y=sim_pair(k,edits,n,122010000+sid);a=curve(k,edits)
    out.append({'cell':f'{kind}-m{m}-{s}','kind':kind,'m':m,'k_initial':int(np.count_nonzero(delta(k)!=ID)),'schedule':edits,**summary(y,binmean(a))})
 for m in MS:
  k=keys[f'uniform{m}']
  for support in [77,78,79]:
   sid=len(out);r=rng(122020000+sid);d=random_delta(r,n,support);y=sim_pair(k,[],n,122030000+sid,d)
   out.append({'cell':f'uniform-m{m}-supplied-stationary-k{support}','initial_state':'uniform supplied support, not necessarily a legal single fork','m':m,'k_initial':support,**summary(y,np.repeat(1-support/N,5))})
 for m in MS:
  k=key(m,'tc',122040000+m,c=0);keys[f'tc0{m}']=k
  for support in [38,39]:
   sid=len(out);r=rng(122050000+sid);d=random_delta(r,n,support,0);y=sim_pair(k,[],n,122060000+sid,d)
   out.append({'cell':f'tc0-m{m}-supplied-stationary-kF{support}','initial_state':'uniform supplied F support, not necessarily a legal single fork','m':m,'kF_initial':support,'kN_initial':0,**summary(y,np.repeat(1-support/41,5))})
 save('FORMULA_VALIDATION.json',{'pairs_per_cell':n,'cells':out,'cells_total':len(out),'pair_total':n*len(out),'bins':BINS,'strict_failures':[q['cell'] for q in out if not q['pass_every_bin']],'every_failure_disclosed':True,'no_seed_replacement':True})
 save('EXACT_ORACLES.json',audits)
 save('KEYS.json',{s:key_json(k) for s,k in keys.items()})
 clock('fixed_key_validation_complete')
if __name__=='__main__':main()
