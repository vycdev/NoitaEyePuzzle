"""1053 copied-passage construction with frozen symmetric copy margins."""
from tp1057_common import *
import urllib.request,unicodedata
definitions(ROOT/'scripts/rt1052_sources.py',{'normalize','fetch'},globals())
def natural_builder():
 ns=dict(globals());definitions(ROOT/'scripts/gp1040_plants.py',{'pool','groups','branches','triple_options','choose_text'},ns);return ns
def prepare(role):
 clock('sources_'+role+'_before');res=read(R/'RESERVATIONS1057.json');hashes=set(read(G/'freshness_inventory.json')['hashes']);books=[];reject=[]
 for b in res['books']:
  if b['role']!=role:continue
  try:
   z=fetch(b['book'],27);assert not({z['raw_sha256'],z['normalized_sha256'],z['collapsed_sha256']}&hashes),'reused source hash'
  except(OSError,UnicodeError,AssertionError)as e:reject.append(dict(book=b['book'],error=str(e)));continue
  books.append(z);print('source',role,b['book'],z['title'],flush=True)
  if len(books)==4:break
 write(R/('SOURCES_'+role.upper()+'1057.json'),dict(books=books,rejects=reject,role=role,before_any_role_plant=True));assert len(books)>=2,('fresh source construction',role,reject)
 clock('sources_'+role+'_checkpoint',books=[b['book']for b in books]);return books
def geometry_graph(margin):
 parent=list(range(sum(L)))
 def root(i):
  while parent[i]!=i:parent[i]=parent[parent[i]];i=parent[i]
  return i
 def union(a,b):parent[root(b)]=root(a)
 maps=[]
 for raw in read(R/'GEOMETRY1057.json')['passages']:
  h=dict(raw);left=min(margin,h['start'],h['other_start']);right=min(margin,L[h['i']]-h['end'],L[h['j']]-h['other_end'])
  h.update(start=h['start']-left,other_start=h['other_start']-left,end=h['end']+right,other_end=h['other_end']+right,length=h['length']+left+right);maps.append(h)
  for k in range(h['length']):union(OFF[h['i']]+h['start']+k,OFF[h['j']]+h['other_start']+k)
 occ=collections.defaultdict(list)
 for b,n in enumerate(L):
  for t in range(n):occ[root(OFF[b]+t)].append((b,t))
 return maps,root,{r:v for r,v in occ.items()if len(v)>1}
# Preserve the1053 overlay loop, source draws and disclosed seams. Only geometry
# size assertions and compulsory opening values change for margin extensions.
src=ast.parse((ROOT/'scripts/mt1053_plants.py').read_text());node=next(n for n in src.body if isinstance(n,ast.FunctionDef)and n.name=='choose')
code=ast.unparse(node).replace('def choose(books, seed):','def choose(books, seed, margin=0):').replace('geometry_graph()','geometry_graph(margin)')
code=code.replace('windows = []', '''windows = []
    for r, loc in classes.items():
        fixed = {base[b][t] for b,t in loc if t < OPEN[b]}
        if len(fixed)>1: raise ValueError('Margin geometry conflicts with unchanged opening forks')
        if fixed: values[r] = next(iter(fixed))''')
code=code.replace('constrained_positions=363, classes=111','constrained_positions=sum(map(len, classes.values())), classes=len(classes)')
exec(compile(code,'unchanged1053_overlay_with_margin','exec'),globals())
def main():
 clock('stage1_before');books=prepare('development');rows=[]
 for mi,m in enumerate([0,6,12]):
  for i in range(2):
   seed=1057100000+mi*100+i;tag=f'dev_m{m}_{i}'
   try:text,source=choose(books,seed,m)
   except(ValueError,AssertionError)as e:
    rows.append(dict(margin=m,case=i,construction='FAILED_FIXED_GEOMETRY',reason=str(e),source_seed=seed));write(R/'DEV_SEAL1057.json',dict(cases=rows,before_tie_detection=True));continue
   rng=random.Random(1057200000+mi*100+i);w=[rng.randrange(27),rng.randrange(27),0,0];q=list(range(83));rng.shuffle(q);ct=encrypt(w,q,text,27);framing(ct)
   ip=G/f'inputs/{tag}.json';ap=G/f'answers/{tag}.json';write(ip,dict(n=83,a=27,ct=ct,cr=[r[:n]for r,n in zip(text,SHAPE)]));write(ap,dict(w=w,q=q,text=text,source=source));assert decode_legal(w,q,ct,[[]for _ in ct],27)==text
   rows.append(dict(margin=m,case=i,construction='BUILT',input=pin(ip),answer=pin(ap),source_seed=seed,key_seed=1057200000+mi*100+i));write(R/'DEV_SEAL1057.json',dict(cases=rows,before_tie_detection=True));clock('stage1_development_built',margin=m,case=i)
if __name__=='__main__':main()
