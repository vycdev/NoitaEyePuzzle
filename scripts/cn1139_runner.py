"""Single serial origin-set consumer; independent calls share immutable topology only."""
from cn1139_common import *
def build():
 subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/cn1139_native.cpp'),'-o',str(G/'batch')],check=True)
def serialize_block(f,m,ct,jobs,origin=True):
 f.write(f"{m['n']} {m['A']} "+('2 ' if origin else '')+f"{len(ct)}\n")
 if origin:f.write(' '.join(map(str,range(m['A'])))+'\n')
 for row in m['actions']:f.write(' '.join(map(str,row))+'\n')
 for row in ct:f.write(str(len(row))+' '+' '.join(map(str,row))+'\n')
 f.write(str(len(jobs))+'\n')
 for j in jobs:
  assert re.fullmatch(r'[A-Za-z0-9_]+',j['label'])
  f.write(f"{j['label']} {j.get('seconds',10)} {j.get('cap',10000000)}"+('' if origin else f" {int(j.get('look',True))} {int(j.get('naming') is not None)}")+'\n')
  for row in j.get('crib',[[] for _ in ct]):f.write(str(len(row))+' '+' '.join(map(str,row))+'\n')
  if origin:
   v=j.get('naming',[]);f.write(str(len(v))+' '+' '.join(map(str,v))+'\n0\n')
  elif j.get('naming') is not None:f.write(' '.join(map(str,j['naming']))+'\n')
def run_blocks(blocks,label,deadline=None,allow_partial=False,origin=True):
 p=G/f'runs/{label}.txt';p.parent.mkdir(parents=True,exist_ok=True);out=p.with_suffix('.jsonl')
 before=time.perf_counter()
 with p.open('w') as f:
  f.write(f'{int(origin)}\n{len(blocks)}\n')
  for m,ct,jobs in blocks:serialize_block(f,m,ct,jobs,origin)
 interrupted=False
 with p.open() as f,out.open('w') as o:
  try:subprocess.run([str(G/'batch')],stdin=f,stdout=o,check=True,timeout=None if deadline is None else max(.001,deadline-time.perf_counter()))
  except subprocess.TimeoutExpired:
   if not allow_partial:raise
   interrupted=True
 rows=[];lines=out.read_text().splitlines();offset=0
 for m,ct,jobs in blocks:
  factor=math.factorial(m['n']-len(set(sum(ct,[]))))
  for j in jobs:
   if offset>=len(lines):break
   try:r=json.loads(lines[offset])
   except json.JSONDecodeError:
    assert interrupted and offset==len(lines)-1;break
   assert r['label']==j['label'];assert r['seconds']<=j.get('seconds',10)+.1,'BUDGET_OVERSHOOT'
   for k in r['keys']:
    if origin:assert k['h']==[a%2 for a in range(m['A'])]
    k.pop('h',None);k.pop('multiplicity',None)
   r['complete_key_count']=len(r['keys'])*factor;r['multiplicity']=str(factor);rows.append(r);offset+=1
 expected=sum(len(j) for m,ct,j in blocks);assert len(rows)==expected or allow_partial and interrupted
 result=G/f'runs/{label}_parsed.json';write(result,rows)
 return rows,dict(input=pin(p),output=pin(out),parsed=pin(result),wall_seconds=time.perf_counter()-before,native_seconds=sum(r['seconds'] for r in rows),expected_calls=expected,calls=len(rows),interrupted=interrupted,origin=origin)
def expand(m,ct,result):
 observed=set(sum(ct,[]));out=set()
 for k in result['keys']:
  inv=k['inverse_naming'];freeg=[g for g in range(m['n']) if g not in observed];frees=[inv[g] for g in freeg]
  for perm in itertools.permutations(frees):
   x=inv[:]
   for g,s in zip(freeg,perm):x[g]=s
   out.add(tuple(x))
 assert len(out)==result['complete_key_count'];return out
