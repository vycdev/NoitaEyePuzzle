"""One prospectively frozen1800s literal-release gate, no same-budget retry."""
from s3c1230_literal import *
def freeze():
 dump('LITERAL_FULLGATE_PLAN1230',dict(utc=utc(),model=read(R/'LITERAL_PILOT_FREEZE1230.json')['model'],host=next(x for x in hosts()if x['index']==13 and x['transport_round']==1),source=pin(R/'SOURCES1230.json'),solver=pin(ROOT/'scripts/s3c1230_literal_prefilter_solver.py'),plant_generator=pin(ROOT/'scripts/s3c1230_literal.py'),code=pin(ROOT/'scripts/s3c1230_literal_fullgate.py'),seed_base=1230007400000,null_seed_base=1230007500000,gate_cap=1800,Eye_cap=1800,condition='Onlyifno1800sgateandnoEyeRcallhasalreadybeenperformedforthisliteral-releasemodel. A capped600spilot isnotgatecredit. Onefreshfull-budget gate only, no samebudget retries.',rationale='Stage4explicitlyrequests1800sEyeRaftertwo-plantpilot; the standingownerrule requiresfresh3/4plants98%plusprovenequivalence and4completeUNSATnullsunderthatfullbudget. Thisplan is frozenbeforethe600spilotanswersaregraded.',success='>=3/4of2EN2FI at1007/1027, exactindependentreencryptionunderbothlegalkeys;4/4nullsUNSATwithin1800. All8outputssealedbeforeanswers.',scheduling='Callbycall atfull1800; reserve1800Eye+1500closeout+60checkpoint and15launch beforeeverygatecall. Nofour-wave worstcasereservation. CallsnotfittingremainUNRUN;partialFAILcannotbe regraded.'));checkpoint('conditional literal full1800s owner-gate plan before pilot answer reveal')
def run_full():
 f=read(R/'LITERAL_FULLGATE_PLAN1230.json');pushed('LITERAL_FULLGATE_PLAN1230')
 if (R/'LITERAL_EYE1230.json').exists()or(R/'LITERAL_FULL_EYE1230.json').exists():return
 if (R/'LITERAL_GATE1230.json').exists()and read(R/'LITERAL_GATE1230.json')['cap']>=1800:return
 assert (R/'LITERAL_PILOT1230.json').exists(),'TWOPLANT_PILOT_REQUIRED'
 d=f['host'];cap=1800
 dump('LITERAL_FULLGATE_FREEZE1230',f|dict(utc=utc(),plan=pin(R/'LITERAL_FULLGATE_PLAN1230.json'),pilot=pin(R/'LITERAL_PILOT1230.json'),rule='Original600spilotgradeunchanged. Newfresh1800sgatebudgetandinputs, notaretryofany1800sgate.'))
 checkpoint('literal fresh full1800s gate freeze');entries=[]
 for j,lang in enumerate(['EN','FI','EN','FI']):
  spec,a=plant(lang,f['seed_base']+j);tag='literal_fullgate_'+str(j);write(G/'answers'/(tag+'.json'),a);entries.append((tag,spec,cap));null,cert=s959(spec['ct'],f['null_seed_base']+j);entries.append((tag+'_null',dict(host=d,ct=null),cap));write(G/'answers'/(tag+'_nullcert.json'),cert)
 entries.sort(key=lambda x:('_null'in x[0],x[0]));outs=wave(entries,'literal_fullgate','s3c1230_literal_prefilter_solver.py',reserve=3360,cutoff=CUTOFF-dt.timedelta(seconds=1860));dump('LITERAL_FULLGATE_SEAL1230',dict(utc=utc(),outputs={t:pin(G/'outputs'/(t+'.json'))for t in outs},sealed_before_answers=True));plants=[grade_literal(outs['literal_fullgate_'+str(j)],read(G/'answers'/('literal_fullgate_'+str(j)+'.json')),cap)for j in range(4)];nulls=[dict(status=outs['literal_fullgate_'+str(j)+'_null']['status'],seconds=outs['literal_fullgate_'+str(j)+'_null']['seconds'])for j in range(4)];passed=sum(x['success']for x in plants)>=3 and all(x['status']=='UNSAT'and x['seconds']<=1800 for x in nulls);dump('LITERAL_FULLGATE1230',dict(utc=utc(),status='PASS'if passed else'FAIL',plants=plants,nulls=nulls,cap=1800));checkpoint('literal full1800s gate sealed '+('PASS'if passed else'FAIL'))
 if not passed:return
 p=read(R/'PINS1230.json')['Eye'];dump('LITERAL_FULL_EYE_FREEZE1230',dict(utc=utc(),gate=pin(R/'LITERAL_FULLGATE1230.json'),Eye=p,cap=1800,solver=pin(ROOT/'scripts/s3c1230_literal_prefilter_solver.py'),rule='ExactlyoneactualEyeRcall,no retry; independentreencryptionandunchangedA27v3onSAT;stopfortextreview.'));checkpoint('literal one full1800s Eye R freeze');assert pin(ROOT/p['path'])==p;ct=read(ROOT/p['path'])['ct'];o=wave([('literal_full_Eye',dict(host=d,ct=ct),1800)],'literal_full_Eye','s3c1230_literal_prefilter_solver.py',cutoff=CUTOFF)['literal_full_Eye'];rec=dict(utc=utc(),status=o['status'],seconds=o['seconds'],cap=1800,readable=False)
 if o['status']=='SAT':
  assert physical(d,o['key'],o['sigma'],o['plaintext'])==ct;from s3c1230_readability import score
  rec.update(A27v3=score(o['plaintext']),stop_for_text_review=True)
 dump('LITERAL_FULL_EYE1230',rec);checkpoint('literal full1800s Eye R result')
if __name__=='__main__':freeze()if sys.argv[1]=='freeze'else run_full()
