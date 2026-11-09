"""Frozen gated Eye calls and the explicitly authorized legality-only tail."""
from m109_1222_campaign import *
def packets():
 p=read(R/'PINS1222.json')['Eye_inherited_pin'];actual=pin(Path(p['path']));assert actual['sha256']==p['sha256'];x=read(Path(p['path']));return x.get('ct',x.get('ciphertext')),[read(G/f'inputs/parent{j}.json')['ct']for j in range(8)]
def eye_copies():return[(c['i'],c['start'],c['j'],c['other_start'],c['length'])for c in read(R/'ISOTARGET_RESULT1222.json')['kept']]
def alert(d,o,ct,tag,gated):
 if o['status']!='SAT':return None
 assert encode(d,o['key'],o['sigma'],o['plaintext'])==ct;assert replay(d,o['key'],o['sigma'],o['plaintext'])==ct;f=score(o['plaintext']);txt='\n'.join(''.join(ABC[a]for a in row)for row in o['plaintext']);rec=dict(utc=utc(),name=d['name'],tag=tag,gated=gated,text=txt,features=f,readable=bool(f['accepted_v3']),complete_reencryption=True,solution_claim=False);dump('ALERT1222_'+tag,rec)
 if rec['readable']:
  note=ROOT/'notes/MARATHON109_20261109.md';old=note.read_text()if note.exists()else'';note.write_text('READABLE EYE CANDIDATE; exact complete re-encryption verified.\n\n'+txt+'\n\n'+old);checkpoint('readable Eye candidate stop');raise SystemExit('READABLE_EYE_STOP')
 return rec
def request(d,o,tag):
 if o['status']=='CAPPED':
  dump('REQUEST_DRAFT_1222',dict(utc=utc(),submitted=False,job_slot_touched=False,design=d,tag=tag,output=pin(G/f'outputs/{tag}.json'),reason='FrozenEyelegality/recoverycallcapped;preserveasUNKNOWN. Candidate requestfornextlane3jobslotonly;nosubmissionorlongjoblaunched.',proposed_seconds=14400))
def eye():
 clock('stage4_eye');gs=read(R/'GATES1222.json')['rows'];passed=[g for g in gs if g['status']=='PASS'];ds=designs();freeze=dict(utc=utc(),passes=passed,cap_seconds=3600,parents=4,legal_contrasts=4,decoder=pin(ROOT/'scripts/m109_1222_decode.py'),Eye=read(R/'PINS1222.json')['Eye_inherited_pin'],target=pin(R/'ISOTARGET_RESULT1222.json'),same_settings_as_gate=True,one_Eye_R_per_PASS=True)
 dump('FREEZE1222',freeze);checkpoint('stage4 gated Eye freeze');pushed('FREEZE1222');rows=[]
 if not passed:dump('EYE1222',dict(utc=utc(),rows=[],status='NO_GATE_PASS',readable=False));checkpoint('stage4 no gate pass no Eye recovery call');return
 ct,parents0=packets()
 for g in passed:
  d=next(d for d in ds if d['name']==g['name']);spec=dict(host=d,ct=ct,copies=eye_copies());tag='EyeR_'+d['name'];o=call(tag,spec,3600);a=alert(d,o,ct,tag,True);request(d,o,tag);pp=[];cc=[]
  for j,p in enumerate(parents0[:4]):q=call(f'EyeRparent_{d["name"]}_{j}',dict(host=d,ct=p,copies=eye_copies()),3600);pp.append(dict(status=q['status'],seconds=q['seconds']))
  for j in range(4):
   lang=('EN','FI')[j%2];s,ap=plant(d,lang,1222350000+d['order']*100+j,'contrast',j,f'EyeRcontrast_{d["name"]}_{j}');q=call(f'EyeRcontrast_{d["name"]}_{j}',s,3600);assert q['status']!='UNSAT','KNOWN_LEGAL_UNSAT_STOP';cc.append(grade(q,s,ap,3600))
  rows.append(dict(name=d['name'],Eye=dict(status=o['status'],seconds=o['seconds']),parents=pp,contrasts=cc,readable=bool(a and a['readable'])));dump('EYE1222',dict(rows=rows));checkpoint('stage4 Eye R '+d['name'])
def legality():
 clock('stage5_start');admitted=read(R/'ADMISSION1222.json')['admitted'];retained=set(read(R/'RETENTION_FINAL1222.json')['retained']);ds=[d for d in designs()if d['name']in admitted and d['name']not in retained]
 dump('TAIL_LEGALITY_FREEZE1222',dict(utc=utc(),designs=ds,cap_seconds=1800,parents=2,Eye=read(R/'PINS1222.json')['Eye_inherited_pin'],target=pin(R/'ISOTARGET_RESULT1222.json'),decoder=pin(ROOT/'scripts/m109_1222_decode.py'),purpose='Explicitlyauthorizedlegalityonly;noownerrecoverygatecredit.',cutoff=(DEADLINE-dt.timedelta(minutes=20)).isoformat()));checkpoint('stage5 unretained legality freeze');pushed('TAIL_LEGALITY_FREEZE1222');ct,parents0=packets();rows=[]
 for d in ds:
  if dt.datetime.now(dt.timezone.utc)>=DEADLINE-dt.timedelta(minutes=20):break
  # One supplied-key positive companion guards each newly used digest branch.
  s,ap=plant(d,'FI',1222600000+d['order'],'contrast',0,'tailcontrol_'+d['name']);aa=read(ROOT/ap['path']);s.update(keys=[aa['key']],sigma=aa['sigma']);q=call('tailcontrol_'+d['name'],s,90);assert q['status']!='UNSAT','KNOWN_LEGAL_UNSAT_STOP';assert q['status']=='SAT'and q['plaintext']==aa['plaintext']
  tag='tail_Eye_'+d['name'];o=call(tag,dict(host=d,ct=ct,copies=eye_copies()),1800);a=alert(d,o,ct,tag,False);request(d,o,tag);pp=[]
  for j,p in enumerate(parents0[:2]):
   if dt.datetime.now(dt.timezone.utc)>=DEADLINE-dt.timedelta(minutes=20):pp.append(dict(status='NOT_RUN_TIME_LIMIT',seconds=0));continue
   q=call(f'tail_parent_{d["name"]}_{j}',dict(host=d,ct=p,copies=eye_copies()),1800);pp.append(dict(status=q['status'],seconds=q['seconds']))
  rows.append(dict(name=d['name'],Eye=dict(status=o['status'],seconds=o['seconds']),parents=pp,readable=bool(a and a['readable']),owner_gate_credit=False));dump('TAIL_LEGALITY1222',dict(utc=utc(),rows=rows));checkpoint('stage5 legality '+d['name']+' '+o['status'])
 dump('TAIL_LEGALITY1222',dict(utc=utc(),rows=rows,required=len(ds),completed=len(rows)));checkpoint('stage5 original unretained legality calls complete')
if __name__=='__main__':globals()[sys.argv[1]]()
