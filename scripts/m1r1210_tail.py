"""Absorbing ordered tail. Failed power uses synthetic encodings only."""
from m1r1210_pilot import *
from m1r1210_controls import decode_literal,signature
def room(cap):return (DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()>cap+1500+10
def satcall(spec,cap,tag):
 ip=G/f'inputs/{tag}.json';op=G/f'outputs/{tag}.json';rp=G/f'logs/{tag}.resource.json'
 if (R/f'SEAL_{tag}.json').exists():
  assert read(ip)==spec;seal=read(R/f'SEAL_{tag}.json');assert pin(rp)==seal['resource'];m=read(rp)
  if seal['output']:assert pin(op)==seal['output']
  return read(op)if m['reason']=='EXIT'and op.exists()else dict(status='CAPPED'if m['reason']in('TIME','MEMORY')else'ERROR',seconds=m['seconds'],resource=m)
 write(ip,spec);assert not op.exists()
 with(G/f'logs/{tag}.log').open('w')as f:m=run([PY,'-B','scripts/m1r1210_sat.py',str(ip),str(op)],cap,rp,stdout=f)
 dump('SEAL_'+tag,dict(utc=utc(),input=pin(ip),output=pin(op)if op.exists()else None,resource=pin(rp),Eye_bytes_opened=0))
 return read(op)if m['reason']=='EXIT'and op.exists()else dict(status='CAPPED'if m['reason']in('TIME','MEMORY')else'ERROR',seconds=m['seconds'],resource=m)
def xcall(cfg,ct,cap,tag,**kw):
 sp=R/f'SEAL_{tag}.json';op=G/f'outputs/{tag}.json';ip=G/f'inputs/{tag}.txt';rp=G/f'logs/{tag}.resource.json'
 if sp.exists():
  s=read(sp);assert ip.read_text()==serialize(cfg,ct,cap,**kw);assert pin(ip)==s['input']and pin(rp)==s['resource']
  if s['output']:assert pin(op)==s['output']
  m=read(rp);o=read(op)if op.exists()and m['reason']=='EXIT'else dict(status='CAPPED',seconds=m['seconds'],external_reason=m['reason'])
  return o|dict(resource=m,output_pin=pin(op)if op.exists()else None)
 return call(cfg,ct,cap,tag,**kw)
def parse(path):
 data=iter(Path(path).read_text().split());cap=float(next(data));base=int(next(data));rtl=int(next(data));en=int(next(data));limit=int(next(data))
 def v():return [int(next(data))for _ in range(int(next(data)))]
 cfg=config()
 for name in ['periods','ranks','multipliers','powers','shifts']:cfg[name]=v()
 cfg['body_offsets']=[v()for _ in range(9)];ct=[v()for _ in range(9)];alpha=v();sigma=v();tau=v();return cfg,ct,alpha,sigma,tau
def fallback():
 rows=[];reduced=[];clock('stage5_fallback_new_encoding')
 dump('TAIL_FREEZE1210',dict(utc=utc(),branch='FAILED_POWER_SYNTHETIC_ONLY',new_encoding=pin(ROOT/'scripts/m1r1210_sat.py'),reduced_cases=12,crossing49=6,reduced_cap=15,base_order=['M1_BEATTY17','M1_STERN17'],development_order=['EN','FI'],parameter_supplied_key_cap=30,diagnostic_rungs=['unknown_tau','unknown_sigma','unknown_tau_and_sigma','R_full_outer'],cap_per_rung=1800,source='Pinned1206developmentplants',rule='No Eye import or call in fallback; development diagnostics earn no gate credit',tail_admission='Full cap must fit before25-minute closeout'))
 for i in range(12):
  actual=set();expected=set()
  for refl in [0,1]:
   cfg,ct,alpha,sig,tf=parse(G/f'inputs/control_reduced_{i}_{refl}.txt');k={a:cfg[b][0]for a,b in [('period','periods'),('rank','ranks'),('multiplier','multipliers'),('power','powers'),('shift','shifts')]};k['offsets']=[o[0]for o in cfg['body_offsets']]
   for a,b in itertools.product(range(3),repeat=2):
    tt=tf.copy();tt[0]=a;tt[26]=b;dec=decode_literal(cfg,k|dict(tau=tt),sig,ct,alpha)
    if dec is not None:expected.add((k['multiplier'],k['shift'],a,b,tuple(map(tuple,dec))))
   o=satcall(dict(config=cfg,key=k,ct=ct,alphabet=alpha,sigma=sig,tau=tf,enumerate=True),15,f'tail_cnf_reduced_r2_{i}_{refl}');assert o['status']in('SAT','UNSAT'),('CNF_REDUCED_INCOMPLETE',i,o['status'])
   actual.update(signature(q)for q in o.get('solutions',[]))
  assert actual==expected,('FAILED_CONTROL_CNF',i);reduced.append(dict(case=i,cross49=i>=6,keys=len(actual),equal=True));dump('TAIL1210',dict(status='RUNNING',branch='FALLBACK',reduced=reduced,rows=rows,Eye_bytes_opened=0))
 bases=[('M1_BEATTY17',1),('M1_STERN17',2)];packets=[]
 for name,base in bases:
  for i,lang in enumerate(['EN','FI']):
   path=ROOT/f'generated/bp1206/answers/dev3_{name}_{i}.json';a=read(path);cfg=next(c for c in read(ROOT/'results/basepre_1206_20261108/LONG_DECODER_FREEZE1206.json')['designs']if c['name']==name);a['config']=cfg;verify(a,cfg,a['ciphertext']);small=fixed(cfg,a['key']);o=xcall(small,a['ciphertext'],30,f'tail_parameter_{name}_{i}',base=base,sigma=a['sigma'],tau=a['key']['tau']);assert o['status']=='SAT'and o['solutions'][0]['plaintext']==a['plaintext'],('FAILED_PARAMETER_CONTROL',name,i)
   row=dict(kind='parameter_supplied_key',base=name,language=lang,status='SAT',seconds=o['seconds'],correct=1027,total=1027,answer=pin(path),engine=pin(ENGINE));rows.append(row);packets.append((name,base,i,a));dump('TAIL1210',dict(status='RUNNING',branch='FALLBACK',reduced=reduced,rows=rows,Eye_bytes_opened=0))
 checkpoint('stage5 CNF reduced equivalence and base parameter supplied-key controls')
 # Fixed-component development diagnostics locate which global variables and
 # outer scans cost time. They are exposed, preordered and never a recovery gate.
 for rung in ['unknown_tau','unknown_sigma','unknown_tau_and_sigma','R_full_outer']:
  for name,base,i,a in packets:
   if not room(1800):rows.append(dict(kind=rung,base=name,language=['EN','FI'][i],status='NOT_RUN_TIME'));continue
   cfg=a['config'];small=cfg if rung=='R_full_outer'else fixed(cfg,a['key']);kw=dict(base=base)
   if rung=='unknown_tau':kw['sigma']=a['sigma']
   if rung=='unknown_sigma':kw['tau']=a['key']['tau']
   o=xcall(small,a['ciphertext'],1800,f'tail_{rung}_{name}_{i}',**kw);row=dict(kind=rung,base=name,language=['EN','FI'][i],status=o['status'],seconds=o['seconds'],outer_entered=o.get('outer_entered'),nodes=o.get('nodes'),propagations=o.get('propagations'),output=o['output_pin'],correct=None,owner_gate_credit=False)
   assert o['status']!='UNSAT','FAILED_CONTROL: supplied legal development plant rejected'
   if o['status']=='SAT':
    q=o['solutions'][0];verify(q,cfg,a['ciphertext']);n=sum(x==y for rr,ss in zip(q['plaintext'],a['plaintext'])for x,y in zip(rr,ss));row.update(correct=n,total=1027,all_nine_reencrypted=True,equivalence_certified=True)
   rows.append(row);dump('TAIL1210',dict(status='RUNNING',branch='FALLBACK',reduced=reduced,rows=rows,Eye_bytes_opened=0));print(rung,name,i,o['status'],o['seconds'],flush=True)
 # The alternative CNF gets the same preordered, fixed-outer unknown-memory
 # diagnostics if a full equal cap still fits. No actual-input branch exists.
 for name,base,i,a in packets:
  if not room(1800):rows.append(dict(kind='CNF_fixed_outer',base=name,language=['EN','FI'][i],status='NOT_RUN_TIME'));continue
  o=satcall(dict(config=fixed(a['config'],a['key']),key=a['key'],ct=a['ciphertext']),1800,f'tail_cnf_fixed_{name}_{i}');row=dict(kind='CNF_fixed_outer',base=name,language=['EN','FI'][i],status=o['status'],seconds=o['seconds'],correct=None,owner_gate_credit=False)
  assert o['status']!='UNSAT','FAILED_CONTROL: CNF rejected legal development plant'
  if o['status']=='SAT':
   q=o['solutions'][0];n=sum(x==y for rr,ss in zip(q['plaintext'],a['plaintext'])for x,y in zip(rr,ss));row.update(correct=n,total=1027,all_nine_reencrypted=True,equivalence_certified=True)
  rows.append(row);dump('TAIL1210',dict(status='RUNNING',branch='FALLBACK',reduced=reduced,rows=rows,Eye_bytes_opened=0));print('CNF',name,i,o['status'],o['seconds'],flush=True)
 dump('TAIL1210',dict(utc=utc(),status='COMPLETE',branch='FALLBACK',reduced=reduced,rows=rows,Eye_bytes_opened=0,no_owner_gate_credit=True));checkpoint('stage5 synthetic fallback tail complete')
def normal():
 clock('stage5_ordered_Eye_tail');cfg=config();rows=[];ct=read(G/'inputs/Eye1210_cached.json')['ct']
 jobs=[('RTL_Eye',ct,3600,True)]+[(f'parent{i}',None,3600,False)for i in [2,3]]
 for tag,cc,cap,rtl in jobs:
  if not room(cap):rows.append(dict(tag=tag,status='NOT_RUN_TIME'));continue
  if cc is None:
   p=sealed(read(ROOT/f'results/rgate_1199_20261108/SEAL_eye_null{tag[-1]}.json')['input']);cc=p.get('ct',p.get('ciphertext'))
  o=call(cfg,cc,cap,'tail_'+tag,rtl=rtl);row=dict(tag=tag,status=o['status'],seconds=o['seconds'],comparison='AGREES'if o['status']=='UNSAT'else'SPEED_GAP'if o['status']=='CAPPED'else'DISAGREES',output=o['output_pin'],readable=False)
  if o['status']=='SAT':
   q,sel=select(o,cfg,cc,rtl);verify(q,cfg,cc,rtl)
   from m1r1210_bp_readability import score as readable_score
   sc=readable_score(q['plaintext']);row.update(selection=sel,readability=sc,readable=sc['accepted_v3'],all_nine_reencrypted=True,plaintext=[''.join(ABC[a]for a in rr)for rr in q['plaintext']])
   if row['readable']:
    (ROOT/'notes/M1RED_20261108.md').write_text('# M1RED — READABLE LEGAL '+tag+' TEXT\n\nFrozen M1-3 X, independently re-encrypted all nine bodies; A27v3 passed.\n\n```text\n'+'\n'.join(row['plaintext'])+'\n```\n');rows.append(row);dump('TAIL1210',dict(status='READABLE_STOP',branch='NORMAL',rows=rows));checkpoint('readable legal tail text STOP');return
  rows.append(row);dump('TAIL1210',dict(status='RUNNING',branch='NORMAL',rows=rows))
 gate=read(ROOT/'results/rgate_1199_20261108/GATE_INPUT_SEAL1199.json');wave=0
 while room(1800):
  for i in [0,2]:
   if not room(1800):break
   plant=gate['packets'][i];p=sealed(plant['packet']);cc=p.get('ct',p.get('ciphertext'));o=call(cfg,cc,1800,f'tail_repeat_{wave}_{i}');g=grade(o,cfg,cc,plant['answer']);rows.append(dict(tag=f'repeat{wave}_plant{i}',status=o['status'],seconds=o['seconds'],output=o['output_pin'])|g);dump('TAIL1210',dict(status='RUNNING',branch='NORMAL',rows=rows))
  wave+=1
 dump('TAIL1210',dict(status='COMPLETE',branch='NORMAL',rows=rows));checkpoint('stage5 ordered RTL parents repeated plants complete')
def main():
 pilot=read(R/'PILOT1210.json')
 if read(R/'EYE1210.json')['status']=='READABLE_STOP':return
 if pilot['status']!='POWERED':fallback()
 else:normal()
if __name__=='__main__':main()
