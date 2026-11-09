"""Frozen synthetic diagnostic of necessary-domain CNF preprocessing."""
from m1r1210_tail import *
def projectcall(spec,cap,tag):
 ip=G/f'inputs/{tag}.json';op=G/f'outputs/{tag}.json';rp=G/f'logs/{tag}.resource.json';assert not op.exists();write(ip,spec)
 with(G/f'logs/{tag}.log').open('w')as f:m=run([PY,'-B','scripts/m1r1210_sat_projection.py',str(ip),str(op)],cap,rp,stdout=f)
 dump('SEAL_'+tag,dict(utc=utc(),input=pin(ip),output=pin(op)if op.exists()else None,resource=pin(rp),Eye_bytes_opened=0))
 if m['reason']=='EXIT'and op.exists():return read(op)
 return dict(status='CAPPED'if m['reason']in('TIME','MEMORY')else'ERROR',seconds=m['seconds'],resource=m)
def main():
 clock('necessary_domain_CNF_probe');assert read(R/'TAIL1210.json')['status']=='COMPLETE'
 freeze=dict(utc=utc(),source=pin(ROOT/'scripts/m1r1210_sat_projection.py'),model='Same fixed-outer M1 equations; necessary glyph support intersections only',controls=12,crossing49=6,control_cap=15,base_order=['M1_BEATTY17','M1_STERN17'],case_order=['EN','FI'],rungs=['supplied_full_key','mechanics_supplied_names_tau_unknown','affine_supplied_offsets_names_tau_unknown'],caps=[30,60,60],gate_credit=False,Eye_inputs_opened=0,admission='Every complete cap before25min closeout',prior_results_not_regraded=True)
 dump('PROJECTION_FREEZE1210',freeze);rows=[];controls=[]
 for i in range(12):
  actual=set();expected=set()
  for refl in [0,1]:
   if not room(15):raise RuntimeError('NOT_RUN_TIME: complete reduced control suite')
   cfg,ct,alpha,sig,tf=parse(G/f'inputs/control_reduced_{i}_{refl}.txt');k={a:cfg[b][0]for a,b in [('period','periods'),('rank','ranks'),('multiplier','multipliers'),('power','powers'),('shift','shifts')]};k['offsets']=[o[0]for o in cfg['body_offsets']]
   for a,b in itertools.product(range(3),repeat=2):
    tt=tf.copy();tt[0]=a;tt[26]=b;dec=decode_literal(cfg,k|dict(tau=tt),sig,ct,alpha)
    if dec is not None:expected.add((k['multiplier'],k['shift'],a,b,tuple(map(tuple,dec))))
   o=projectcall(dict(config=cfg,key=k,ct=ct,alphabet=alpha,sigma=sig,tau=tf,enumerate=True),15,f'projection_control_{i}_{refl}');assert o['status']in('SAT','UNSAT'),('PROJECTION_CONTROL_INCOMPLETE',i)
   actual.update(signature(q)for q in o.get('solutions',[]))
  assert actual==expected,('FAILED_CONTROL_PROJECTION',i);controls.append(dict(case=i,cross49=i>=6,keys=len(actual),equal=True))
 dump('PROJECTION1210',dict(status='CONTROLS_PASS',controls=controls,rows=rows))
 cfgs={c['name']:c for c in read(R/'FREEZE_JOB1210.json')['runtime']['designs']}
 for rung,cap in zip(freeze['rungs'],freeze['caps']):
  for name in freeze['base_order']:
   for i in range(2):
    if not room(cap):rows.append(dict(rung=rung,design=name,case=i,status='NOT_RUN_TIME'));continue
    a=read(ROOT/f'generated/bp1206/answers/dev3_{name}_{i}.json');cfg=cfgs[name];small=fixed(cfg,a['key']);mechanics={k:a['key'][k]for k in ['period','rank','multiplier','power','shift']};spec=dict(config=small,key=mechanics,ct=a['ciphertext'])
    if rung=='supplied_full_key':spec.update(sigma=a['sigma'],tau=a['key']['tau'])
    if rung=='affine_supplied_offsets_names_tau_unknown':small['body_offsets']=cfg['body_offsets']
    o=projectcall(spec,cap,f'projection_{rung}_{name}_{i}');assert o['status']not in('UNSAT','ERROR'),('FAILED_CONTROL_PROJECTION_FULL',name,i,o['status']);row=dict(rung=rung,design=name,case=i,status=o['status'],seconds=o['seconds'],correct=None,cap=cap)
    if o['status']=='SAT':
     q=o['solutions'][0];verify(q,cfg,a['ciphertext']);row.update(correct=sum(x==y for rr,ss in zip(q['plaintext'],a['plaintext'])for x,y in zip(rr,ss)),total=1027,all_nine_reencrypted=True,equivalence_certified=True)
    rows.append(row);dump('PROJECTION1210',dict(status='RUNNING',controls=controls,rows=rows,Eye_inputs_opened=0));print(rung,name,i,o['status'],o['seconds'],flush=True)
 dump('PROJECTION1210',dict(utc=utc(),status='COMPLETE',controls=controls,rows=rows,Eye_inputs_opened=0,no_gate_credit=True));checkpoint('support-filtered CNF synthetic diagnostic complete')
if __name__=='__main__':main()
