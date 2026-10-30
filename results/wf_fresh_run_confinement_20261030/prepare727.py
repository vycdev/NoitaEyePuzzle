"""Exact-path authentication and necessary completed dependency mirror, step 727."""
import pathlib,json,hashlib,shutil,datetime,re
D=pathlib.Path(__file__).resolve().parent;ROOT=D.parents[1];G=D/'generated'
REF=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane13');P=REF/'results/wf_current_corner_map_screen_20261030'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):p.write_text(json.dumps(v,indent=2,sort_keys=True)+'\n')
def allocation(base,n):
 quotas=[n//2//3+(i<n//2%3) for i in range(3)]+[n//2//6+(i<n//2%6) for i in range(6)];out=[];t=base
 while sum(quotas):
  if quotas[t%9]:out.append(t);quotas[t%9]-=1
  t+=1
 return out
if __name__=='__main__':
 auth=json.loads((P/'AUTHENTICATION.json').read_text());C=G/'closure';assert not C.exists();C.mkdir()
 pins=[];needed=json.loads((D/'FACTORY_CLOSURE.json').read_text()) if (D/'FACTORY_CLOSURE.json').exists() else None
 for x in auth['661_committed_files']+auth['wf_local_matches_lane10']:
  name=x['path'];src=REF/name
  # Only executable factory dependencies and the two runtime protocol files.
  if not (name.endswith('.cjs') or '/vendor/' in name and name.endswith('/PROTOCOL.json')):continue
  assert src.stat().st_size==x['bytes'] and sha(src)==x['sha256'],name
  if '/reused611/vendor/' in name:rel='vendor/'+name.split('/reused611/vendor/')[1]
  elif '/wf_corner_confirmation_v3_' in name:rel='wf/'+src.name
  elif src.name in ('machines599.cjs','constructions599.cjs'):rel=src.name
  else:continue
  if needed and rel not in needed['runtime_cjs']+needed['runtime_json']:continue
  dest=C/rel;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dest);pins.append(dict(x,mirror=rel))
 src=C/'vendor/results/marathon31_delayed_commit_20261030/source.cjs';s=src.read_text();assert s.count('module.exports={packet,forks};')==1;src.write_text(s.replace('module.exports={packet,forks};','module.exports={packet,forks,editedSource};'))
 # Historical constructions599 relative require needs this identical alias.
 alias=C/'marathon18_late_resync_20261029/encoders.cjs';alias.parent.mkdir();shutil.copyfile(REF/'results/r63_held_out_card_20261030/reused611/vendor/results/marathon18_late_resync_20261029/encoders.cjs',alias)
 books=[]
 for b in auth['books']:
  src=REF/b['path'];assert src.stat().st_size==b['bytes'] and sha(src)==b['sha256'],b['path']
  dest=G/'public'/b['path'];dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dest);books.append(b)
 main=allocation(727400000,2048);pilot=allocation(727180000,32);control=allocation(727040000,2)
 quotas=[86,85,85,43,43,43,43,42,42];subset=[]
 for t in main:
  if quotas[t%9]:subset.append(t);quotas[t%9]-=1
 assert not any(quotas) and len(subset)==512
 # DISTINCT, balanced 8 EN/8 FI across all nine books; replay 4 EN/4 FI.
 audit=[];quota=[3,3,2,2,2,1,1,1,1]
 for t in subset:
  if quota[t%9]:audit.append(t);quota[t%9]-=1
 replay=[];quota=[2,1,1,1,1,1,1,0,0]
 for t in subset:
  if quota[t%9]:replay.append(t);quota[t%9]-=1
 assert len(set(audit))==16 and set(t%9 for t in audit)==set(range(9)) and len(set(replay))==8
 save(D/'ALLOCATION.json',dict(main=main,pilot=pilot,control=control,null_subset=subset,audit=audit,replay=replay,namespace=727000000,bootstrap_seed=727050000,counts=dict(pairs=2048,originals=4096,null_blocks=512,null_attempts=1024),book_quotas={str(i):sum(t%9==i for t in main) for i in range(9)}))
 save(D/'AUTHENTICATION.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),reference=str(P),reference_commit='3b68bd44',reference_auth_sha256=sha(P/'AUTHENTICATION.json'),files=pins,books=books,patch='export editedSource only; no law change; identical alias for constructions599',access='Only exact paths from completed703 authentication; no725 or Eye files.'))
 print('PASS authenticated and mirrored',len(pins),'factory dependencies and',len(books),'books; allocation2048/512')
