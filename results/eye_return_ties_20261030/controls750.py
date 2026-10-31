from study750 import *
from analysis750 import *
from geometry750 import *
import copy

def rejected(fn):
 try:fn()
 except (AssertionError,KeyError,ValueError):return True
 return False

def fixture_rows(counts,n=1024):
 rows=[]
 for m in MAIN:
  for null in (False,True):
   for t in range(n):
    yes=t<counts.get(m+('_NULL' if null else ''),0);lag=[0]*64;lag[4]=10;lag[8]=10;lag[16]=25
    r=dict(trial=750080000+t,id=m+('_NULL' if null else ''),machine=m,s=0,realized_s=0,placement='SITES',variant='FULL',kind='GIBBS',stage='FIXTURE',control=null,book=dict(book='fixture',language='en' if t%2==0 else 'fi'),language='en' if t%2==0 else 'fi',source_hash='fixture',source_diagnostics=dict(letter_TV=0,order2_TV=0),redraws=0,lag=lag,opportunities=[36]*64,raw=[0]*63,component_sizes=[2]*41+[3]*17+[4]*35+[5]*18,doubles=0,Lmax=0,runs13=0,pair_returns=[32,13]+[0]*34,passages=18,extras=13,closures=69,noncommuting=119,triangle_agreements=25 if yes else 0,closure_status='AT_LEAST',triangle_failures=0)
    r=derive(r);r['share_E1W1']=32/45;r['share_E4E5']=0.;rows.append(r)
 return rows

def fixtures():
 dest=G/'serialized_fixtures';dest.mkdir(exist_ok=True);receipts=[]
 base=dict(controls_pass=True,complete=True,construction_limited=False,instrument_pass=True,powered=True,items={},repairs=load(P/'REPAIRS.json'))
 cases={k:{} for k in LABELS};cases['K0_FAVOURED']={'K0':80};cases['CONTEXT_FAVOURED']={'R_6_3':80};cases['NULL_REACHES']={m+s:80 for m in MAIN for s in ('','_NULL')};cases['BOTH_REACH']={m:80 for m in MAIN};cases['MIXED']={m:12 for m in MAIN}
 save('FINALIZER_EXPECTED.json',dict(order=LABELS,cases=cases,row_order=[m+s for m in MAIN for s in ('','_NULL')],fixtures_n=1024))
 for name in LABELS:
  ledger=copy.deepcopy(base)
  if name=='FAILED_CONTROL':ledger['controls_pass']=False
  if name=='INCOMPLETE':ledger['complete']=False
  if name=='CONSTRUCTION_LIMITED':ledger['construction_limited']=True
  if name=='INSTRUMENT_WEAK':ledger['instrument_pass']=False
  if name=='UNPOWERED':ledger['powered']=False
  path=dest/(name+'_ledger.json');save(path.name,ledger,dest);rowpath=dest/(name+'_rows.jsonl')
  with rowpath.open('w') as f:
   for r in fixture_rows(cases[name]):f.write(json.dumps(r)+'\n')
  rr=list(stream(rowpath));expected=[(r['trial'],r['id']) for r in rr];z=report(rr,name,expected,base=dest,ledger_path=path);assert z['label']==name,(name,z['label']);assert name in (dest/(name+'.md')).read_text()
  receipts.append(dict(expected=name,observed=z['label'],serialized=pin(rowpath),renderer=pin(dest/(name+'.md')),validator=z['validation']))
 save('FINALIZER_REHEARSAL.json',dict(status='PASS',order=LABELS,rows=receipts))

def faulty_consumers(rows):
 tests=[];r=copy.deepcopy(rows[0])
 def check(name,fn):tests.append(dict(name=name,caught=rejected(fn)))
 boundary=fixture_rows({'K0':1},16)[0]
 def exclusive45():
  z=copy.deepcopy(boundary);z['CM']=z['C5']=bool(45<z['S2']<=95);coherent([z])
 check('S2_band_exclusive45',exclusive45)
 def onesided():
  z=copy.deepcopy(boundary);z['component_sizes']=[4]*111;z=derive(z);z['CM']=z['C5'] and z['R']>=327 and z['J']>=100;coherent([z])
 check('map_band_one_sided',onesided)
 def nominal():
  z=copy.deepcopy(r);z['realized_s']=1;coherent([z])
 check('nominal_instead_realized',nominal)
 def swapped():
  z=copy.deepcopy(r);z['id']=z['id'].replace('K0','R_6_3');coherent([z])
 check('arm_swapped_within_block',swapped)
 p=next(p for p in stream(G/'control_replay/packets.jsonl'));b=generate(p['trial'],0);h=b['sites'][0];i,j,t=h
 def wrongclock():
  z=copy.deepcopy(b['pt']);z[j][t]=(z[i][t]+1)%b['A'];z[j][t+1]=z[i][t];assert audit(z,getplan(0))
 check('tie_applied_wrong_clock',wrongclock)
 def conflictkept():assert not conflicts(union([(0,1,fork(0,1))]))
 check('conflict_tie_kept',conflictkept)
 def run24():
  z=copy.deepcopy(b['pt']);z[1][30:54]=z[0][30:54];plan=copy.deepcopy(getplan(0));plan['sites']=[[0,1,t] for t in range(30,54)];assert audit(z,plan)
 check('run_reaches24',run24)
 from slow747 import slow_lags
 def wrongfork():
  # Actual faulty consumer uses body0/1 fork24 for every pair.
  out=[0]*64
  for i,j in PAIRS:
   for k in range(1,65):
    if 24+k<min(L[i],L[j]):out[k-1]+=p['S'][i][24+k]==p['S'][j][24+k]
  assert out==slow_lags(p['S'])[0]
 check('lag_from_wrong_fork',wrongfork)
 def untied():assert transfer(p['S'],[(i,j,t) for i,j in PAIRS for t in range(fork(i,j)+1,min(fork(i,j)+65,L[i],L[j]))])==transfer(p['S'],getplan(0)['sites'])
 check('transfer_counted_on_untied_sites',untied)
 assert all(x['caught'] for x in tests),tests
 save('FAULTY_CONSUMERS.json',dict(status='PASS',real_wrong_code=tests))

