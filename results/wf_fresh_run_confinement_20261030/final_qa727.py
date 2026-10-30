"""Independent allocation/identity/variation QA for the final delivered artifacts."""
from runtime727 import *
import collections,re,math
clock('final_qa_before',reserve=False)
books=json.loads((G/'closure/vendor/results/fingerprint_catalogue_20261029/PROTOCOL.json').read_text())['source']['books']
ids=[str(b.get('id',re.findall(r'\d+',b['path'])[-1])) for b in books];assert len(set(ids))==9
A=json.loads((D/'ALLOCATION.json').read_text());sub=set(A['null_subset']);expected=collections.Counter((('en' if t%9<3 else 'fi'),ids[t%9],t in sub) for t in A['main'])
z=json.loads((D/'SUMMARY.json').read_text());actual=collections.Counter({(r['language'],str(r['book']['id']),r['null_available']):r['blocks'] for r in z['strata']});assert actual==expected and len(actual)==18 and all(v>1 for v in actual.values())
# Verify shared plaintext and stablebookID on every source block independently of report code.
parents={};last=None;shared=0
for line in (G/'main_packets.jsonl').open():
 q=json.loads(line)
 if q['trial']!=last:parents={};last=q['trial']
 assert str(q['book']['id'])==ids[q['trial']%9]
 if q['id']=='WF11':parents['WF11']=q
 elif q['id']=='K0':
  assert q['pt']==parents['WF11']['pt'] and q['book']==parents['WF11']['book'] and q['language']==parents['WF11']['language'];shared+=1
assert shared==2048
# Whenever an allocated stratum contains variable paired Boolean effects, its bootstrap
# must actually resample those effects. This does not require any arm to win.
fields=('joint','corner','Q','E','p_run8','p_run13','p_confined8','p_confined13');groups={}
for line in (G/'main_rows.jsonl').open():
 r=json.loads(line);groups.setdefault(r['trial'],{})[r['id']]=r
checks=0
for lang in ('all','en','fi'):
 for left,right,label in (('WF11','K0','WF11-K0'),('WF11','WF11_NULL','WF11-own_null'),('K0','K0_NULL','K0-own_null')):
  for field in fields:
   values=collections.defaultdict(set)
   for t,d in groups.items():
    if right not in d or lang!='all' and d[left]['language']!=lang:continue
    a,b=d[left],d[right]
    if a['status']!='ok' or b['status']!='ok':continue
    values[(a['language'],str(a['book']['id']),t in sub)].add(int(a[field])-int(b[field]))
   if any(len(v)>1 for v in values.values()):
    interval=z['contrasts'][label+'/'+lang]['metrics'][field]['bootstrap95'];assert interval[0] is not None and interval[0]<interval[1],(label,lang,field,interval);checks+=1
for item in json.loads((D/'FREEZE.json').read_text())['files']:
 p=D/item['path'];assert p.stat().st_size==item['bytes'] and hashlib.sha256(p.read_bytes()).hexdigest()==item['sha256'],item['path']
clocks=[json.loads(x) for x in (D/'CLOCK.jsonl').read_text().splitlines()];first=clocks[0];origin=datetime.datetime.fromisoformat(first['utc']).timestamp();drift=max(abs((datetime.datetime.fromisoformat(r['utc']).timestamp()-origin)-(r['monotonic']-first['monotonic'])) for r in clocks);assert drift<1
save(D/'FINAL_QA.json',dict(status='PASS',stablebook_strata=len(actual),stratum_sizes=[dict(language=k[0],book_id=k[1],null_available=k[2],blocks=v) for k,v in sorted(actual.items())],shared_plaintext_blocks=shared,nondegenerate_interval_checks=checks,rule='onlyassertnondegeneratewhenobservedwithinstratumvariationexists;no significance/winnergate',frozen_bytes='allmatch',max_UTC_monotonic_drift_seconds=drift))
clock('final_qa_checkpoint',reserve=False)
