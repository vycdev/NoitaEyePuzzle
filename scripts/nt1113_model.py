"""Pinned literal model and generators relocated to NAMETREE owned storage."""
from nt1113_common import *
defs(ROOT/'scripts/mc1109_models.py',{'fork','lcp','pattern','model','encrypt','synthetic'},globals())
MASK=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
COPIES=[(i,[54,57,60][i],j,[54,57,60][j],34)for i,j in itertools.combinations(range(3),2)]
COPIES +=[(i,50+2*(i-3),j,50+2*(j-3),34)for i,j in itertools.combinations(range(3,9),2)]
TREE=[(i,j,fork(i,j))for i in range(9)for j in range(i+1,9)]
FAMILIES=['LACED_SHUTTLE','CROSSING_WEFT','MATRIX_EJECT','COUNTERMATRIX','CREVASSE_LADDER','FIRN_FOLD','LOCK_CASCADE','BYPASS_SLUICE']
def inverse(naming):return[naming.index(g)for g in range(len(naming))]
def literal_decrypt(m,packet,inv):
 """Independent physical glyph-card arrays, no beam state or recurrence."""
 if sorted(inv)!=list(range(m['n'])):return None
 naming=inverse(inv);pt=[]
 for row in packet:
  cards=naming[:];plain=[]
  for glyph in row:
   rank=cards.index(glyph)
   if rank>=m['A']:return None
   plain.append(rank);u=m['actions'][rank%2];cards=[cards[s]for s in u]
  pt.append(plain)
 return pt
def beam(m,packet,width,label,language=True,supplied=None,truth=None,topk=5,timeout=600):
 inp=G/f'inputs/{label}.txt';out=G/f'outputs/{label}.json';trace=G/f'outputs/{label}.trace.jsonl'
 with inp.open('w')as f:
  f.write(' '.join(map(str,[m['n'],m['A'],len(packet),width,int(language),topk,int(supplied is not None),int(truth is not None)]))+'\n')
  for u in m['actions']:f.write(' '.join(map(str,u))+'\n')
  for row in packet:f.write(str(len(row))+' '+' '.join(map(str,row))+'\n')
  for inv in [supplied,truth]:
   if inv is not None:f.write(' '.join(map(str,inv))+'\n')
 subprocess.run([str(G/'namebeam'),str(inp),str(out),str(G/'tables/selector27.bin'),str(trace)],check=True,timeout=timeout)
 result=read(out);result.update(output=pin(out),trace=pin(trace),input=pin(inp))
 for r in result['top']:
  p=literal_decrypt(m,packet,r['inverse_naming']);assert p==r['plaintext'],'INDEPENDENT_DECRYPT_DISAGREEMENT'
  assert encrypt(m,p,inverse(r['inverse_naming']))==packet,'INDEPENDENT_REENCRYPT_DISAGREEMENT'
 return result

def tree(m,packet,label,cap=1000000,look=True,language=True,probes=0,seed=1,supplied=None,truth=None,topk=5,allnames=False,timeout=600):
 inp=G/f'inputs/{label}.txt';out=G/f'outputs/{label}.json'
 with inp.open('w')as f:
  f.write(' '.join(map(str,[m['n'],m['A'],len(packet),cap,int(look),int(language),topk,int(allnames),probes,seed,int(supplied is not None),int(truth is not None)]))+'\n')
  for u in m['actions']:f.write(' '.join(map(str,u))+'\n')
  for row in packet:f.write(str(len(row))+' '+' '.join(map(str,row))+'\n')
  for inv in [supplied,truth]:
   if inv is not None:f.write(' '.join(map(str,inv))+'\n')
 subprocess.run([str(G/'nametree'),str(inp),str(out),str(G/'tables/selector27.bin')],check=True,timeout=timeout)
 result=read(out);result.update(output=pin(out),input=pin(inp))
 for r in result['top']:
  assert literal_decrypt(m,packet,r['inverse_naming'])==r['plaintext']
  assert encrypt(m,r['plaintext'],inverse(r['inverse_naming']))==packet
 return result
