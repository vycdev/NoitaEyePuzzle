print('777_STAGE0_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib,json,hashlib,datetime
D=pathlib.Path(__file__).resolve().parent;ROOT=D.parents[1];sys.path.insert(0,str(D))
paths=['results/map_corner_redteam_20261031/'+n for n in ['run759.py','source759.py','stages759.py','decision759.py','validate759.py','keys759.cjs','core759.cpp']]
paths+=['results/clean_class_corner_20261031/'+n for n in ['base766.py','cohort766.py','reduce766.py']]
paths+=['results/delay_window_text_20261031/'+n for n in ['base772.py','source772.py','reduce772.py']]
paths+=['results/floor_multiplicity_20261031/'+n for n in ['common770.py','reduce770.py','walk770.cpp']]
pins={n:hashlib.sha256((ROOT/n).read_bytes()).hexdigest()for n in paths}
(D/'INPUT_PINS.json').write_text(json.dumps(dict(before_import=True,files=pins),sort_keys=True,indent=2)+'\n')
from common777 import *
clock('stage0_start')
save('START.json',dict(start_utc=START.isoformat(),deadline_utc=(START+datetime.timedelta(hours=4)).isoformat(),reserve_seconds=1500,namespace=777000000,synthetic_only=True,raw_Eye_access=False,own_paths=[str(D),'notes/MARATHON41_20261031.md','notes/pending/step777_IDEAS_ROWS.md']))
native();chosen={766200000+i for i in range(8)};primary=['R_6_3_W2','K0_W2','K0_W1','K0_F1']
oldrows={(r['trial'],r['id']):r for r in rows(SAVED/'rows.jsonl')if r['trial']in chosen and r['id']in primary}
assert len(oldrows)==32
kk=keys([dict(trial=766200000+i,index=i,A=len(S.book_for(i)['alphabet']))for i in range(8)],G/'stage0_keys')
source_replays=[];newsrc={}
for i in range(8):
 for dial in ['W2','W1','F1']:
  src=B.make_source(766200000+i,i,dial);newsrc[i,dial]=src
for old in rows(SAVED/'sources.jsonl'):
 if old['trial']not in chosen:continue
 dial='F1'if old['mode']=='F4'else'W'+str(old['w']);new=newsrc[old['index'],dial];assert digest(old)==digest(new)
 source_replays.append(dict(trial=old['trial'],dial=dial,object_hash=digest(old)))
replay=[];recounts=[]
for q in rows(SAVED/'packets.jsonl'):
 if q['trial']not in chosen or q['id']not in primary:continue
 machine='R_6_3'if q['id'].startswith('R_6_3')else'K0';dial=q['id'].split('_')[-1]
 new=B.packet(newsrc[q['index'],dial],kk[q['trial']]['keys'][machine],q['id'],'main');assert digest(new)==digest(q),(q['trial'],q['id'])
 r=B.measured(q);old=oldrows[q['trial'],q['id']];diff=[k for k in old if k in r and canon(r[k])!=canon(old[k])];assert not diff,diff
 rr=augment(old,q['S']);assert rr['CM']==old['CM']and rr['joint']==old['joint']and rr['gates']==old['gates']
 replay.append(dict(trial=q['trial'],id=q['id'],object_hash=digest(q)))
 recounts.append(dict(trial=q['trial'],id=q['id'],all_saved_fields_checked=sorted(set(old)&set(r)),all_gates_checked=True,row_hash=digest(old),CM=rr['CM'],MF=rr['MF'],CMm5=rr['CMm5']))
assert len(replay)==len(recounts)==32
save('STAGE0_REPLAY.json',dict(passed=True,trials=8,balanced=True,source_objects=source_replays,packet_objects=replay,recount_rows=recounts,source_generation='unchanged766 wrapper/759 sampler; historical t reproduces historical seed, fresh777 uses777 trial namespace',clock=clock('stage0_replay_complete')))
names={'counter.raw':'VERDICT','counter.event':'DESCRIPTIVE','counter.rank':'DESCRIPTIVE','counter.n5':'VERDICT','counter.Omega':'VERDICT','reducer.CM':'VERDICT','reducer.MF':'VERDICT','reducer.CMm5':'VERDICT','reducer.LATE4':'VERDICT','join.trial':'VERDICT','join.null_parent':'VERDICT','drop.paired':'VERDICT','kill.no_double':'VERDICT','kill.band':'VERDICT','kill.map':'VERDICT','kill.floor':'VERDICT','kill.gap':'VERDICT','label.first_match':'VERDICT','finalizer.sealed_ledger':'VERDICT','renderer.serialized':'VERDICT','validator.physical':'VERDICT','validator.slow':'VERDICT','validator.replay':'VERDICT','validator.empty_rebuild':'VERDICT','stage1.census':'DESCRIPTIVE','stage1.anatomy':'DESCRIPTIVE','stage1.kernel':'DESCRIPTIVE','stage1.gaps':'DESCRIPTIVE','stage1.first_failure':'DESCRIPTIVE'}
save('CONTROL_CHECKLIST.json',dict(controls=[dict(name=n,classification=c,status='PENDING',receipt=None)for n,c in names.items()],before_first_stage5=True))
seal(dict(controls_done=False,failed_control=False,complete=True,instrument=True,powered=False,eligible=False,killed=False,logic_repairs=0,no_value_repairs=0,formatting_repairs=0,pre_stage5_fixes=[],stage5_started=False))
save('REPAIRS.json',dict(logic_repairs=0,no_value_repairs=0,formatting_repairs=0,events=[]))
assert all(sha(ROOT/n)==h for n,h in pins.items())
checkpoint('stage0',passed=True,object_trials=8,recount_rows=32)
