"""Fresh synthetic puzzle packets using the unchanged1181 structural source law.

Proper source-root coloring,0.8uniform+0.2fresh public-book character weights,
physical fork/mask/no-repeat/flatness repair. Source selection never uses the
legality decoder, recovery grade, language score or copy-core score.
"""
from fs1182_common import *
COPIES=[(i,54+3*i,j,54+3*j,34) for i,j in itertools.combinations(range(3),2)]+[(i,50+2*(i-3),j,50+2*(j-3),34) for i,j in itertools.combinations(range(3,9),2)]
base_union=union_geometry

def union_geometry():return base_union(copies=COPIES)
def key_draw(name,seed):
 sigma=list(range(83));random.Random(seed^0x11810000).shuffle(sigma);return dict(sigma=sigma)
def encode(name,key,pt):return physical(name,key,pt)
def measures(ct):
 counts=collections.Counter(sum(ct,[]));forks=[next((t for t,(a,b) in enumerate(zip(ct[i],ct[j])) if a!=b),min(L[i],L[j])) for i,j,f in TREE]
 return dict(lengths=list(map(len,ct)),forks=forks,mask49=[a==b for a,b in zip(ct[0][:49],ct[1][:49])],all83=len(counts)==83,no_doubles=not any(a==b for row in ct for a,b in zip(row,row[1:])),flat=max(counts.values())<=35 and 83/1027*sum(v*v for v in counts.values())-1027<=180),None

def contract(m):return dict(lengths=m['lengths']==L,forks=m['forks']==[f for i,j,f in TREE],mask49=m['mask49']==MASK,all83=m['all83'],no_doubles=m['no_doubles'],flat=m['flat'])

# Copy the single requested public structural source routine, replacing only
# task-local source metadata names. No import writes another task's artifacts.
path=ROOT/'scripts/m102_1181_admission_v3.py';node=next(n for n in ast.parse(path.read_text()).body if isinstance(n,ast.FunctionDef) and n.name=='construct');source=ast.get_source_segment(path.read_text(),node);source=source.replace(" if name in PORT:return v2.construct(name,seed,seconds,output)\n",'').replace("SOURCES1181.json","SOURCES1182.json").replace("['books']","['rows']");exec(compile(source,str(path),'exec'))

def null_packet(name,key,pt):
 data=FINITE[name];rows=[]
 for b,row in enumerate(pt):
  state=0;ans=[]
  for t,a in enumerate(row):
   if t in (0,28,36,ALIGN[b]):state=0
   x=data['emit'][state][a];state=data['next'][state][a];ans.append(key['sigma'][x if t<49 else (x+7*b)%83])
  rows.append(ans)
 return rows
if __name__=='__main__':
 sp=read(sys.argv[1]);result,plant=construct(**sp)
 if plant is not None:
  plant['matched_null_ciphertext']=null_packet(plant['name'],plant['key'],plant['plaintext']);write(sp['output'],plant)
 write(sys.argv[2],result)
