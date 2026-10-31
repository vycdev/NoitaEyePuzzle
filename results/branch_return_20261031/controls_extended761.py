print('EXTENDED_CONTROLS761',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from tables761 import *
clock('extended_controls_before')
rows=[]
for t in range(80):
 h='gatefixture'+str(t)
 for a in ARMS+['FRAME_PRODUCT_c32']:
  v=[(4+t%5 if a=='K0'else 1+t%2),2,2,3,4];v=[8,8,8,8,4]if a=='FRAME_PRODUCT_c32'else v
  if a=='K0_BRANCH':v=[0,1,1,3,4]
  x=sum(v[:4]);row=dict(trial=761007000+t,arm=a,V=v,Z=v[4],X=x,tie_X=1,unequal_X=x-1,raw_V=v,raw_X=x,raw_Z=v[4],tie_V=[0,0,0,1,0],language='en'if t%2==0 else'fi',source_hash=h,fold=int(objsha(['split761',h]),16)%2,E=6.2,E_Z=11,collision=.012)
  rows.append(row)
rs=[r for r in rows if r['arm']!='FRAME_PRODUCT_c32'];fr=[r for r in rows if r['arm']=='FRAME_PRODUCT_c32'];summary,ins,models,power=stage3_tables(rs,fr);assert ins['pass']and power['pass_'];place=eye_placement(rs,models,dict(X=18,Z=7,cross=[0,3,4,11,7]));assert place['above_all']
# Real finalizer/renderer/validator across the complete frozen arm order.
base=G/'serialized_complete_controls';base.mkdir(exist_ok=True);fixture=[next(r for r in rs if r['arm']==a)for a in ARMS];assert [r['arm']for r in fixture]==ARMS;save('rows.json',fixture,base)
proof=[]
for label in LABELS:
 s=load(P/'CONTROL_LEDGER.json');s.update(controls_pass=label!='FAILED_CONTROL',complete=label!='INCOMPLETE',instrument_pass=label!='INSTRUMENT_WEAK',power_pass=label!='STATISTIC_WEAK');save('CONTROL_LEDGER.json',s,base);seal_ledger(base=base)
 pp=copy.deepcopy(place);pp.update(above_all=label=='CROSS_ABOVE_ALL',log2_LR=3 if label=='CROSS_K0'else -3 if label=='CROSS_CONTEXT'else 0);save('placement.json',pp,base);z=finalizer(load(base/'rows.json'),load(base/'placement.json'),base);assert z['label']==label and render(z).startswith(label+'\n');proof.append(dict(label=label,status='PASS'))
# Bounds and repair counters must come from the disk ledger; tampering is rejected.
s=load(base/'CONTROL_LEDGER.json');s['controls_pass']=False;save('CONTROL_LEDGER.json',s,base)
try:finalizer(fixture,place,base);raise RuntimeError('unsealed state escaped')
except AssertionError:pass
# Read canonical map classes to prove the imported historical edge list is exactly the allowed receipt's closure.
m=load(ROOT/'results/repeat_map_20261029/EYE_REPEAT_MAP.json');classes=m['passage_only']['classes'];u=V.graph(V.C.ES);expected={frozenset(OFF[x['body']]+x['position']for x in c)for c in classes};got={frozenset(g)for g in u.groups()if len(g)>1};assert got==expected
save('EXTENDED_CONSUMERS.json',dict(status='PASS',instrument_fixture=ins,power_fixture=power,complete_finalizer_labels=proof,complete_row_order=ARMS,unsealed_ledger_rejected=True,allowed_map_classes_match_imported_edge_closure=True,empty_directory_table_rebuild_fixture=objsha(summary),unrun_never_zero=True))
ready=load(P/'CONTROL_READY_SEAL.json');ready['extended_controls_sha256']=sha(P/'EXTENDED_CONSUMERS.json');ready['ready_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();save('CONTROL_READY_SEAL.json',ready)
clock('extended_controls_checkpoint')
