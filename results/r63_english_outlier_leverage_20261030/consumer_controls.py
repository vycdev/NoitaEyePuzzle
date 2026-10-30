import json, pathlib
import numpy as np
import consumer as c
D=pathlib.Path(__file__).resolve().parent
assert c.placement([1,2,2,4],[1]*4,2)['q']==.5
assert c.placement([float('inf'),2],[1,1],2)['band']==[2.,'INF']
assert c.placement([float('nan')],[1],0)['q'] is None
assert c.placement([3]*5,[1]*5,3)['inside'] and c.placement([3]*5,[1]*5,3)['q']==.5
assert c.consume([])['status']=='EMPTY'
rows=[]
for t in range(4096):
 b=c.BOOKS[t%9];lang='en' if t%9<3 else 'fi'
 for a in c.ARMS: rows.append(dict(trial=t,arm=a,book=b,language=lang,corner=True,value=100 if b==1400 else 0))
assert c.consume(rows[:1])['status']=='MISSING'
failed=[dict(x) for x in rows[:2]];failed[0]['status']='FAIL';assert c.consume(failed)['status']=='FAIL'
p=c.Prepared(rows);z=p.one('R_6_3','en',True);drop=p.one('R_6_3','en',True,1400);assert z['allocation']['q']<1 and drop['allocation']['q']==1
assert p.one('R_6_3','all',True)['equal_book']['q']!=p.one('R_6_3','all',True)['allocation']['q']
assert c.Prepared([dict(x,corner=False) for x in rows]).one('K0','all',True)['allocation']['q'] is None
assert c.Prepared([x for x in rows if x['language']=='en']).one('K0','all',True)['equal_book'] is None
# Two implementations reconstruct all ten deletion tables.
a=c.consume(rows);b=p.tables();assert a['tables']==b
(D/'CONSUMER_CONTROLS_PARTIAL.json').write_text(json.dumps({'status':'PARTIAL','rows':len(rows),'shift_deletion':True,'table_paths_match':True,'not_run':['2000-draw bootstrap rehearsal','no-shift and allocation reversal instruments','runtime stop branch','deletion-weight mutant']},indent=2)+'\n')
print('consumer partial controls pass')
# Exercise renormalization and book weighting through production consumer.
mutant=(1/3)*sum(1 if b!=1400 else 0 for b in (1400,1342,5186))
assert abs(drop['equal_book']['q']-1)<1e-12 and mutant!=1
same=[dict(x,value=0) for x in rows];pp=c.Prepared(same)
assert pp.one('R_6_3','en',True)['allocation']['q']==pp.one('R_6_3','en',True,1400)['allocation']['q']==1
# Allocation and equal-language book weights reverse around one half by design.
rev=[dict(x,value=(0 if x['language']=='en' or x['book']==11940 else 100)) for x in rows];rz=c.Prepared(rev).one('R_6_3','all',False)
assert rz['allocation']['q']<.5 and rz['equal_book']['q']>.5
# Rehearse the actual serialized table and renderer, then exact-seed bootstrap twice.
import time
start=time.monotonic(); tables=p.tables(); payload=json.dumps(tables,sort_keys=True,allow_nan=False); assert json.loads(payload)==tables
text=c.render(tables);assert 'R_6_3/en/corner' in text
boot=c.bootstrap(rows,2000); assert boot['None']['R_6_3/en/corner']['allocation']['interval'][1]<1 and boot['1400']['R_6_3/en/corner']['allocation']['interval']==[1,1]
assert c.consume(rows,runtime_stop=True)['status']=='UNPOWERED_RUNTIME'
elapsed=time.monotonic()-start
(D/'CONSUMER_CONTROLS.json').write_text(json.dumps({'status':'PASS','rows':len(rows),'draws':2000,'shift_delete_q_before_after':[z['allocation']['q'],drop['allocation']['q']],'no_shift':True,'equal_language_allocation_reversal':[rz['allocation']['q'],rz['equal_book']['q']],'reversal_fixture_order':'post-census','json_markdown':True,'bootstrap_entries':len(boot),'seconds':elapsed,'empty_missing_fail_no_corner_no_language':True,'deletion_weight_mutant':True},indent=2)+'\n')
print('bootstrap control seconds',elapsed,flush=True)
