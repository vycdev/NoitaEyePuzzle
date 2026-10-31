"""Exact catalogue benchmark construction from named synthetic receipts."""
import shutil
from run753 import *
def setup():
 pins=read('COPY_PINS.json');index=[];repo=ROOT.parents[1]
 def cp(src,dst):
  p=ROOT/dst;p.parent.mkdir(parents=True,exist_ok=True)
  if not p.exists():shutil.copyfile(src,p)
  assert digest(src)==digest(p);pins.append(dict(source=str(src.relative_to(repo)),copy=dst,sha256=digest(p),bytes=p.stat().st_size))
 def add(tag,base,output,inputpath=None):
  dst=f'generated/solver/packet{tag}.input.json';cp(base/(inputpath or f'generated/solver/packet{tag}.input.json'),dst)
  out=json.loads((base/output).read_text());assert out['complete'];ref=canonical(out);save(f'generated/references/witness{tag}.json',out);save(f'generated/references/bench{tag}.json',ref);p=read(dst)
  index.append(dict(tag=tag,A=p['params']['a'],N=p['params']['n'],L=sum(p['params']['lengths']),classes=len(ref['classes']),reference=f'generated/references/bench{tag}.json',input_sha256=digest(ROOT/dst),historical_output=str((base/output).relative_to(repo))))
 base=repo/'results/discovery_runtime_cost_20261030'
 for tag in range(463000000,463000012):add(tag,base,f'generated/solver/direct_tiny_{tag}.output.json')
 for r in read('STAGE1_ROWS.json'):
  if r.get('complete'):
   out=read(r['output']);save(f'generated/references/witness{r["tag"]}.json',out);save(f'generated/references/bench{r["tag"]}.json',canonical(out));index.append(dict(tag=r['tag'],A=r['A'],N=r['N'],L=r['L'],classes=r['classes'],reference=f'generated/references/bench{r["tag"]}.json',input_sha256=r['input_sha256'],historical_output=r['output']))
 base=repo/'results/first_class_ladder_20261030'
 for cell in ['D1','D2']:
  for r in json.loads((base/(cell+'_ROWS.json')).read_text()):
   if r['complete']:add(r['tag'],base,r['output'])
 base=repo/'results/discovery_runtime_cost_20261030'
 for r in json.loads((base/'N9_SAVED_ROWS.json').read_text()):
  if r.get('complete'):add(r['tag'],base,r['output'])
 save('COPY_PINS.json',pins);save('BENCH.json',dict(rows=index,count=len(index),A_ge4=sum(x['A']>=4 for x in index),label='BENCH_THIN' if sum(x['A']>=4 for x in index)<4 else 'BENCH_A4_PRESENT',order='tiny12, complete Stage1 in frozen cell order, D1,D2, complete saved744 N9'))
 return index

def verify(method,deadline):
 rows=[];result='PASS'
 for b in read('BENCH.json')['rows']:
  now=clock(method+'_bench_check');remaining=deadline-time.monotonic()
  if remaining<5:result='INCOMPLETE_TIME';break
  try:r=run(b['tag'],f'bench_{method}_{b["tag"]}',min(120,remaining-1),'bench',method)
  except Exception as e:
   rows.append(dict(tag=b['tag'],status='BENCH_ERROR',error=str(e)));result='BENCH_ERROR';break
  if not r.get('output'):
   rows.append(r);result='INCOMPLETE_TIME';break
  out=read(r['output']);ref=read(b['reference']);actual=canonical(out)
  expected_texts={tuple(v['plaintext']) for v in ref['classes']};got_texts={tuple(v['plaintext']) for v in actual['classes']}
  if out.get('bench_witness_unsat'):result='KILLED_LEGAL_KEY_EXCLUDED'
  elif not got_texts<=expected_texts:result='KILLED_EXTRA_CLASS'
  elif out['complete'] and actual!=ref:result='KILLED_CATALOGUE_MISMATCH'
  elif not out['complete']:result='INCOMPLETE_CAP'
  r['identity']=actual==ref;rows.append(r);save(f'BENCH_{method}.json',dict(method=method,status='RUNNING',rows=rows))
  if result!='PASS':break
 save(f'BENCH_{method}.json',dict(method=method,status=result,rows=rows,bench_count=len(read('BENCH.json')['rows']),checkpoint=clock(method+'_bench_checkpoint')))
 return result,rows
