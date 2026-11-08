"""Conditional single Eye access and ordered fresh synthetic absorbing tail."""
from fd1194_ladder import *
from fd1194_build import null

def alert(out):
 w=out['witnesses'][0];f=score(w['plaintext']);accepted=f['accepted_v3']
 if accepted:
  write(R/'ALERT1194.json',dict(status='READABLE_LEGAL_EYE_CANDIDATE_VERIFY',output=out['receipt']['output'],features=f,rule=RULE,claim='A27v3 accepted a complete independently re-encrypted legal candidate. Puzzle solution still requires verification.'))
  print('ALERT: readable legal Eye candidate; stopping extra fitting for independent verification.',flush=True)
 return dict(full_SAT=True,readable=accepted,features=f,output=out['receipt']['output'])

def main():
 clock('stage5_start');f=read(R/'FREEZE1194.json');head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip();subprocess.run(['git','fetch','origin','main'],check=True);assert subprocess.run(['git','merge-base','--is-ancestor',head,'origin/main']).returncode==0
 for p in f['code']+[f['gate'],f['decoder'],f['readability']]:assert pin(ROOT/p['path'])==p,('freeze drift',p['path'])
 gate=read(R/'OWNER_GATE1194.json');m=next(m for m in designs()if m['name']==f['name']);cap=f['cap_seconds'];is_alert=False
 if f['Eye_authorized']:
  raw=(ROOT/f['Eye_path']).read_bytes();assert hashlib.sha256(raw).hexdigest()==SHA;local=G/'inputs/eye_cached.json';assert not local.exists();local.write_bytes(raw);z=json.loads(raw);eye=z.get('ct',z.get('ciphertext'));assert list(map(len,eye))==L
  write(R/'EYE_ACCESS1194.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),freeze_commit=head,packet=pin(local),one_authenticated_import=True))
  if gate['rung']=='R':
   out=call(dict(model=m,ct=eye),cap,'Eye_R_once');verdict=dict(status=out['status'],rung='R',readable=False,receipt=out['receipt'])
   if out['status']=='SAT':
    sr=alert(out);is_alert=sr['readable'];verdict.update(sr);rows=[]
    for i in range(4):
     ct=null(eye,1194300000+i);o=call(dict(model=m,ct=ct),cap,f'Eye_parent_null{i}');row=dict(case=i,status=o['status'],receipt=o['receipt'],readable=False)
     if o['status']=='SAT':row.update(features=score(o['witnesses'][0]['plaintext']));row['readable']=row['features']['accepted_v3']
     rows.append(row)
    verdict['parent_nulls']=rows
   write(R/'EYE_VERDICT1194.json',verdict)
  else:
   inputs=[('Eye',eye)]
   for i in range(4):
    rng=random.Random(1194628000+i);inputs.append((f'iid{i}',[[rng.randrange(83)for _ in range(n)]for n in L]))
   rows=[]
   for label,ct in inputs:
    o=death(m,ct,cap,f'legality_{label}',first=49);rows.append(dict(label=label,**o))
    if label=='Eye'and o['status']=='FULL_SAT':
     receipt=o['last_witness'];out=read(ROOT/receipt['output']['path'])|dict(receipt=receipt);sr=alert(out);is_alert=sr['readable']
   write(R/'EYE_VERDICT1194.json',dict(status='LEGALITY_ONLY',rung=gate['rung'],rows=rows,readable=is_alert,rank='No selected point rank from capped bounds. Pilot49 failures do not establish population medians.'))
 else:write(R/'EYE_VERDICT1194.json',dict(status='NOT_RUN_OWNER_GATE_FAILED',readable=False,Eye_read_or_hash=False,gate=pin(R/'OWNER_GATE1194.json')))
 if is_alert:
  clock('stage5_alert_verification_only');checkpoint('stage5 readable Eye alert candidate for verification');return
 names=read(R/'HOSTS1194.json')['selected'];end=START+dt.timedelta(seconds=12000)
 write(R/'TAIL_FREEZE1194.json',dict(names=names,plants_per_host=2,languages=['EN','FI'],cap_each=1800,workers=2,order='Two single full1800s calls on fresh EN/FI plants for best host, then two for second host. No restart, tuning, Eye fit or gate credit.',source_seeds=[1194500000,1194500001,1194500010,1194500011],key_seeds=[1194500050,1194500051,1194500060,1194500061],deadline_utc=end.isoformat(),missing='A full batch must fit before3:20; otherwise record NOT_RUN_TIME_LIMIT, never shorten cap.'))
 p=G/'inputs/build_tail.json';write(p,dict(phase='tail',names=names,rungs=['R'],cases=2,with_nulls=False));assert child(['scripts/fd1194_build.py',p],60,'build_tail')['reason']=='EXIT';packets=read(R/'TAIL_INPUT_SEAL1194.json')['rows'];rows=[]
 for name in names:
  clock('tail_host_before',name=name)
  if(end-dt.datetime.now(dt.timezone.utc)).total_seconds()<1820:
   rows.append(dict(name=name,status='NOT_RUN_TIME_LIMIT',required_full_wall_seconds=1803));continue
  rs=[r for r in packets if r['name']==name];outs=batch(rs,1800,f'tail_{name}_R');gs=[grade(r,o)for r,o in zip(rs,outs)];rows.append(dict(name=name,rung='R',cap_each=1800,grades=gs));write(R/'ABSORBING_TAIL1194.json',dict(rows=rows))
 write(R/'ABSORBING_TAIL1194.json',dict(rows=rows));clock('stage5_complete');checkpoint('stage5 conditional Eye disposition and ordered1800s synthetic tail')
if __name__=='__main__':main()