def main():
 clock('stage1_controls_before')
 save('CONTROL_EXPECTED.json',dict(R0_source_exact_hashes=8,K0_R0_S2_difference_max=6,K0_R0_E8_difference_max=.05,site_bins=[4,11,17,34,17],base_surviving=83,tied_sites_equal=True,no24=True,machine_pins_equal=True,transfer_toy=[[1,1],[0,0],[0,0],[0,0],[0,0]],exclusive45_rejected=True,all_labels=LABELS))
 fixtures()
 oldjobs=[q for q in stream(OLD/'generated/screen/sources.jsonl') if q['source']['s']==0 and q['source']['placement']=='PROPORTIONAL']
 assert len(oldjobs)==64
 hashchecks=[]
 for q in oldjobs[:8]:
  b=generate(q['trial']);old=q['source'];original=S.generate(q['trial']);assert b['pt']==old['pt'] and b['source_hash']==old['source_hash'];hashchecks.append(dict(trial=q['trial'],hash=b['source_hash'],full_original_object_hash=objsha(original),expected=objsha(old)));assert hashchecks[-1]['full_original_object_hash']==hashchecks[-1]['expected']
 save('R0_SOURCE_IDENTITY.json',dict(status='PASS',rows=hashchecks))
 jobs=[dict(trial=q['trial'],stage='control_replay',w='R0',placement='SITES',machines=['K0'],null=False,cell_prefix='REPLAY__') for q in oldjobs]
 rows,meta=run('control_replay',jobs,600)
 oldrows=[r for r in stream(OLD/'generated/screen/rows.jsonl') if r['s']==0 and r['placement']=='PROPORTIONAL' and r['machine']=='K0'];oldby={r['trial']:r for r in oldrows}
 for r in rows:
  old=oldby[r['trial']]
  for f in ('S2','E8','R','J','M',*FLOORS):assert r[f]==old[f],(f,r['trial'])
 k0=dict(S2_difference=abs(statistics.median(r['S2'] for r in rows)-statistics.median(r['S2'] for r in oldrows)),E8_difference=abs(statistics.median(r['E8'] for r in rows)-statistics.median(r['E8'] for r in oldrows)))
 # Direct expected-value transfer: only postfork lag1 E1/W1 is tied and equal.
 toy=[[1000+i*200+t for t in range(n)] for i,n in enumerate(L)];toy[1][25]=toy[0][25];assert transfer(toy,[[0,1,25]])['all']==[[1,1],[0,0],[0,0],[0,0],[0,0]]
 faulty_consumers(rows)
 # Every new placement and machine physically replayed before screen.
 jobs=[]
 for plan in PLANS:
  jobs+=specs('placement_controls',2,MACHINES,plan['w'],plan['placement'],base=750001000,null_n=2,prefix=str(plan['placement'])+'_'+str(plan['w'])+'__')
 refs,refmeta=run('placement_controls',jobs,700)
 for q in stream(G/'placement_controls/sources.jsonl'):assert audit(q['source']['pt'],getplan(q['w'],q['placement']))
 files=[OLD/n for n in ('worker747.cjs','machine740.cjs','machines701.cjs','machines739.cjs','gibbs747.cpp','MACHINE_IDENTITY.json','PINNED735.json')]
 save('MACHINE_IDENTITY.json',dict(status='PASS',unchanged_imports=[pin(p) for p in files],source_native=pin(OLD/'generated/gibbs747.dylib'),required=MAIN,report_only=MACHINES[3:]))
 save('CONTROLS.json',dict(status='PASS',K0_R0=k0,exact_old_counter_rows=len(rows),R0_hashes=8,placement_packets=len(refs),physical=refmeta,source_control=meta,all_placements_and_six_machines=True))
 clock('stage1_controls_checkpoint')
if __name__=='__main__':main()
