"""One actual target-cell release in S2c, retaining the owner recovery gate."""
from s3c1230_decode import *

def plant(lang,seed):
 d=next(x for x in hosts()if x['index']==13 and x['transport_round']==1);pt,prov=source(lang,seed,tied=False)
 for cl in read(G/'pins/SKELETON1221.json')['levels']['S2c']:
  kept=[c for c in cl if c!=[7,58]];b,t=kept[0];a=pt[b][t]
  for b,t in kept:pt[b][t]=a
 if pt[7][58]==pt[5][54]:pt[7][58]=(pt[7][58]+1)%27
 k,s=draw(seed+900000,d);ct=encode(d,k,s,pt);return dict(host=d,ct=ct),dict(host=d,key=k,sigma=s,plaintext=pt,ciphertext=ct,source=prov)

def grade_literal(o,a,cap):
 if o['status']!='SAT':return dict(status=o['status'],success=False,seconds=o['seconds'])
 d=a['host']
 for cl in read(G/'pins/SKELETON1221.json')['levels']['S2c']:
  kept=[c for c in cl if c!=[7,58]]
  assert len({o['plaintext'][b][t]for b,t in kept})<=1
 assert physical(d,o['key'],o['sigma'],o['plaintext'])==a['ciphertext'];assert physical(d,a['key'],a['sigma'],a['plaintext'])==a['ciphertext'];correct=sum(x==y for x,y in zip(sum(o['plaintext'],[]),sum(a['plaintext'],[])));return dict(status='SAT',seconds=o['seconds'],correct=correct,success=correct>=1007 and o['seconds']<=cap,exact_independent_reencryption=True,residual_equivalence_certified=True)

def run():
 clock('literal_tail',True);d=next(x for x in hosts()if x['index']==13 and x['transport_round']==1)
 dump('LITERAL_PILOT_FREEZE1230',dict(utc=utc(),host=d,model='Frozen1226R plus S2c equalityclasses with actual cell(7,58) removed; every otherS2c class retained; state/clock/transport unchanged.',released=[7,58],former_pair=[[5,54],[7,58]],skeleton=pin(G/'pins/SKELETON1221.json'),solver=pin(ROOT/'scripts/s3c1230_literal_prefilter_solver.py'),pilot_cap=600,gate_required='After the2plantpilot, a fresh3/4 ownergate plus4UNSATnulls is stillrequired before the modified1800sEyeRcall. No two-plant gate bypass.',seed_base=1230007000000,source=pin(R/'SOURCES1230.json')));checkpoint('literal one-cell S2c release pilot freeze');pushed('LITERAL_PILOT_FREEZE1230')
 entries=[]
 for j,lang in enumerate(['EN','FI']):
  spec,a=plant(lang,1230007000000+j);tag='literalpilot_'+lang;write(G/'answers'/(tag+'.json'),a);entries.append((tag,spec,600))
 outs=wave(entries,'literal_pilot','s3c1230_literal_prefilter_solver.py',reserve=3360,cutoff=CUTOFF);dump('LITERAL_PILOT_SEAL1230',dict(utc=utc(),outputs={t:pin(G/'outputs'/(t+'.json'))for t in outs},sealed_before_answers=True));plants=[grade_literal(outs[t],read(G/'answers'/(t+'.json')),c)for t,s,c in entries];powered=all(x['success']for x in plants);dump('LITERAL_PILOT1230',dict(utc=utc(),POWERED=powered,plants=plants));checkpoint('literal release two-plant pilot '+('POWERED'if powered else'UNPOWERED'))
 if not powered:return
 cap=min(1800,8*max(x['seconds']for x in plants));dump('LITERAL_GATE_FREEZE1230',dict(utc=utc(),host=d,seed=1230007100000,cap=cap,solver=pin(ROOT/'scripts/s3c1230_literal_prefilter_solver.py'),success='>=3/4freshEN/FIplants98%plusprovenequivalence and exactindependentfullreencryption; all4matchednullsUNSAT; all8outputssealedbeforeanswers.',null_rule='Protected959-style matchednull, with unchangedS2ccoordinatesandborders, no solver conditioning.'));checkpoint('literal release owner-gate freeze');entries=[]
 for j,lang in enumerate(['EN','FI','EN','FI']):
  spec,a=plant(lang,1230007100000+j);tag='literalgate_'+str(j);write(G/'answers'/(tag+'.json'),a);entries.append((tag,spec,cap));null,cert=s959(spec['ct'],1230007200000+j);entries.append((tag+'_null',dict(host=d,ct=null),cap));write(G/'answers'/(tag+'_nullcert.json'),cert)
 entries.sort(key=lambda x:('_null'in x[0],x[0]));outs=wave(entries,'literal_gate','s3c1230_literal_prefilter_solver.py',reserve=3360,cutoff=CUTOFF-dt.timedelta(seconds=1860));dump('LITERAL_GATE_SEAL1230',dict(utc=utc(),outputs={t:pin(G/'outputs'/(t+'.json'))for t in outs},sealed_before_answers=True));plants=[grade_literal(outs['literalgate_'+str(j)],read(G/'answers'/('literalgate_'+str(j)+'.json')),cap)for j in range(4)];nulls=[outs['literalgate_'+str(j)+'_null']['status']for j in range(4)];passed=sum(x['success']for x in plants)>=3 and all(x=='UNSAT'for x in nulls)and all(outs['literalgate_'+str(j)+'_null']['seconds']<=cap for j in range(4));dump('LITERAL_GATE1230',dict(utc=utc(),status='PASS'if passed else'FAIL',plants=plants,nulls=nulls,cap=cap));checkpoint('literal release sealed gate '+('PASS'if passed else'FAIL'))
 if not passed:return
 p=read(R/'PINS1230.json')['Eye'];dump('LITERAL_EYE_FREEZE1230',dict(utc=utc(),gate=pin(R/'LITERAL_GATE1230.json'),Eye=p,cap=1800,solver=pin(ROOT/'scripts/s3c1230_literal_prefilter_solver.py'),rule='ExactlyoneEyeRcall,no retry; independentreencryption and unchangedA27v3 onSAT, then stopfortextreview.'));checkpoint('literal release one Eye R freeze');assert pin(ROOT/p['path'])==p;ct=read(ROOT/p['path'])['ct'];o=wave([('literal_Eye',dict(host=d,ct=ct),1800)],'literal_Eye','s3c1230_literal_prefilter_solver.py',cutoff=CUTOFF)['literal_Eye'];rec=dict(utc=utc(),status=o['status'],seconds=o['seconds'],cap=1800,readable=False)
 if o['status']=='SAT':
  assert physical(d,o['key'],o['sigma'],o['plaintext'])==ct;from s3c1230_readability import score
  rec.update(A27v3=score(o['plaintext']),stop_for_text_review=True)
 dump('LITERAL_EYE1230',rec);checkpoint('literal release Eye R result')
if __name__=='__main__':run()
