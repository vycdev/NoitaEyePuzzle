"""Regenerate the diagnostic synthetic inputs without changing archived files.

Requires the exact public corpus bodies named in SOURCES1227 and the pinned
S3 edge provenance. No Eye/parent packet or private fixture is opened. This
replays the original, explicitly unqualified corpus selection; it does not
turn that selection into a fresh-source pilot. Optional --write emits copies
under generated/nc1227/replayed_inputs, never over the sealed originals.
"""
from nc1227_plants import *

def payload(obj):return (json.dumps(obj,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def main():
 start=time.monotonic();emitted='--write'in sys.argv;checks=[];count=0
 for b in read(R/'SOURCES1227.json')['books']:assert pin(ROOT/b['body']['path'])==b['body']
 for kind in GROUPS:
  group=read(R/f'PILOT_{kind}_1227.json');bp=ROOT/group['bulk']['path'];assert pin(bp)==group['bulk'];records=read(bp);n=0
  for r in records['rows']:
   obs,a=plant(r['language'],r['seed'],kind,r['count'],r['pool']);ip=dict(obs=obs,language=r['language'],seed=r['seed'])
   for role,obj,expected in [('inputs',ip,r['input']),('answers',a,r['answer'])]:
    data=payload(obj);assert hashlib.sha256(data).hexdigest()==expected['sha256'],(kind,r['i'],r['pool'],role)
    if emitted:
     out=G/'replayed_inputs'/role/Path(expected['path']).name;out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(data)
    count+=1
   n+=1
  checks.append(dict(group=kind,plants=n))
 # Null input files are deduplicated between the two candidate pools. Include
 # even the last generated input if its optimizer was stopped at the cutoff.
 nullcount=0
 for j,kind in enumerate(GROUPS):
  for i in range(200):
   original=G/f'inputs/null_{kind}_{i}.json'
   if not original.exists():continue
   lang=('EN','FI')[i%2];obs,a=plant(lang,3122800000+j*1000+i,kind,0);no=null(obs,3122810000+j*1000+i);obj=dict(obs=no,seed=3122810000+j*1000+i,language=lang);data=payload(obj);assert hashlib.sha256(data).hexdigest()==pin(original)['sha256'],(kind,i,'null')
   if emitted:
    out=G/'replayed_inputs/inputs'/original.name;out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(data)
   nullcount+=1;count+=1
 dump('INPUT_REPLAY1227',dict(utc=utc(),status='PASS',plants=sum(x['plants']for x in checks),null_inputs=nullcount,file_hash_checks=count,groups=checks,seconds=time.monotonic()-start,code=pin(Path(__file__)),reproduction='Restore the public corpus bodies from SOURCES1227 and the pinned S3 provenance; run python scripts/nc1227_replay_inputs.py --write in a separate clean checkout. Current source planning rejects the historical invalid Finnish choice; this utility only regenerates its archived diagnostic packets.',Eye_parent_access=False,original_files_overwritten=False))
 print('INPUT_REPLAY PASS',count,'file hashes',nullcount,'nulls',flush=True)
if __name__=='__main__':main()
