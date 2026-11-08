"""Pin exposed 1204 synthetic assets and audit origin reservation metadata."""
from pfx1209_common import *
def main():
 clock('stage0_start');disk('start');worker_policy('stage0')
 old=ROOT/'results/marathon106_1204_20261108';files=[ROOT/'scripts'/('m106_1204_'+n)for n in ('solver.cpp','afhost.cpp','models.py','selftest.cpp','engine.py')]
 files += [old/n for n in ('CONTROLS1204.json','CONTROLS1204_V2.json','RESERVATIONS1204_V2.json','SOURCES1204_V2.json','INPUT_SEAL_pilot_PFXCOUNT7_R.json','ALL_OUTPUT_SEAL_pilot_PFXCOUNT7_R.json')]
 for rung in ('R','C12'):
  for lang in ('EN','FI'):
   for folder,suffix in [('inputs','_export'),('outputs','')]:files.append(ROOT/f'generated/m106_1204/{folder}/pilot_PFXCOUNT7_{rung}_{lang}{suffix}.json')
 pins=[pin(p)for p in files]
 expected=read(old/'INPUT_SEAL_pilot_PFXCOUNT7_R.json')['inputs']
 assert all(pin(ROOT/x['path'])==x for x in expected)
 commit=subprocess.check_output(['git','rev-parse','origin/main'],text=True).strip()
 names=subprocess.check_output(['git','ls-tree','-r','--name-only',commit],text=True).splitlines()
 # Metadata discovery only. No arbitrary result/truth/private content searches.
 names=[p for p in names if p.startswith('results/')and p.endswith('.json')and('RESERVATION'in Path(p).name.upper() or p in ['results/basepre_1206_20261108/SOURCES1206.json','results/skelr3_1208_20261108/SOURCES1208.json'])]
 selected=read(old/'RESERVATIONS1204_V2.json');books=read(old/'SOURCES1204_V2.json')['books'];ids={x['book']for l in ('English','Finnish')for x in selected[l]};hits={str(b):[]for b in ids};meta=[]
 def visit(v,field,path):
  if isinstance(v,dict):
   for k,x in v.items():visit(x,k,path+'/'+k)
  elif isinstance(v,list):
   for i,x in enumerate(v):visit(x,field,path+'/'+str(i))
  elif v in ids if isinstance(v,(int,str))else False:
   # Prior/excluded IDs are reservations already honored by step1204, not fresh uses.
   hits[str(v)].append(dict(path=path,field=field,kind='exclusion'if any(w in path.lower()for w in ('excluded','prior_ids','previous','inherited'))else'actual_or_reserved'))
 for p in names:
  raw=subprocess.check_output(['git','show',commit+':'+p]);meta.append(dict(path=p,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()))
  visit(json.loads(raw),'',p)
 conflicts=[]
 for b,rows in hits.items():
  actual=[x for x in rows if x['kind']!='exclusion'and'marathon106_1204_'not in x['path']]
  if actual:conflicts.append(dict(book=b,hits=actual))
 # Inherited reservations belong to1204 and are explicitly transferred here;
 # all other active roles must remain disjoint.
 unresolved=[];replacements=[]
 for c in conflicts:
  b=c['book'];entry=next(x for x in selected['English'] if str(x['book'])==b)
  if entry['role']=='panel':
   selected['English'].remove(entry);books=[x for x in books if str(x['book'])!=b];replacements.append(dict(book=b,action='exposed_panel_dropped_from1209roles',reason=c['hits']));continue
  spare=next(x for x in selected['English']if x['role']=='spare');oldbook=entry['book'];newbook=spare['book'];role=entry['role'];selected['English'].remove(entry);spare['role']=role
  books=[x for x in books if x['book']!=oldbook]
  for x in books:
   if x['book']==newbook:x['role']=role
  replacements.append(dict(book=oldbook,replaced_by=newbook,role=role,reason=c['hits']))
 assert not unresolved,unresolved
 for x in books:assert pin(ROOT/x['body']['path'])==x['body']
 dump('PINS1209',dict(utc=utc(),start_utc=START.isoformat(),origin_commit=commit,pins=pins,Eye_bytes_read=False))
 dump('RESERVATIONS1209',dict(utc=utc(),origin_commit=commit,English=selected['English'],Finnish=selected['Finnish'],source='Transfer of unused1204V2 roles; panel exposure retained and excluded from pilots/gate.',metadata=meta,hits=hits,historical_conflicts=conflicts,replacements=replacements,unresolved_conflicts=unresolved,steps1206_1208_checked=True,seeds=dict(controls=[1209000000,1209009999],pilots=[1209400000,1209409999],gate=[1209500000,1209509999],gate_null=[1209510000,1209519999],parents=[1209600000,1209609999],tail=[1209700000,1209799999]),plants_exist=False))
 dump('SOURCES1209',dict(books=books,source_pins_preserved=True))
 clock('stage0_complete');checkpoint('stage0 pins and origin freshness audit')
if __name__=='__main__':main()
