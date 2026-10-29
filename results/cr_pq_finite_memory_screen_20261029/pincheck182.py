import hashlib,json,sys,datetime
from pathlib import Path
P=Path(__file__).resolve().parent;G=P/'generated';R=G/'runtime';old=Path('/Users/vycdev/code/NoitaEyePuzzle');sys.path.insert(0,str(P));import run169 as r
r.verify();out=[]
for e in json.loads((G/'runtime_manifest.json').read_text()):
 a=Path(e['original']['path']);b=Path(e['runtime']['path']);assert a.exists() and b.exists();h=lambda x:hashlib.sha256(x.read_bytes()).hexdigest();assert h(a)==e['original']['sha256']==h(b)==e['runtime']['sha256'];out.append(str(a))
for rel in ['scripts/mixing_dial_confirmation_20261029.cjs','scripts/marathon8b_card_20261029.py','results/return_onset_20261029/onset.py','results/tc_lag_profile_20261029/shape.py','results/lag_shape_redteam_20261029/counter.py']:
 a=old/rel;b=R/rel;assert a.exists() and b.exists() and hashlib.sha256(a.read_bytes()).digest()==hashlib.sha256(b.read_bytes()).digest(),rel;out.append(str(a))
r.save('PIN_CHECK.json',{'status':'PASS','authenticated_entries':len(out),'lazy_dependency_and_measurement_code':'matched original source clone','frozen_pins':'PASS','paths':out});r.clock('pin verification checkpoint');print('pins PASS',len(out))
