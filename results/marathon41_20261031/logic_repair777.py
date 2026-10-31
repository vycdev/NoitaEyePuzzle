print('777_LOGIC_REPAIR_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib,shutil
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from control777 import *
from validate777 import slow_recount
clock('logic_repair1_before');native();ret=G/'retired_epoch1';ret.mkdir(exist_ok=False);(ret/'receipts').mkdir();arch=[]
for folder in ['pilot','main']:
 p=G/folder;files=[dict(name=str(f.relative_to(p)),bytes=f.stat().st_size,sha256=sha(f))for f in sorted(p.rglob('*'))if f.is_file()];arch.append(dict(stage=folder,files=files));p.rename(ret/folder)
names=['FIRST_STAGE5_BLOCK.json','PRE_STAGE5_SEAL.json','PRE_STAGE5_CHECKPOINT.json','FINALIZER_REHEARSAL.json','CONTROL_CHECKLIST.json','CONTROL_LEDGER.json','CONTROL_LEDGER.sha256','STAGE5_CHECKPOINT.json','MAIN_ALLOCATION.json','INSTRUMENT.json','POWER_3072.json','POWER_BOUNDARIES.json','PILOT_TABLES.json','PILOT_TABLES.md','PILOT_TIMING.json','PILOT_DROPS.json','PILOT_KILLS.json','MAIN_DROPS.json','PRE_MAIN_SEAL.json','SOURCE_ORDER_BOOKKEEPING.json','SOURCE_ORDER_REPLAY.json']
for name in names:
 if(D/name).exists():shutil.copy2(D/name,ret/'receipts'/name)
for p in G.glob('*.log'):shutil.copy2(p,ret/(p.name+'.preserved'))
r=read(D/'REPAIRS.json');r['logic_repairs']+=1;r['events'].append(dict(kind='post_stage5_logic',number=r['logic_repairs'],description='Checklist marked independent slow-detector validator DONE using a serialized-output fixture receipt before the detector adapter was exercised. Retire all epoch1 pilot and partial main from decisions; execute real physical/slow/empty validator controls before a fresh256 pilot and3072 main. Models, menu, text, keys/null laws, gates, planning points and budgets unchanged. No endpoint/outcome census was read before retiring the partial main.',fresh_pilot_base=777400000,fresh_main_base=777500000,retired_main_last_checkpoint=1600,retired_credit=0));save('REPAIRS.json',r);st=state();st.update(controls_done=False,complete=False,instrument=None,powered=False,killed=False,stage5_started=False,logic_repairs=r['logic_repairs']);seal(st)
save('LOGIC_REPAIR1_RETIREMENT.json',dict(passed=True,retired=arch,pilot_complete_but_uncredited=True,main_partial_uncredited=True,retired_main_accepted_checkpoint=1600,stop='Own shell signal denied by sandbox; launcher interrupted via its own stdin control. Python exited at its next output checkpoint after pipe closure; exact own rows-file lsof showed no open writer before retirement. No unrelated process inspected/intervened.',old_campaign_sha256=sha(D/'campaign777_before_logic_repair.py'),new_campaign_sha256=sha(D/'campaign777.py'),models_unchanged=True,fresh_redraws_required=True))
# The real independent validation adapter, on16 balanced frozen menu blocks per law.
lib=C.CDLL(str(G/'slow777.dylib'));lib.slow769.argtypes=[C.c_void_p,C.c_void_p,C.c_int];by={(x['trial'],x['id']):x for x in rows(G/'menu/rows.jsonl')};done=collections.Counter();records=[];chars=0
for q in rows(G/'menu/packets.jsonl'):
 if done[q['id'],q['language']]>=8:continue
 done[q['id'],q['language']]+=1;z=slow_recount(q,lib);old=by[q['trial'],q['id']]
 for k,v in z.items():assert v==old[k],(q['trial'],q['id'],k)
 for p,c in zip(q['pt'],q['S']):chars+=B.Q759.independent_physical(q['key'],p,c)
 records.append(dict(trial=q['trial'],id=q['id'],language=q['language'],object_hash=digest(q),slow=z))
assert len(records)==48 and set(done.values())=={8};save('PRE_COHORT_VALIDATOR_CONTROL.json',dict(passed=True,before_fresh_stage5=True,blocks=48,balanced16_per_law=True,physical_characters=chars,records=records,real_independent_slow_detector=True,real_independent_physical_decoder=True))
rehearse();real=state();empty=G/'pre_epoch2_empty';empty.mkdir();labels=[]
for item in read(D/'FINALIZER_REHEARSAL.json')['fixtures']:
 rr=read(G/'fixtures'/(item['label']+'.json'));assert dict(collections.Counter(x['id']for x in rr))==item['input_counts'];seal(item['state']);z=tables(rr,item['input_counts'],'fixture');assert digest(z)==item['table_hash'];assert finalizer(z,'A')==item['label'];save(item['label']+'.json',z,empty);labels.append(item['label'])
seal(real);save('PRE_COHORT_EMPTY_VALIDATION.json',dict(passed=True,before_fresh_stage5=True,labels=labels,input_counts_asserted_first=True))
ck=read(D/'CONTROL_CHECKLIST.json')
for c in ck['controls']:
 if c['name']in ['validator.physical','validator.slow']:c['receipt']='PRE_COHORT_VALIDATOR_CONTROL.json'
 if c['name']=='validator.empty_rebuild':c['receipt']='PRE_COHORT_EMPTY_VALIDATION.json'
 c['status']='DONE'
save('CONTROL_CHECKLIST.json',ck);st=state();st['controls_done']=True;seal(st)
pr=read(D/'PROTOCOL.json');pr['epoch2']=dict(reason='logic repair of prospective validator control record; epoch1 has0 decision credit',pilot_base=777400000,main_base=777500000);save('PROTOCOL.json',pr);save('EPOCH2_PRE_STAGE5_SEAL.json',dict(code={p.name:sha(p)for p in D.iterdir()if p.suffix in['.py','.cpp','.cjs']},ledger=sha(D/'CONTROL_LEDGER.json'),checklist=sha(D/'CONTROL_CHECKLIST.json'),repair=sha(D/'LOGIC_REPAIR1_RETIREMENT.json'),before_first_fresh_stage5=True));checkpoint('logic_repair1',passed=True,fresh_redraws=True,retired_credit=0)
