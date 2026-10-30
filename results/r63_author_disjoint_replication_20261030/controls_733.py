"""Pre-natural full serialized consumer and mutation rehearsals."""
import os
for n in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS']:os.environ[n]='1'
import json,pathlib,time,datetime,copy,math
import numpy as np
from scipy.stats import beta
import measure_733 as M,consumer_733 as C,rebuild_733 as R,fixtures_733 as F
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';P=json.loads((D/'PROTOCOL_733.json').read_text());plan=P['main'];seed=P['bootstrap_seed'];start=time.monotonic();records=[]
expected={'four_states':'00=264,01=256,10=252,11=252; allocation=-1/256; standardized=-1/258','all_positive':'+1','all_negative':'-1','all_tied':'0,p=1','unequal_reversal':'EN 384 positive,128 negative; FI 512 zero: allocation=1/4, standardized=-1/6; delete EN book1=-1/2','threshold':'18/13/69/119/25, conflicts0, S2=45 or95, early6/144 and next8/144 all pass; strict below floor or S2=44/96 and wrong bin fail','missing':'one missing arm gives 1023 complete, missing 1; empty stratum gives undefined standardized','power':'2000 draws of 1024 under .70/.05/.20/.05; exact95 lower >=.80; symmetric .70/.125/.125/.05 reported, no point-size stop'}
(D/'EXPECTED_733.json').write_text(json.dumps(expected,indent=2)+'\n')
def identities(rows):return {f"{r['trial']}:{r['id']}":{k:r[k] for k in ('source_hash','deck_hash','core_hash','key_hash')} for r in rows}

def compare(name,rows,jobs=plan):
 dest=G/('fixture_'+name);dest.mkdir();(dest/'rows.json').write_text(json.dumps(rows,separators=(',',':')));(dest/'plan.json').write_text(json.dumps(jobs,separators=(',',':')));rr=json.loads((dest/'rows.json').read_text());jj=json.loads((dest/'plan.json').read_text());ii=identities(rr);a,ad=C.report(rr,jj,seed,ii);b,bd=R.rebuild(rr,jj,seed,ii);assert a==b,name;assert ad==bd,name;assert C.markdown(a)==R.render(b),name
 (dest/'canonical.json').write_text(json.dumps(a,sort_keys=True,indent=2)+'\n');(dest/'canonical.md').write_text(C.markdown(a));records.append({'name':name,'rows':len(rr),'pairs':a['full']['n'],'all_2000_draws_match':True,'json_equal':True,'markdown_equal':True});return a,ad
