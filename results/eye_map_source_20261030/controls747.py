from study747 import *
from analysis747 import *
import copy
def rejected(fn):
 try:fn()
 except (AssertionError,KeyError,ValueError):return True
 return False
def fixture_rows(counts,n=1024):
 # Independent arm masks with a frozen trial order; floor/map primitives are
 # internally valid even when the CM event is deliberately switched off.
 rows=[]
 for m in MAIN:
  for null in (False,True):
   count=counts[m+('_NULL' if null else '')]
   for t in range(n):
    yes=t<count
    # Rotate the two Context events to exercise both paired discordances.
    if m!='K0':yes=((t+(13 if m=='R_6_3' else 29))%n)<count
    lag=[0]*64;lag[4]=10;lag[8]=10;lag[16]=25 # inclusive45; early low/later high
    r=dict(trial=747080000+t,id=m+('_NULL' if null else ''),machine=m,s=0,realized_s=0,placement='PROPORTIONAL',variant='FULL',kind='GIBBS',stage='FIXTURE',control=null,book=dict(book='fixture',language='en' if t%2==0 else 'fi'),language='en' if t%2==0 else 'fi',source_hash='fixture',source_diagnostics=dict(letter_TV=0,order2_TV=0),redraws=0,lag=lag,opportunities=[36]*64,raw=[0]*63,component_sizes=[2]*41+[3]*17+[4]*35+[5]*18,doubles=0,Lmax=0,runs13=0,pair_returns=[32,13]+[0]*34,passages=18,extras=13,closures=69,noncommuting=119,triangle_agreements=25 if yes else 0,closure_status='AT_LEAST',triangle_failures=0)
    r=derive(r);r['share_E1W1']=32/45;r['share_E4E5']=0.;rows.append(r)
 return rows
def fixtures():
 base_state=dict(controls_pass=True,complete=True,construction_limited=False,instrument_pass=True,powered=True,logic_repairs=0,no_value_repairs=0,formatting_repairs=0)
 base_ledger=dict(controls_pass=True,complete=True,construction_limited=False,instrument_pass=True,powered=True,items={},repairs=load(P/'REPAIRS.json'))
 states={k:dict(base_ledger) for k in LABELS};states['FAILED_CONTROL']['controls_pass']=False;states['INCOMPLETE']['complete']=False;states['CONSTRUCTION_LIMITED']['construction_limited']=True;states['INSTRUMENT_WEAK']['instrument_pass']=False;states['UNPOWERED']['powered']=False
 cases={k:dict(K0=0,R_6_3=0,IRREG_R6_3=0,K0_NULL=0,R_6_3_NULL=0,IRREG_R6_3_NULL=0) for k in LABELS}
 cases['K0_FAVOURED'].update(K0=80)
 cases['CONTEXT_FAVOURED'].update(R_6_3=80)
 cases['NULL_REACHES'].update(K0=80,K0_NULL=80,R_6_3=80,R_6_3_NULL=80,IRREG_R6_3=80,IRREG_R6_3_NULL=80)
 cases['BOTH_REACH'].update(K0=80,R_6_3=80,IRREG_R6_3=80)
 # Positive counts too few for lower>=1% and identical rates, own null0:
 # only6 paired null discordances =>p=.015625, so NULL_REACHES would win.
 # MIXED uses12 equal original events and zero nulls: significant own-null,
 # lower bound<1%; Context masks are identical toK0 by overwriting below.
 cases['MIXED'].update(K0=12,R_6_3=12,IRREG_R6_3=12)
 dest=G/'serialized_fixtures';dest.mkdir(exist_ok=True);receipts=[]
 for name in LABELS:
  rows=fixture_rows(cases[name])
  if name in ('BOTH_REACH','MIXED','NULL_REACHES'):
   lookup={(r['trial'],r['control']):r['CM'] for r in rows if r['machine']=='K0'}
   for r in rows:
    r['triangle_agreements']=25 if lookup[r['trial'],r['control']] else 0;r.update(derive(r))
  path=dest/(name+'_ledger.json');save(path.name,states[name],dest)
  rowpath=dest/(name+'_rows.jsonl')
  with rowpath.open('w') as f:
   for r in rows:f.write(json.dumps(r)+'\n')
  z=report(list(stream(rowpath)),name,base=dest,ledger_path=path)
  assert z['label']==name,(name,z['label'],z['tests'])
  assert name in (dest/(name+'.md')).read_text()
  receipts.append(dict(expected=name,observed=z['label'],serialized=pin(rowpath),renderer=pin(dest/(name+'.md')),validator=z['validation']))
 save('FINALIZER_REHEARSAL.json',dict(status='PASS',frozen_order=LABELS,rows=receipts))
