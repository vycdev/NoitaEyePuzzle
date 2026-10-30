import collections,datetime,json,pathlib
from audit import OLD,loadlines
D=pathlib.Path(__file__).resolve().parent;p=loadlines(OLD/'generated/main/packets.jsonl');base=[x for x in p if x['id']=='K0'];chosen=[];counts=collections.Counter()
for x in base:
 if x['book']['id'] not in {v['book']['id'] for v in chosen}:
  chosen.append(x);counts[x['language']]+=1
for x in base:
 if len(chosen)==16:break
 if x not in chosen and counts[x['language']]<8:chosen.append(x);counts[x['language']]+=1
assert len(chosen)==16 and counts=={'en':8,'fi':8} and len({x['book']['id'] for x in chosen})==9
regen=[]
for lang in ('en','fi'):regen.extend(x['trial'] for x in base if x['language']==lang and len([t for t in regen if next(v for v in base if v['trial']==t)['language']==lang])<4)
assert len(regen)==8
out={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'slow_trials':[x['trial'] for x in chosen],'slow_books':{str(x['trial']):x['book']['id'] for x in chosen},'regeneration_trials':regen,'arm_order':['K0']+[f'R_6_{i}' for i in range(1,6)]};(D/'MAIN_COVERAGE.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