r=F.pairs(plan,lambda j,i:((0,0),(0,1),(1,0),(1,1))[((i%512)//6)%4]);a,draws=compare('states',r);print('states',a['full']['states'],a['full']['allocation_difference'],a['full']['equal_language_book_difference'],flush=True)
# Freeze actual expectations explicitly from deterministic ordinal placement.
assert a['full']['states']=={'00':264,'01':256,'10':252,'11':252};assert abs(a['full']['allocation_difference']+1/256)<1e-12 and abs(a['full']['equal_language_book_difference']+1/258)<1e-12
for name,state,delta in [('positive',(1,0),1),('negative',(0,1),-1),('tie',(1,1),0)]:
 out,_=compare(name,F.pairs(plan,lambda j,i,s=state:s));assert out['full']['equal_language_book_difference']==delta
 if name=='tie':assert out['full']['paired_p']==1
missing=F.pairs(plan,lambda j,i:(0,0))[:-1];m,_=compare('missing_arm',missing);assert m['full']['n']==1023 and m['full']['missing']==1
empty=F.pairs(plan,lambda j,i:(0,0));empty=[r for r in empty if r['book']!=plan[0]['book']];m,_=compare('empty_book',empty);assert m['full']['equal_language_book_difference'] is None
unequal=[{'trial':733800000+i,'language':'en' if i<512 else 'fi','book':1 if i<384 else 2 if i<448 else 3 if i<512 else 4} for i in range(1024)]
u=F.pairs(unequal,lambda j,i:(1,0) if j['book']==1 else (0,1) if j['language']=='en' else (0,0));s,_=compare('reversal',u,unequal);assert abs(s['full']['allocation_difference']-.25)<1e-12 and abs(s['full']['equal_language_book_difference']+1/6)<1e-12 and s['deletions']['1']['equal_language_book_difference']==-.5 and s['deletions']['4']['equal_language_book_difference'] is None
# Every threshold boundary is serialized into a full planned fixture and both consumers.
def modified(label, mutate, expected_flag):
 rr=F.pairs(plan,lambda j,i:(1,1));x=rr[0];mutate(x);x['S2']=sum(x['lag_hits'][:32]);x['E8']=sum(x['lag_hits'][:8])/x['S2'] if x['S2'] else None;x['J5'],x['C5']=M.flags(x,x['lag_hits'],x['lag_opportunities'],x['doubles']); assert (x['J5'],x['C5'])==expected_flag;(compare('boundary_'+label,rr))
for key in ('passages','extras','closures','noncommuting','triangle_agreements'):modified(key,lambda r,key=key:r.__setitem__(key,r[key]-1),(False,False))
modified('conflict',lambda r:r.__setitem__('triangle_failures',1),(False,False));modified('unknown',lambda r:r.__setitem__('closure_status','UNKNOWN'),(None,None));modified('double',lambda r:r.__setitem__('doubles',1),(True,False))
modified('s2low',lambda r:r['lag_hits'].__setitem__(8,30),(True,False));modified('s2high',lambda r:(r['lag_hits'].__setitem__(8,36),r['lag_hits'].__setitem__(9,36),r['lag_hits'].__setitem__(10,10)),(True,False))
modified('s2upper',lambda r:(r['lag_hits'].__setitem__(8,36),r['lag_hits'].__setitem__(9,36),r['lag_hits'].__setitem__(10,9)),(True,True))
modified('early',lambda r:(r['lag_hits'].__setitem__(0,3),r['lag_hits'].__setitem__(8,30)),(True,False));modified('next',lambda r:(r['lag_hits'].__setitem__(4,1),r['lag_hits'].__setitem__(8,32)),(True,False))
modified('no_early',lambda r:(r['lag_opportunities'].__setitem__(slice(0,4),[0]*4),r['lag_hits'].__setitem__(slice(0,4),[0]*4)),(True,None))
modified('no_next',lambda r:(r['lag_opportunities'].__setitem__(slice(4,8),[0]*4),r['lag_hits'].__setitem__(slice(4,8),[0]*4)),(True,None))
# Identity/metadata fault injections against actual serialized join.
mutations=[]
for field in ('source_hash','deck_hash','core_hash','book','language'):
 z=copy.deepcopy(r);z[0][field]=z[2][field] if field not in ('language',) else 'fi'
 try:C.join(z,plan,identities(r))
 except AssertionError:mutations.append(field)
 else:raise AssertionError('undetected '+field)
assert M.lag1([[0,1,2,3],[0,9,2]])==M.lag2([[0,1,2,3],[0,9,2]])==([1]+[0]*63,[1]+[0]*63)
import audit_733 as A
assert M.graph([[0,1,2,3],[0,9,2]],[])==A.audit([[0,1,2,3],[0,9,2]],[])
# Actual instrument mutations: strict floors and omitted conjunct must violate known fixture values.
g=dict(passages=18,extras=13,closures=69,closure_status='AT_LEAST',noncommuting=119,triangle_agreements=25,triangle_failures=0);h=[2,2,1,1,2,2,2,2,31]+[0]*55;o=[36]*64
assert M.flags(g,h,o,0)==(True,True);assert not (g['passages']>18); assert not (144*sum(h[:4])<6*sum(o[:4]));assert M.flags(g,h,o,1)==(True,False) and M.flags(g,h,o,0)[1]
# Inject actual faulty classifiers into the production join; expected rows remain unchanged.
original_flags=M.flags
base=F.pairs(plan,lambda j,i:(1,1));base_ids=identities(base)
def catches(label,fn,rows=base,ids=base_ids):
 M.flags=fn
 try:
  C.join(rows,plan,ids)
 except AssertionError:mutations.append(label)
 else:raise AssertionError('undetected scientific mutant '+label)
 finally:M.flags=original_flags
catches('strict_passage_floor',lambda g,h,o,d: (False,False) if g['passages']==18 else original_flags(g,h,o,d))
catches('strict_early_floor',lambda g,h,o,d: (True,False) if 144*sum(h[:4])==6*sum(o[:4]) else original_flags(g,h,o,d))
double=F.pairs(plan,lambda j,i:(1,1));double[0]['doubles']=1;double[0]['C5']=False;double_ids=identities(double)
catches('omitted_double_conjunct',lambda g,h,o,d: original_flags(g,h,o,0),double,double_ids)
swapped=copy.deepcopy(base);swapped[0]['id'],swapped[1]['id']=swapped[1]['id'],swapped[0]['id']
try:C.join(swapped,plan,base_ids)
except AssertionError:mutations.append('arm_swap')
else:raise AssertionError('arm swap undetected')
# Matched pairs all equal: paired bootstrap has zero contrast in every draw; an arm-wise bootstrap does not.
rng=np.random.default_rng(73320261034);v=np.arange(100)%2;idx=rng.integers(0,100,(2000,100));assert np.all((v[idx]-v[idx]).mean(axis=1)==0);assert np.any(v[rng.integers(0,100,(2000,100))].mean(axis=1)!=v[rng.integers(0,100,(2000,100))].mean(axis=1))
# Swapping arms reverses sign; per-packet denominator halves the actual estimate.
joined=C.join(u,unequal,identities(u))[0];correct=C.stats(joined,unequal)['allocation_difference'];bad_packet=sum(int(a['C5'])-int(b['C5']) for a,b in joined)/(2*len(joined));assert correct==.25 and bad_packet==.125 and bad_packet!=correct
bad_weights=sum(int(a['C5'])-int(b['C5']) for a,b in joined)/len(joined);assert bad_weights==.25 and abs(s['full']['equal_language_book_difference']-bad_weights)>.4
corrupt=copy.deepcopy(r);corrupt[0]['source_hash']=corrupt[2]['source_hash'];trial_only={}
for item in corrupt:trial_only.setdefault(item['trial'],[]).append(item)
assert len(trial_only[plan[0]['trial']])==2
try:C.join(corrupt,plan,identities(r))
except AssertionError:mutations.append('trial_only_join')
else:raise AssertionError('trial-only join mutant undetected')
power={};rng=np.random.default_rng(P['power_seed'])
for name,probs in [('positive',[.70,.05,.20,.05]),('symmetric',[.70,.125,.125,.05])]:
 observations=rng.choice(4,size=(2000,1024),p=probs);hits=0
 for a in observations:
  c=np.bincount(a,minlength=4);hits+=C.paired_p(int(c[2]),int(c[1]))<.01
 ci=[0 if hits==0 else float(beta.ppf(.025,hits,2001-hits)),1 if hits==2000 else float(beta.ppf(.975,hits+1,2000-hits))];power[name]={'detections':int(hits),'n':2000,'exact95':ci,'probabilities':probs}
assert power['positive']['exact95'][0]>=.8
(D/'POWER_733.json').write_text(json.dumps(power,indent=2)+'\n');(D/'CONTROLS_733.json').write_text(json.dumps({'status':'PASS','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'elapsed_seconds':time.monotonic()-start,'fixtures':records,'detected_identity_mutants':mutations,'additional_faults':['strict floor inequality','strict early inequality','omitted no-double conjunct','trial-only source join','arm reversal','per-packet denominator','unpaired bootstrap','wrong book weights'],'notes':'All full-size fixtures derive flags from primitives; matched immutable source/deck/core identities checked. Fault demonstrations are primitive assertions; historical 16-carrier and four discovery controls recorded separately.'},indent=2)+'\n');print('CONTROLS PASS',time.monotonic()-start,flush=True)
