from common754 import *
clock('stage0_start')
save('START.json',{'start_utc':START.isoformat(),'deadline_utc':'2026-10-31T04:25:00Z','delivery_from':'2026-10-31T04:00:00Z','clock':'UTC all charged awake on never-sleeping Mac','namespace':754000000,'threads':1,'no_raw_Eye':True,'excluded':['steps752,753','scratch','private fixtures','historical answers'],'python':'/Users/vycdev/eyeloop/venv/bin/python -I -S -B boot754.py'})
pins=[]
for rel in ['factory751.cjs','law751.py','law751.cpp','audit751.py','reduce751.py','run751.py','null751.cjs','validate751.py','core751.cpp','power751.py','PROTOCOL.json','KEY_FACTORY_LAW.json','IID_CHECK.json','LOW_ALLOCATION_TIMING.json']:
 p=OLD/rel;b=p.read_bytes();git=subprocess.check_output(['git','show','HEAD:'+str(p.relative_to(ROOT))]);assert b==git;pins.append({'path':str(p.relative_to(ROOT)),'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)})
for rel in ['source748.cjs','machine740.cjs','FREQUENCIES.json']:
 p=ROOT/'results/sticky_class_dose_20261030'/rel;b=p.read_bytes();assert b==subprocess.check_output(['git','show','HEAD:'+str(p.relative_to(ROOT))]);pins.append({'path':str(p.relative_to(ROOT)),'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)})
save('INPUT_PINS.json',{'status':'DONE','files':pins,'native_readonly':[{'path':str(p.relative_to(ROOT)),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in [OLD/'generated/core751.dylib',OLD/'generated/law751.dylib']]})
hashes=json.loads((OLD/'generated/main_hashes.json').read_text())[:8];jobs=[dict(trial=x['trial'],A=27 if x['trial']%9<3 else 30,language='en' if x['trial']%9<3 else 'fi',arms=A.ARMS) for x in hashes]
os.environ['EDIT_NAMESPACE']='751000000'
p,sec=node('replay',jobs,'saved_replay');objects=readrows(p)
os.environ['EDIT_NAMESPACE']='754000000'
assert [digest(q) for q in objects]==[q['object_hash'] for q in hashes]
selected={x['trial'] for x in hashes};saved={(r['trial'],r['id']):r for r in readrows(OLD/'generated/main/rows.jsonl')};n=0;diff=[];counts=collections.Counter()
for q in map(json.loads,itertools.chain(open(OLD/'generated/main/packets.jsonl'),open(OLD/'generated/main/nulls.jsonl'))):
 if q['trial'] not in selected:continue
 r,H=score(q);r=augment(r);old=augment(saved[q['trial'],q['id']]);fields=['total','raw','removed','S2','E8','occupancy','lag_counts','R','J','M','hits','joint','C5','C5B15','TRIPLE','E','b','closures','closure_status','noncommuting','triangle_agreements']
 for f in fields:
  if canon(r[f])!=canon(old[f]):diff.append([q['trial'],q['id'],f])
 if not q['control']:Run.physical_parent(q)
 else:assert graph(H)==graph(H,True)
 counts[q['id']]+=1;n+=1
 if n==64:break
assert n==64 and not diff
p,t=node('keys',[dict(A=27,language='en',trial=754000100+i,arm='K0') for i in range(64)],'timing_keys');keys=readrows(p);t0=time.monotonic()
for q in keys:predict_total(q['key'],q['language'])
save('STAGE0_REPLAY.json',{'status':'DONE','regenerated_object_hashes':hashes,'recount_rows':n,'arm_counts':dict(counts),'fields':fields,'differences':diff,'regeneration_seconds':sec,'key_draw_seconds':t/64,'predicted_total_seconds':(time.monotonic()-t0)/64})
clock('stage0_pins_replay_checkpoint')
