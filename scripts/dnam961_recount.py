"""Independent metadata/rank/call recount, no production solver imports."""
from dnam961_common import *
import mmap,re,collections,ast

def metadata(path):
 # Sorted owned search JSON puts census+entries before the large hits array.
 # Parse that exact prefix, then scalar suffix. Raw pilot plaintexts are not
 # loaded again merely to recount rank/call coverage.
 with Path(path).open('rb')as f:
  with mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ)as data:
   at=data.find(b'\n  "hits": [');assert at>=0,('NO_HITS_FIELD',str(path))
   prefix=bytes(data[:at]).rstrip();assert prefix.endswith(b',');obj=json.loads(prefix[:-1]+b'\n}')
   for field in ['production_calls','seconds','total','namings']:
    tail=data.rfind(b'\n  "'+field.encode()+b'": ')
    if tail>=0:
     m=re.search(rb'"'+field.encode()+rb'": ([0-9.eE+-]+)',data[tail:]);obj[field]=float(m[1])if field=='seconds'else int(m[1])
   return obj

COUNTS={}
def independent_count(A,labels,fixed):
 # Straight dynamic programming, authored here without native count helper.
 if not labels:return 0
 ck=(A,tuple(fixed))
 if ck in COUNTS:return sum(COUNTS[ck][r]for r,m,o in labels)
 if all(x<0 for x in fixed):
  COUNTS[ck]=[math.comb(A+5-sum(a>b for a,b in zip(c,c[1:])),6)for c in ROUTES];return sum(COUNTS[ck][r]for r,m,o in labels)
 memo={}
 def count(r,d,low):
  if d==6:return 1
  k=(r,d,low)
  if k in memo:return memo[k]
  c=ROUTES[r];j=c[d];lower=low+int(d>0 and c[d-1]>j);values=range(lower,A)if fixed[j]<0 else[fixed[j]];ans=sum(count(r,d+1,x)for x in values if lower<=x<A);memo[k]=ans;return ans
 COUNTS[ck]=[count(r,0,0)for r in range(720)]
 return sum(COUNTS[ck][r]for r,m,o in labels)

def audit(path,expected_sha,A=None,fixed=None,backend='main'):
 assert sha(path)==expected_sha,('OUTPUT_SEAL',str(path));x=metadata(path);entries=x.get('entries',[]);calls=len(entries);covered=0
 for e in entries:
  stats=e['stats']
  if isinstance(stats,list):
   n=stats[0];capped=bool(stats[7]);legal=stats[3]
  else:n=stats['tested'];capped=bool(stats['capped']);legal=stats['legal']
  covered+=n
  if not capped:
   assert n==e.get('total',e.get('hi',0)-e.get('lo',0)),('ENTRY_COVERAGE',path,e)
 assert covered==x.get('covered',covered),('COVERED',path,covered,x.get('covered'))
 if backend=='main':
  assert A and fixed is not None
  assert x['total']==sum(independent_count(A,e['labels'],fixed)for e in x['census'])
  assert x['fulltotal']==sum(independent_count(A,e['labels'],[-1]*6)for e in x['census'])
 if backend in ['frame','name']:
  assert fixed is not None
  def labels(e):return e['labels']if backend=='frame'else[[r,1,0]for r in e['routes']]
  assert x['total']==sum(independent_count(27,labels(e),fixed)for e in x['census'])
  assert x['fulltotal']==sum(independent_count(27,labels(e),[-1]*6)for e in x['census'])
 if 'production_calls'in x:assert x['production_calls']==calls
 return dict(path=str(Path(path).relative_to(R)),production_calls=calls,warmup_calls=len(x.get('census',[]))if backend=='main'else(x['namings']if backend=='name'else 1),seconds=x.get('seconds'),covered=covered,total=x['total'],capped=x['capped'])

