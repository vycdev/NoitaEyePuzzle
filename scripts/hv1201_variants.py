from hv1201_harness import *
from hv1201_selector import *
from hv1201_sources import source_packet

def plant(variant,seed,tag,lang,book):
 c=config(variant);k,s=draw(c,seed);pt,prov=source_packet(lang,seed,mode=variant if variant in('A26','A30')else'A27',book=book);ct=encode(c,k,s,pt);p=G/f'answers/{tag}.json';ip=G/f'inputs/packet_{tag}.json';assert not p.exists(),tag
 write(p,dict(config=c,key=k,sigma=s,plaintext=pt,ct=ct,provenance=prov,seed=seed,language=lang,book=book));write(ip,dict(ct=ct));return dict(answer=pin(p),packet=pin(ip),seed=seed,language=lang,book=book)
def controls(variant):
 from hv1201_controls import controls as reduced
 clock('stage2_controls',variant=variant)
 if not(R/'SUPERVISOR_SELFTEST1201.json').exists():
  from hv1201_supervisor_checks import main as supervisor_checks
  supervisor_checks()
 reduced(variant)
 p=plant(variant,1201107000+['RTL','CARRY','A30'].index(variant),f'fullcontrol_{variant}','EN',768);a=read(ROOT/p['answer']['path']);o=call(dict(config=a['config'],ct=a['ct'],supplied=a['key'],sigma=a['sigma'],tau=a['key']['tau']),60,f'fullcontrol_{variant}','driver');check(o,a['config'],a['ct']);assert o['status']=='SAT'and o['plaintext']==a['plaintext'],o
 write(R/f'ADMIT_{variant}1201.json',dict(status='ADMITTED',reduced=pin(R/f'CONTROLS_{variant}1201.json'),full_supplied_key=dict(status='PASS',correct=1027,seconds=o['seconds']),counting=next(x for x in read(R/'VARIANTS1201.json')['rows']if x['variant']==variant)))
 checkpoint(f'stage2 {variant} twelve complete-keyset and full physical controls')
def pilot(variant,tail=False):
 tail=tail or (dt.datetime.now(dt.timezone.utc)-START).total_seconds()+1800>8400
 clock('stage3_pilot'if not tail else'stage5_pilot',variant=variant);assert remaining()>1900+1200;assert read(R/f'ADMIT_{variant}1201.json')['status']=='ADMITTED'
 i=['RTL','CARRY','A30'].index(variant);base=1201600000 if tail else 1201100000;pp=[plant(variant,base+10000*i+100+j,f'pilot_{variant}_{j}',lang,book)for j,(lang,book)in enumerate([('EN',768),('FI',13164)])];c=config(variant);jobs=[(dict(config=c,ct=read(ROOT/p['packet']['path'])['ct']),1800,f'pilot_{variant}_{j}','driver')for j,p in enumerate(pp)]
 write(R/f'PILOT_INPUT_{variant}1201.json',dict(packets=pp,cap_each=1800,order=['EN','FI'],supplied='None',all_before_decode=True,gate_credit=False));oo=batch(jobs);write(R/f'PILOT_SEAL_{variant}1201.json',dict(outputs=[o['output']for o in oo],both_sealed_before_answers=True))
 gg=[grade(o,c,j[0]['ct'],read(ROOT/p['answer']['path']))for o,j,p in zip(oo,jobs,pp)];powered=all(g['success']for g in gg);write(R/f'PILOT_{variant}1201.json',dict(status='POWERED'if powered else'FAIL',rows=gg,cap_each=1800));checkpoint(f'stage3 {variant} exposed EN FI pilot '+('POWERED'if powered else'not powered'));return powered

