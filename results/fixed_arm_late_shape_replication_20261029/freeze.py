import hashlib,json,time
from pathlib import Path
P=Path(__file__).resolve().parent; G=P/'generated'; G.mkdir(exist_ok=True)
def selector(start,n):
 a={'en':[],'fi':[]};i=start
 while min(map(len,a.values()))<n//2:
  x='en' if i%9<3 else 'fi'
  if len(a[x])<n//2:a[x].append(i)
  i+=1
 return sorted(a['en']+a['fi'])
pilot=selector(287010000,16);main=selector(287100000,128)
assert not set(pilot)&set(main)
z={'pilot':pilot,'main':main,'replay':main[:8],'edit_namespace':287000000,'chart_salt':271000000,'selection':'trial % 9 < 3 is EN, otherwise FI; exclude excess strata before draws','law':'FA16/RA12/TB3 from pinned 271 MECHANISMS and sealed dependency closure; original source and encoder with owned I/O adapter','utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())}
for name in ['source.cjs','tc109.cjs','encoders.cjs','adapter.cjs','physical.py']:
 b=(P/name).read_bytes();z[name]={'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
(P/'IDENTITIES_LAW_SEAL.json').write_text(json.dumps(z,indent=2)+'\n')
for name,ids in [('pilot',pilot),('main',main),('replay',main[:8])]: (G/(name+'_ids.json')).write_text(json.dumps(ids)+'\n')