def consumers(rows):
 r=copy.deepcopy(rows[0]);assert coherent([r])['status']=='PASS';tests=[]
 bad=copy.deepcopy(r);bad['J']+=664;tests.append(dict(name='J_counts_singletons',caught=rejected(lambda:coherent([bad]))))
 boundary=fixture_rows(dict(K0=1,R_6_3=0,IRREG_R6_3=0,K0_NULL=0,R_6_3_NULL=0,IRREG_R6_3_NULL=0),16)[0]
 def wrong_exclusive_consumer(row):
  row=copy.deepcopy(row);row['C5']=bool(row['C5'] and 45<row['S2']<=95);row['CM']=bool(row['CM'] and row['C5']);return row
 tests.append(dict(name='S2_exclusive45',caught=rejected(lambda:coherent([wrong_exclusive_consumer(boundary)]))))
 one_sided=lambda rr:rr['C5'] and rr['R']>=327 and rr['J']>=100
 rr=fixture_rows(dict(K0=1,R_6_3=0,IRREG_R6_3=0,K0_NULL=0,R_6_3_NULL=0,IRREG_R6_3_NULL=0),16)[0]
 rr['component_sizes']=[4]*111;rr=derive(rr)
 def wrong_one_sided_consumer(row):
  row=copy.deepcopy(row);row['CM']=bool(one_sided(row));return row
 tests.append(dict(name='map_band_one_sided',caught=rejected(lambda:coherent([wrong_one_sided_consumer(rr)]))))
 bad=copy.deepcopy(r);bad['realized_s']=16;tests.append(dict(name='s_nominal_instead_realized',caught=rejected(lambda:coherent([bad]))))
 bad=copy.deepcopy(r);bad['id']=bad['id'].replace('K0','R_6_3');tests.append(dict(name='arm_swap_within_block',caught=rejected(lambda:coherent([bad]))))
 src=generate(747009000);pt=copy.deepcopy(src['pt']);a,b=MAP_EDGES[0];ia=max(i for i in range(9) if OFF[i]<=a);ib=max(i for i in range(9) if OFF[i]<=b);wrong=(ib+1)%9;t=b-OFF[ib]
 # Faulty tie consumer targets the next body, while failing to tie the real one.
 pt[wrong][t]=pt[ia][a-OFF[ia]];pt[ib][t]=(pt[ia][a-OFF[ia]]+1)%src['A']
 tests.append(dict(name='tie_wrong_body',caught=rejected(lambda:audit(pt,MAP_EDGES,[],0))))
 tests.append(dict(name='run_touches_map',caught=rejected(lambda:audit(src['pt'],MAP_EDGES,[dict(i=0,j=2,start=52,length=6)],6))))
 assert all(t['caught'] for t in tests);save('FAULTY_CONSUMERS.json',dict(status='PASS',actual_incorrect_consumers=tests))
def run_controls():
 clock('stage1_controls_before');fixtures()
 jobs=[]
 for kind,variant,prefix in [('GIBBS','NO_TIES','NO_TIES__'),('PUBLIC','NO_TIES','PUBLIC__'),('UNIFORM','NO_TIES','UNIFORM__'),('GIBBS','FULL','MAP__')]:
  jobs+=specs('controls',128,['K0'],base=747010000,variant=variant,kind=kind,prefix=prefix)
 #16 small physical/null references exercise every machine before new kills.
 jobs+=specs('controls',16,MACHINES,base=747020000,null_n=16,prefix='REF__')
 rows,meta=run('controls',jobs,1000);consumers(rows)
 by={a:[r for r in rows if r['id']==a] for a in dict.fromkeys(r['id'] for r in rows)}
 a=by['NO_TIES__K0'];b=by['PUBLIC__K0'];u=by['UNIFORM__K0']
 checks=dict(S2_difference=abs(statistics.median(r['S2'] for r in a)-statistics.median(r['S2'] for r in b)),E8_difference=abs(statistics.median(r['E8'] for r in a)-statistics.median(r['E8'] for r in b)))
 checks['pass']=checks['S2_difference']<=6 and checks['E8_difference']<=.05
 checks['uniform_language_failure']=statistics.median(r['source_diagnostics']['letter_TV'] for r in u)>.20 and statistics.median(r['source_diagnostics']['order2_TV'] for r in u)>.55
 # Letter-level goodness is explicitly descriptive; the specified machine
 # check is the verdict condition. Uniform failure threshold was set pre-run.
 targets={f"{h['i']}:{h['j']}:{h['start']}:{h['other_start']}:{h['length']}":h['id'] for h in I['passages']};det=[]
 for r in by['MAP__K0']:
  found=set(r['passage_ids']);det.append(dict(trial=r['trial'],R=r['R'],J=r['J'],M=r['M'],misses=[v for k,v in targets.items() if k not in found],extras=sorted(found-set(targets)),exact_T=(r['R'],r['J'],r['M'])==(363,111,252)))
 save('DETECTOR_CONTROL.json',dict(expected_T=[363,111,252],exact_T_blocks=sum(r['exact_T'] for r in det),n=len(det),rows=det,scope='Exact window misses include boundary extension/splitting; accidental detector edges can change T even when every planted equality holds. Non-stopping diagnostic.'))
 save('GENERATOR_CONTROL.json',dict(expected=dict(no_tie_K0_S2_difference_max=6,no_tie_K0_E8_difference_max=.05,uniform_median_letter_TV_min=.20,uniform_median_order2_TV_min=.55),observed=checks,summary={k:dict(S2=qs([r['S2'] for r in v]),E8=qs([r['E8'] for r in v]),divergence={f:qs([r['source_diagnostics'][f] for r in v]) for f in ('letter_TV','order2_TV')}) for k,v in by.items()}))
 descriptive(rows,'CONTROLS_TABLES');save('CONTROLS.json',dict(status='PASS' if checks['pass'] and checks['uniform_language_failure'] else 'GENERATOR_REPAIR_REQUIRED',generator=checks,physical=meta))
 clock('stage1_controls_checkpoint');return rows,checks
if __name__=='__main__':run_controls()