def gate(variant):
 clock('stage4_gate',variant=variant);assert read(R/f'PILOT_{variant}1201.json')['status']=='POWERED';assert remaining()>3000
 c=config(variant);i=['RTL','CARRY','A30'].index(variant)
 freeze=dict(variant=variant,config=c,code=[pin(p)for p in sorted((ROOT/'scripts').glob('hv1201_*'))],binary=pin(G/'solver'),selector=pin('scripts/hv1201_selector.py'),selector_tables=read(R/'PINS1201.json')['S1199_tables'],readability=pin('scripts/hv1201_readability.py'),rule_sha256=RULE,reservations=pin(R/'RESERVATIONS1201.json'),sources=pin(R/'SOURCES1201.json'),cap_each=1800,plant_seeds=[1201400000+100*i+j for j in range(4)],null_seeds=[1201450000+100*i+j for j in range(4)],books=[1260,4300,13165,13174],languages=['EN','EN','FI','FI'],null_law='Keep first49 in traversal order, full histogram; shuffle remainder independently. RTL reverses natural row before shuffling traversal tail then reverses back.',success='At least3/4 plants>=1007/1027 correct after S1199, legal exact reencryption certifies residual equivalence; no A27v3 readable null output; capped null with no output allowed(new1968), capped plant unsuccessful.3/4 marginal.',separation='Procedural separate inputs/answers/outputs under one executor, no independent evaluator or OS isolation.',Eye_call='One per PASS after pushedFREEZE1201B; at least1800s equal cap with parentnull. No Eye fit before gate.')
 write(R/f'GATE_FREEZE_{variant}1201.json',freeze);checkpoint(f'stage4 {variant} fresh gate frozen before plants')
 pp=[plant(variant,s,f'gate_{variant}_{j}',freeze['languages'][j],freeze['books'][j])for j,s in enumerate(freeze['plant_seeds'])];jobs=[]
 for j,p in enumerate(pp):
  ct=read(ROOT/p['packet']['path'])['ct'];rng=random.Random(freeze['null_seeds'][j]);null=[]
  for r in ct:
   rr=r[::-1]if c['reverse']else r;tail=rr[49:].copy();rng.shuffle(tail);rr=rr[:49]+tail;null.append(rr[::-1]if c['reverse']else rr)
  for kind,data in [('plant',ct),('null',null)]:jobs.append((dict(config=c,ct=data),1800,f'gate_{variant}_{j}_{kind}','driver'))
 write(R/f'GATE_INPUT_{variant}1201.json',dict(packets=pp,inputs=[dict(tag=j[2],ct_sha256=hashlib.sha256(json.dumps(j[0]['ct']).encode()).hexdigest())for j in jobs],all_before_decode=True));oo=[]
 for z in range(0,8,2):
  # Full equal1800s calls must fit, preserving final20minutes. No shortened calls.
  if remaining()<3000:break
  oo.extend(batch(jobs[z:z+2]));write(R/f'GATE_PARTIAL_{variant}_{z}1201.json',dict(outputs=[o['output']for o in oo],answers_not_opened=True));checkpoint(f'stage4 {variant} sealed gate pair{z//2}')
 write(R/f'GATE_OUTPUT_{variant}1201.json',dict(outputs=[o['output']for o in oo],all8sealed_before_answers=len(oo)==8))
 if len(oo)!=8:
  write(R/f'OWNER_GATE_{variant}1201.json',dict(status='INCOMPLETE_TIME_LIMIT',completed=len(oo),remaining_seconds=remaining(),answers_not_graded=True));return False
 from hv1201_readability import score
 gg=[]
 for z,(o,job)in enumerate(zip(oo,jobs)):
  if z%2==0:g=grade(o,c,job[0]['ct'],read(ROOT/pp[z//2]['answer']['path']))
  else:
   if o['status']=='CAPPED'and o.get('output'):
    raw=read(ROOT/o['output']['path'])
    if raw.get('status')=='SAT':
     raw['tau']=raw['tau'][:c['alphabet']]
     if c['reverse']:raw['plaintext']=[r[::-1]for r in raw['plaintext']]
     raw['seconds']=o['seconds'];raw['late_or_capped_process_output']=True;o=raw
   q,s=select(o,c,job[0]['ct']);sf=score(c,q['plaintext'])if q['status']=='SAT'else None;g=dict(status=q['status'],readable=bool(sf and sf['accepted_v3']),success=not bool(sf and sf['accepted_v3']),selection=s,score=sf,seconds=o['seconds'])
  gg.append(g)
 n=sum(x['success']for x in gg[::2]);passed=n>=3 and all(x['success']for x in gg[1::2]);write(R/f'OWNER_GATE_{variant}1201.json',dict(status='PASS'if passed else'FAIL',plant_successes=n,plant_grades=gg[::2],null_grades=gg[1::2],marginal=passed and n==3,all8sealed_before_answers=True));checkpoint(f'stage4 {variant} fresh owner gate '+('PASS'if passed else'FAIL'));return passed

def eye(variant):
 clock('stage4_eye_freeze',variant=variant);assert read(R/f'OWNER_GATE_{variant}1201.json')['status']=='PASS';cap=min(3600,int(remaining()-1800));assert cap>=1800
 f=dict(variant=variant,config=config(variant),cap_each=cap,gate=pin(R/f'OWNER_GATE_{variant}1201.json'),decoder=pin(R/f'GATE_FREEZE_{variant}1201.json'),binary=pin(G/'solver'),code=[pin(p)for p in sorted((ROOT/'scripts').glob('hv1201_*'))],packet_sha256=SHA,null_seeds=[1201300001,1201300002,1201300003,1201300004],counting=next(x for x in read(R/'VARIANTS1201.json')['rows']if x['variant']==variant),one_frozen_Eye_call=True)
 write(R/f'FREEZE1201B_{variant}.json',f);write(R/'FREEZE1201B.json',f);checkpoint(f'FREEZE1201B {variant} gate PASS before one Eye decode');packet=read(G/'inputs/Eye.json');ct=packet.get('ct',packet.get('ciphertext'));c=config(variant)
 ip=G/f'inputs/parent_{variant}.json';op=G/f'outputs/parent_{variant}.json';write(ip,dict(parent=ct,seed=f['null_seeds'][0]));child(['scripts/hv1201_null.py',ip,op],90,'parent_'+variant);p=read(op);assert p['status']=='PASS';write(R/f'PARENT_{variant}1201.json',{k:v for k,v in p.items()if k!='ciphertext'})
 data=[ct,p['ciphertext']];oo=batch([(dict(config=c,ct=d),cap,f'eye_{variant}_{j}','driver')for j,d in enumerate(data)]);rows=[]
 from hv1201_readability import score
 for j,(o,d)in enumerate(zip(oo,data)):
  q,s=select(o,c,d);r=dict(label='Eye'if j==0 else'parentnull',status=o['status'],seconds=o['seconds'],cap_each=cap,selection=s,output=o['output'],counting_horizon=f['counting']['counting_horizon'],readable=False)
  if q['status']=='SAT':
   r['score']=score(c,q['plaintext']);r['readable']=r['score']['accepted_v3'];abc='abcdefghijklmnopqrstuvwxyzåäö 'if c['alphabet']==30 else ABC[:c['alphabet']];r['text']={n:''.join(abc[v]for v in rr)for n,rr in zip(NAMES,q['plaintext'])}
  rows.append(r)
 write(R/f'EYE_{variant}1201.json',dict(rows=rows,one_Eye_call=True));checkpoint(f'stage4 {variant} frozen Eye and equal-cap null outcome')
if __name__=='__main__':
 action,variant=sys.argv[1:3];{'controls':controls,'pilot':pilot,'tailpilot':lambda v:pilot(v,True),'gate':gate,'eye':eye}[action](variant)