def main():
 clock('stage6_recount_before');start=time.monotonic();rows=[]
 # Immutable Stage0 source and binary pins; authenticated Eye SHA was performed
 # before Stage4, never imported as data by this recount.
 pins=read(R/'PINS.json')
 for path,h in pins['files'].items():
  p=Path(path)if path.startswith('/')else ROOT/path
  assert sha(p)==h,('SOURCE_PIN',path)
 for sr in read(R/'PILOT_SEAL.json')['outputs']:
  inp=read(R/sr['input']);r=audit(R/sr['output'],sr['output_sha256'],inp['A'],inp['fixed']);assert r['production_calls']==sr['production_calls'];r['stage']='pilot';rows.append(r)
 cells={x['cell']:x for x in read(R/'CELLS.json')['cells']}
 for p in sorted(R.glob('GATE_SEAL961_*.json')):
  ident=p.stem.removeprefix('GATE_SEAL961_');repaired=ident.startswith('R2_');ident=ident.removeprefix('R2_');c=cells[ident];seal=read(p)
  for sr in seal['outputs']:
   for k in ['input','answer']:assert sha(R/sr[k])==sr[k+'_sha256']
   r=audit(R/sr['output'],sr['output_sha256'],c['A'],[-1]*6);r['stage']='gate_source_R2'if repaired else'gate';rows.append(r)
 for c in read(R/'EYE_RESULTS.json').get('results',[]):
  for sr in c['outputs']:
   r=audit(R/sr['output'],sr['output_sha256'],c['A'],[-1]*6);r['stage']='eye_null'if sr['kind']=='NULL'else'eye_parent';rows.append(r)
 for p in list(R.glob('T2_PILOT_SEAL_*.json'))+list(R.glob('T2_GATE_SEAL_*.json'))+list(R.glob('T2_EYE_NULL_SEAL_*.json'))+list(R.glob('T2_MORE_GATE_SEAL_*.json'))+list(R.glob('T2_MORE_EYE_NULL_SEAL_*.json'))+list(R.glob('T2_H3O1_EYE_NULL_SEAL_*.json'))+list(R.glob('T2_OWNER_EYE_NULL_SEAL_*.json')):
  for sr in read(p)['outputs']:
   backend='name'if sr['cell']=='T1_CT'else'frame';r=audit(R/sr['output'],sr['output_sha256'],A=27,fixed=read(R/sr['input']).get('fixed',[-1]*6),backend=backend);r['stage']='t2_pilot'if p.name.startswith('T2_PILOT')else't2_gate'if p.name.startswith('T2_GATE')or p.name.startswith('T2_MORE_GATE')else't2_eye_null';rows.append(r)
 eye_rows=[]
 for name in ['T2_EYE_RESULTS.json','T2_MORE_EYE_RESULTS.json','T2_H3O1_EYE_RESULTS.json','T2_OWNER_EYE_RESULTS.json']:
  if(R/name).exists():eye_rows+=read(R/name).get('results',[])
 for c in eye_rows:
  for sr in c.get('outputs',[]):
   if sr['kind']!='EYE':continue
   r=audit(R/sr['output'],sr['output_sha256'],A=27,fixed=[-1]*6,backend='name'if c['cell']=='T1_CT'else'frame');r['stage']='t2_eye_parent';rows.append(r)
 # Derive development-call counts independently from the frozen test loops.
 replay=read(R/'REPLAY.json');controls=read(R/'ENGINE_EQUIVALENCE.json');compression=read(R/'GROUP_COMPRESSION.json')
 dev=[dict(stage='stage0_replay',production_calls=replay['production_calls']),dict(stage='base_and_layout_controls',production_calls=sum(2+sum(len(y['checks'])for y in x['layout_tests'])for x in controls['rows'])),dict(stage='group_compression_controls',production_calls=2*len(compression['rows']))]
 totals=collections.Counter()
 for x in rows+dev:totals[x['stage']]+=x['production_calls']
 assert len({x['path']for x in rows})==len(rows),'RECOUNT_DUPLICATE_SEARCH_OUTPUT'
 for p in(ROOT/'scripts').glob('dnam961_*.py'):ast.parse(p.read_text(),filename=str(p))
 write(R/'RECOUNT.json',dict(label='PASS',rows=rows,development=dev,by_stage=dict(totals),total_production_calls=sum(totals.values()),search_seconds_sum=sum(x['seconds']or 0 for x in rows),output_count=len(rows),source_pins_unchanged=True,rank_counts_independent=True,development_call_derivation='954replay shards;12alphabet/rule controls*(old+copied+10layout q probes);84group controls*2formats',scope='Every native production-key-search invocation, including zero-range framed950 calls. Every saved census/coverage entry sealed; main full/supplied rank counts independently recomputed. Warmup and reference physical checks counted separately, not silently treated as production searches. Search-seconds sum excludes development times and worker init/I/O, unlike conservativeMACHINE.jsonl.'))
 charge('stage6_independent_recount',time.monotonic()-start);clock('stage6_recount_checkpoint',production_calls=sum(totals.values()))
if __name__=='__main__':main()
