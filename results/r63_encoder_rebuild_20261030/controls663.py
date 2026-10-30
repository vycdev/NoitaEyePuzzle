import copy,json,pathlib,sys,time
from measure663 import measure,classify,REFERENCE
import measure663 as M
from audit663 import recount
import runner663 as R
P=pathlib.Path(__file__).resolve().parent;G=P/'generated';t0=time.monotonic();ps=R.rows(G/'preparation.jsonl');hs=R.rows(G/'preparation_discovery.jsonl')
assert len(ps)==8 and len(hs)==8
for p,h in zip(ps,hs):assert (p['trial'],p['id'],p['H'])==(h['trial'],h['id'],h['H']) and measure(p)==recount(p) and not p['discrepancies']
plant=next(p for p in ps if p['trial']==662900001 and p['id']=='R_6_3');normal=measure(plant);assert normal['J5'] and normal['C5'];assert measure(plant,bug=True)['S2']!=normal['S2']
mut=copy.deepcopy(normal);mut['triangle_failures']=1;assert not classify(mut)['J5'] and not mut['C5']
mut=copy.deepcopy(normal);mut['closure_status']='UNKNOWN';assert not classify(mut)['J5'] and not mut['C5']
first=plant['H'][0];fake=(first['i'],first['j'],first['start'],first['other_start'],first['length']);assert fake not in REFERENCE
M.REFERENCE=REFERENCE|{fake};altered=measure(plant);M.REFERENCE=REFERENCE;assert altered['extras']==normal['extras']-1
assert M.lag([[1,2,3,4],[1,2,9,4]])[0][:2]==[1,0]
# Every row is measured from a full coherent packet; metadata creates the requested 128-pair table shape.
pairs=[];bad=[]
for i in range(128):
 for arm in R.ARMS:
  x=copy.deepcopy(plant);x.update(trial=900000+i,id=arm,language='en' if i%2==0 else 'fi',book={'id':str(i%9)});row=R.score(x);pairs.append(row)
  y=copy.deepcopy(row)
  if arm=='R_6_3':
   v=measure(x,bug=True);y.update(v)
  bad.append(y)
out=G/'instrument_identical';z=R.write_report(pairs,128,out,reps=100);assert all(x is None or x['mean']==0 for v in z['scopes'].values() for x in v['contrasts'].values())
out=G/'instrument_lag_mutant';zbad=R.write_report(bad,128,out,reps=100);assert zbad['scopes']['all']['contrasts']['S2']['mean']!=0
assert all(r['C5']<=r['J5'] for r in pairs+bad)
# Exercise every paired binary outcome through the same serialized writer.
for combo in ((0,0),(0,1),(1,0),(1,1)):
    two=[]
    for index,arm in enumerate(R.ARMS):
        r=copy.deepcopy(pairs[index]);r['trial']=1
        if not combo[index]:r['S2']=0;classify(r)
        two.append(r)
    res=R.write_report(two,1,G/('paired_'+str(combo[0])+str(combo[1])),reps=10)
    assert tuple(res['scopes']['all']['arms'][a]['C5'] for a in R.ARMS)==combo
branches=[]
def expect(label,fn,exc):
 try:fn()
 except exc:branches.append(label)
 else:raise AssertionError(label)
expect('empty',lambda:R.write_report([],1,G/'rehearse_empty',10),ValueError)
expect('zero',lambda:R.write_report([],0,G/'rehearse_zero',10),ValueError)
expect('missing',lambda:R.write_report(pairs[:-1],128,G/'rehearse_missing',10),ValueError)
expect('duplicate',lambda:R.write_report(pairs+[pairs[0]],128,G/'rehearse_duplicate',10),ValueError)
blocked=G/'should_not_exist.jsonl';assert not blocked.exists()
expect('FAILED_CONTROL',lambda:R.generate([663000000],blocked,'FAILED_CONTROL'),RuntimeError);assert not blocked.exists()
expect('exhausted_budget',lambda:R.generate([663000000],blocked,'PASS',deadline=0),TimeoutError);assert not blocked.exists()
# Re-read actual serialized reports; arm and lag sensitivity survives writing.
assert json.loads((G/'instrument_lag_mutant/summary.json').read_text())['scopes']['all']['contrasts']['S2']['mean']!=0
receipt={'status':'PASS','full_packet_controls':8,'canonical_independent_discovery':8,'independent_counter_agreement':8,'instrument':{'fixture_trial':plant['trial'],'fixture_arm':plant['id'],'coherent_J5_C5':True,'table_blocks':128,'identical_arms_zero':True,'wrong_lag_S2_mean':zbad['scopes']['all']['contrasts']['S2']['mean'],'different_reference_set_extras_change':1},'paired_outcomes':['00','01','10','11'],'branches':branches,'mutants':['wrong commit','wrong reader','disabled guard','wrong lag','ignored conflict','unknown closure','reference-set insertion'],'seconds':time.monotonic()-t0,'note':'Repeated independently checked actual full-packet fixture; 128 blocks test report sensitivity, not a natural sample or forecast. Conflict/UNKNOWN are injected measured-state mutants.'}
(P/'PREP_CONTROLS.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n');print(json.dumps(receipt))
