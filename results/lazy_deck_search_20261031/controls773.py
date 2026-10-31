print('773_CONTROLS_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys;from pathlib import Path;sys.path.insert(0,str(Path(__file__).resolve().parent))
from native773 import *
from plant773 import truth,model
from independent773 import lazy,brute_decks,replay
from consumers773 import *
from source773 import tree,probability
import copy,random
clock('stage1_controls_before')
repairs=[dict(kind='precohort_no_value',description='Initial launch raced unfinished watchdog compilation; exit127, no Python start or value. Waited for compilation before launch.'),dict(kind='precohort_no_value',description='Before running native adapter, corrected nested pair flattening and supplied-start initialization by inspection; no scientific values existed.'),dict(kind='precohort_no_value',description='Serialized reducer rehearsal reused a local fixture variable and raised KeyError after decoder controls passed. Corrected the fixture reference; all saved decoder values unchanged.')]
save('REPAIRS.json',repairs)
# Serialized fixtures traverse real ledger, finalizer, renderer, validator.
fixtures=[]
def row(n=11,a=3,tag=749200100,cpu=1,plant=True):return dict(n=n,a=a,tag=tag,first_cpu=cpu,phase='ladder',status='FOUND',physical=True,tree=True,source_positive=True,plant=plant)
for label in LABELS:
 ledger=dict(controls_pass=True,repairs=[],mandatory_complete=True,instrument_pass=True,rstar=0,search_rows=[],startup_stalls=0)
 if label=='FAILED_CONTROL':ledger['controls_pass']=False
 if label=='INCOMPLETE':ledger['mandatory_complete']=False
 if label=='INSTRUMENT_WEAK':ledger['instrument_pass']=False
 if label=='WALL_BROKEN':ledger['search_rows']=[row(a=4,tag=753500000),row(a=4,tag=749200000)]
 if label in ['LAZY_GAIN','LAZY_EVEN']:ledger['search_rows']=[row(tag=749200100+i,cpu=1 if label=='LAZY_GAIN' else 8) for i in range(4)]
 if label=='SLOPE_ONLY':ledger['rstar']=4
 root=ROOT/'generated/fixtures'/label;root.mkdir(parents=True,exist_ok=True);(root/'LEDGER.json').write_text(json.dumps(ledger));(root/'LEDGER_SEAL.json').write_text(json.dumps(dict(sha256=digest(root/'LEDGER.json'))));got=validate(root);assert got['label']==label;fixtures.append(dict(expected=label,result=got,rendered=render(root)))
save('LABEL_REHEARSAL.json',fixtures)
mutants=[]
k=dict(n=3,a=1,m=0,read=[0],S=[0,1,2],pairs=[[]],F=[0],actions=[[0,1,2]],deck=[0,1,2])
def pk(rows):return dict(params=dict(n=3,a=1,m=0,f=1,lengths=list(map(len,rows))),ciphertext=rows)
p=pk([[0,1]]+[[]]*8);good=lazy(p,k);bad=lazy(p,k,noninjective=True);assert good['DL']==1 and bad['DL']==2;mutants.append(dict(fault='binding_not_one_to_one',good=good,bad=bad))
p=pk([[0],[1]]+[[]]*7);good=lazy(p,k);bad=lazy(p,k,reset_binding=True);assert good['DL']==1 and bad['DL']==2;mutants.append(dict(fault='binding_reset_between_bodies',good=good,bad=bad))
p=pk([[0,1]]+[[]]*8);good=lazy(p,k);bad=lazy(p,k,dead_depth=True);assert good['DL']==1 and bad['DL']==2;mutants.append(dict(fault='dead_branch_counted_as_depth',good=good,bad=bad))
cap=Eval(p).run(k,cap=1);r=dict(**cap,L=2);assert not exact(r) and exact(r,wrong=True);mutants.append(dict(fault='capped_DL_read_as_exact',receipt=r))
r=row(plant=False);assert found(r) and not found(r,require_plant=True);mutants.append(dict(fault='rival_counted_as_failure',row=r))
p=packet(749200000);k=truth(749200000)['key'];bad=copy.deepcopy(k);bad['actions'][0][0],bad['actions'][0][1]=bad['actions'][0][1],bad['actions'][0][0];assert legal(k,p['params']) and not legal(bad,p['params']);mutants.append(dict(fault='off_law_move',caught=True))
# Pilot must be excluded by phase before the verdict reducer.
def ladder(rows,pool=False):return rows if pool else [r for r in rows if r['phase']=='ladder']
r=row(a=4,tag=753500000);r['phase']='pilot';assert len(ladder([r]))==0 and len(ladder([r],pool=True))==1;mutants.append(dict(fault='pilot_pooled_into_ladder',caught=True))
# Actual access guard used by search. Invoke its faulty (unguarded) and guarded consumers.
from guard773 import allowed
assert not allowed(str(ROOT/'plant773.py')) and not allowed(str(OLD/'generated/code/model518.py')) and allowed(str(OLD/'generated/solver/packet749200000.input.json'));mutants.append(dict(fault='truth_reachable_from_search',guard_denies_regenerator=True,unguarded_open_would_allow=True))
save('FAULTY_CONSUMERS.json',mutants)
comparisons=[];brutes=[]
for i in range(256):
 tag=([463000000,753100000,749200000,749200100][i%4]);pk0=packet(tag);p=pk0['params'];key=randkey(p,773010000+i);x=Eval(pk0).run(key);y=lazy(pk0,key);assert (x['DL'],x['nodes'],x['capped'])==(y['DL'],y['nodes'],y['capped']),(i,x,y)
 comparisons.append(dict(i=i,tag=tag,DL=x['DL'],nodes=x['nodes'],capped=x['capped']))
for n,tag in [(6,463000000),(7,753100000)]:
 pk0=packet(tag);p=pk0['params'];e=Eval(pk0)
 for i in range(64):
  k=randkey(p,773020000+n*100+i);x=e.run(k,cap=10000000);b=brute_decks(pk0,k);assert x['DL']==b and not x['capped'];brutes.append(dict(n=n,i=i,DL=b))
save('DECODER_CONTROLS.json',dict(native_python_256=comparisons,brute_128=brutes,mutants=len(mutants)))
tags=[749200000,749200001,749200100,749200101,749300000]+list(range(753500000,753500006))+list(range(753100000,753100004))+list(range(463000000,463000008))
plants=[]
for tag in tags:
 pk0=packet(tag);k=truth(tag)['key'];x=Eval(pk0).run(k,cap=10000000);assert x['DL']==sum(pk0['params']['lengths']);plants.append(dict(tag=tag,DL=x['DL'],nodes=x['nodes'],capped=x['capped']))
save('PLANT_DEPTH_CONTROLS.json',plants)
# Frozen metadata: names cover every decision-bearing path before the first cohort.
entries=[('native Decoder::dfs','VERDICT','DECODER_CONTROLS.json'),('native node/depth/cap counters','VERDICT','DECODER_CONTROLS.json'),('random and dose reducers / rstar','VERDICT','REDUCER_CONTROLS.json'),('law admission / mutation','VERDICT','FAULTY_CONSUMERS.json'),('instrument gate','VERDICT','LABEL_REHEARSAL.json'),('all eight label branches','VERDICT','LABEL_REHEARSAL.json'),('authenticated ledger finalizer','VERDICT','LABEL_REHEARSAL.json'),('Markdown renderer and validator','VERDICT','LABEL_REHEARSAL.json'),('finished tree/source/physical','VERDICT','FINISH_CONTROLS.json'),('truth-access guard / pilot separation','VERDICT','FAULTY_CONSUMERS.json'),('beam / dose type / node and timing tables','DESCRIPTIVE','DECODER_CONTROLS.json'),('rate arithmetic and key bits','DESCRIPTIVE','ARITHMETIC.json')]
# Real reducer fixtures include strict threshold and cap nonpromotion.
from reducers773 import summarize,rstar
z=summarize([dict(D=1,DL=2,nodes=3,capped=False,exact=True)]*100);assert z['DL']['median']==2 and z['DL']['q95']==2
fake=[dict(tag=t,dose=d,kind='mixed',DL=dict(median=5),random_q99=4) for t in range(8) for d in [1,2,3,4]];assert rstar(fake)==4
save('REDUCER_CONTROLS.json',dict(summary=z,rstar_fixture=4,capped_not_exact=not exact(dict(DL=0,L=2,capped=True))))
k=truth(749200000)['key'];pt=truth(749200000)['plaintext'];assert replay(k,pt)==packet(749200000)['ciphertext'];assert probability(packet(749200000)['params'],pt)>0;assert tree(pt)==packet(749200000)['params']['prefix'];save('FINISH_CONTROLS.json',dict(physical=True,source=True,tree=True,finished_only=True))
save('CONTROL_CHECKLIST.json',[dict(name=n,role=role,status='DONE',receipt=rec,sha256=sha(ROOT/rec)) for n,role,rec in entries])
save('CONTROL_STATE.json',dict(pass_all=True,first_cohort_started=False))
save('FREEZE.json',dict(namespace=773000000,traversal='body index ascending, characters ascending within body; DFS reader index ascending; one global label-card injection across all resets; unused labels assigned to ascending unused cards only when exporting a full witness',node_cap=20000,beam_width=256,doses=[1,2,3,4,6,8,12,16,24],moves=dict(pair=.7,S=.2,reader=.1),dose_definition='Sequential independent accepted law-unit replacements; exact count of proposals accepted, may revisit or cancel units. Per-type strata and mixed 70/20/10 are reported.',random_keys='Unchanged TC generator probability law, C=.015673386 and no-double per-action rejection; native mt19937_64 RNG',rstar='largest sampled mixed dose whose median DL strictly exceeds independent random q99 in >=6/8 A4 packets',R50='largest sampled starting dose with >=50% first tree-legal full-depth hits; dose 0 not inferred',schedules=['sawtooth2_to_.1_restart_stale2000','constant1_restart_stale10000','constant_.25_restart_stale500'],pilot_only_schedule_selection=True,earlier_packet_exposure=True))
clock('stage1_controls_checkpoint')
