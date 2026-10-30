import os
for n in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS']:os.environ[n]='1'
import json,pathlib,hashlib,time,datetime,re
import measure_733 as M,audit_733 as A
D=pathlib.Path(__file__).resolve().parent;O=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/r63_held_out_card_20261030');ref=json.loads((D.parents[1]/'results/r63_fresh_book_replication_20261030/REFERENCE_AUTHENTICATION.json').read_text())
for p in ref['pins']:
 f=pathlib.Path(p['path']);h=hashlib.sha256()
 with f.open('rb') as q:
  while chunk:=q.read(1024*1024):h.update(chunk)
 assert f.stat().st_size==p['bytes'] and h.hexdigest()==p['sha256']
chosen={}
with (O/'generated/main/rows.jsonl').open() as f:
 for line in f:
  x=json.loads(line)
  if x['id'] not in ('R_6_3','K0'):continue
  key=(x['language'],x['id'],x['group_corner']);n=sum(k[:3]==key for k in chosen)
  if n<2:chosen[(*key,x['trial'])]=x
assert len(chosen)==16
wanted={(x['trial'],x['id']):x for x in chosen.values()};seen=[]; t=time.monotonic()
with (O/'generated/main/packets.jsonl').open() as f:
 for line in f:
  trial=re.search(r'"trial":(\d+)',line);arm=re.search(r'"id":"([^"]+)"',line)
  if not trial or not arm or (int(trial[1]),arm[1]) not in wanted:continue
  p=json.loads(line); saved=wanted.pop((p['trial'],p['id']));m=M.measure(p);assert M.physical(p)==1027;assert A.audit(p['S'],p['H'])=={k:m[k] for k in A.audit(p['S'],p['H'])}
  for x,y in [('J5','joint'),('C5','group_corner'),('S2','S2'),('lag_hits','lag_counts'),('lag_opportunities','opportunities'),('passages','passages'),('extras','extras'),('closures','closures'),('closure_status','closure_status'),('noncommuting','noncommuting'),('triangle_agreements','triangle_agreements'),('triangle_failures','triangle_failures'),('max_offsets','max_offsets')]:assert m[x]==saved[y],(p['trial'],p['id'],x,m[x],saved[y])
  if len(seen)<4:assert M.discover(p['S'])==p['H']
  seen.append({'trial':p['trial'],'id':p['id'],'language':p['language'],'C5':m['C5'],'slow_discovery':len(seen)<4})
  if not wanted:break
assert not wanted and len(seen)==16
(D/'OLD_CONTROLS.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PASS','reference_pins':ref['pins'],'packets':seen,'elapsed_seconds':time.monotonic()-t,'qualification':'literal discovery shares canonical algorithm ancestry; physical and graph reductions independent'},indent=2)+'\n');print('old controls PASS',len(seen))
