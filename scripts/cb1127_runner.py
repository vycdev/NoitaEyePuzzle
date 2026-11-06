"""Text adapter for the independently built single-process batch engine."""
from cb1127_common import *
def build():subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/cb1127_native.cpp'),'-o',str(G/'batch')],check=True)
def serialize_block(f,m,ct,jobs):
 f.write(f"{m['n']} {m['A']} {m['K']} {len(ct)}\n");f.write(' '.join(map(str,m['bank']))+'\n')
 for row in actions(m):f.write(' '.join(map(str,row))+'\n')
 for row in ct:f.write(str(len(row))+' '+' '.join(map(str,row))+'\n')
 f.write(str(len(jobs))+'\n')
 for job in jobs:
  f.write(f"{job['label']} {job.get('seconds',10)} {job.get('cap',10000000)}\n")
  for row in job.get('crib',[[] for _ in ct]):f.write(str(len(row))+' '+' '.join(map(str,row))+'\n')
  for key in ['naming','h']:
   v=job.get(key,[]);f.write(str(len(v))+' '+' '.join(map(str,v))+'\n')
def run_blocks(blocks,label):
 p=G/f'runs/{label}.txt';p.parent.mkdir(parents=True,exist_ok=True);out=p.with_suffix('.jsonl')
 with p.open('w') as f:
  f.write(str(len(blocks))+'\n')
  for m,ct,jobs in blocks:serialize_block(f,m,ct,jobs)
 before=time.perf_counter()
 with p.open() as f,out.open('w') as o:subprocess.run([str(G/'batch')],stdin=f,stdout=o,check=True)
 wall=time.perf_counter()-before;rows=[json.loads(s) for s in out.read_text().splitlines()];assert len(rows)==sum(len(j) for m,ct,j in blocks)
 for r in rows:r['complete_key_count']=sum(int(k['multiplicity']) for k in r['keys'])
 return rows,dict(input=pin(p),output=pin(out),wall_seconds=wall,calls=len(rows),native_seconds=sum(r['seconds'] for r in rows))
def expand(m,ct,r):
 out=set();seen=set(sum(ct,[]))
 for key in r['keys']:
  inv=key['inverse_naming'];h=key['h'];deck=[inv.index(s) for s in range(m['n'])];pt=decode(m,ct,deck,h);assert pt is not None and encrypt(m,pt,deck,h)==ct
  used=set(sum(pt,[]));freeg=[g for g in range(m['n']) if g not in seen];frees=[inv[g] for g in freeg];freea=[a for a in range(m['A']) if a not in used]
  for perm in itertools.permutations(frees):
   ii=inv[:]
   for g,s in zip(freeg,perm):ii[g]=s
   for hh in itertools.product(range(m['K']),repeat=len(freea)):
    hhh=h[:]
    for a,c in zip(freea,hh):hhh[a]=c
    out.add((tuple(ii),tuple(hhh)))
 assert len(out)==r['complete_key_count'],(len(out),r['complete_key_count'])
 return out

def canonical(m,ct,keys):
 """Canonicalize unused entries, retaining all observed key decisions."""
 out=set()
 for k in keys:
  inv=k['inverse_naming'];h=k['h'];deck=[inv.index(s) for s in range(m['n'])];pt=decode(m,ct,deck,h);assert pt is not None
  seen=set(sum(ct,[]));used=set(sum(pt,[]));ii=inv[:];hh=h[:];free=sorted(inv[g] for g in range(m['n']) if g not in seen)
  for g,s in zip([g for g in range(m['n']) if g not in seen],free):ii[g]=s
  for a in range(m['A']):
   if a not in used:hh[a]=0
  out.add((tuple(ii),tuple(hh)))
 return out
