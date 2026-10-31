print('780_STAGE0_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib,json,hashlib
D=pathlib.Path(__file__).resolve().parent;ROOT=D.parents[1];sys.path.insert(0,str(D))
dirs={'map_corner_redteam_20261031':['run759.py','source759.py','stages759.py','decision759.py','validate759.py','keys759.cjs','core759.cpp'],'clean_class_corner_20261031':['base766.py','cohort766.py','reduce766.py'],'floor_multiplicity_20261031':['common770.py','reduce770.py','walk770.cpp'],'delay_window_text_20261031':['base772.py','source772.py','reduce772.py'],'fair_back_text_20261031':['base775.py','reduce775.py'],'marathon41_20261031':['common777.py','fair777.py','laws777.py','keys777.cjs','physical_fast777.cpp','FAST_VALIDATOR_EQUIVALENCE.json','CATALOG.json','THEORY.md','LEGALITY.json','SIGNATURE_AUDIT_CORRECTION.json'],'key_selected_return_20261031':['boot754.py'],'solver_portfolio_eye_20261031':['watch765.cpp']}
pins={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()for dr,names in dirs.items()for n in names for p in [ROOT/'results'/dr/n]}
(D/'INPUT_PINS.json').write_text(json.dumps(dict(before_import=True,files=pins),sort_keys=True,indent=2)+'\n')
from runtime780 import *
clock('stage0_before');native();save('START.json',dict(start_utc=START.isoformat(),deadline_utc=(START+datetime.timedelta(hours=4)).isoformat(),reserve_seconds=1500,namespace_min=780000000,synthetic_only=True,raw_Eye_read=False,own_paths=[str(D),'notes/SLIP_TWIN_TEXT_20261031.md','notes/pending/step780_IDEAS_ROWS.md']))
placements=read(ROOT/'results/gap_parity_signature_20261030/EYE_PLACEMENTS_710.json')['710/K0/all/all'];save('EYE_GAP_DEFINITION.json',dict(raw=placements['raw']['Omega_2_64']['Eye'],dedup=placements['dedup']['Omega_2_64']['Eye'],used_total=564,reason='564 counts raw within-body equal pairs;552 deduplicates shared-prefix duplicate events. Both receipt values are correct for different statistics; raw is the task comparison.',Omega_short=60/132))
save('SLIP_GEOMETRY.json',SLIP);print('SLIP',canon(SLIP),flush=True)
chosen=[]
for q in rows(SAVED/'packets.jsonl'):
 if q['id']=='TWIN_ARC20':chosen.append((q['trial'],q['index']))
 if len(chosen)==8:break
ts={t for t,i in chosen};kk=keys780([dict(trial=t,index=i,A=len(S.book_for(i)['alphabet']))for t,i in chosen],G/'replay777_keys');cache={};receipts=[]
for q in rows(SAVED/'packets.jsonl'):
 t=q['trial'];a=q['id']
 if t not in ts or a not in ['TWIN_ARC20','K0_W1']:continue
 kind='BACK3'if a=='TWIN_ARC20'else'W1';key=t,kind
 if key not in cache:
  if kind=='BACK3':s,why=FA.source(t,q['index'],3);assert why is None
  else:s=B.make_source(t,q['index'],kind)
  cache[key]=s
 s=cache[key];k=LAW.make_key(a,kk[t]['keys']['R_6_3'],t)if a=='TWIN_ARC20'else kk[t]['keys']['K0'];new=B.packet(s,k,a,'main');new.update(settling=s.get('settling',0),back=0)
 if a=='TWIN_ARC20':new['fair_plan_hash']=s['fair_plan_hash']
 assert digest(new)==digest(q),(t,a,digest(new),digest(q));receipts.append(dict(trial=t,id=a,object_hash=digest(q)))
 if len(receipts)==16:break
assert len(receipts)==16
save('STAGE0_REPLAY.json',dict(passed=True,trials=8,objects=receipts,balanced=True,old_code_unedited=True))
seal(dict(controls_done=False,failed_control=False,complete=True,instrument=True,powered=False,logic_repairs=0,no_value_repairs=0,formatting_repairs=0,source_failed={},built={'TW_SB3L':True,'TWS_SB3L':True},source_drop_fraction={},no_value_drop_fraction={},cohort_started=False))
save('REPAIRS.json',dict(logic_repairs=0,no_value_repairs=0,formatting_repairs=0,events=[]))
assert all(sha(ROOT/p)==h for p,h in pins.items());checkpoint('stage0',passed=True,replayed=16,used_raw_gap_total=564,slip_q=Q)
