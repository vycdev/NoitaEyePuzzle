"""Fresh public sources and the unchanged1063 margin-zero plant builder."""
from ac1066_common import *
definitions(ROOT/'scripts/rt1052_sources.py',{'normalize','fetch'},globals())
definitions(ROOT/'scripts/tp1057_plants.py',{'natural_builder'},globals())
ns=dict(globals(),R=ROOT/'results/tied_faithful_1057_20261105')
definitions(ROOT/'scripts/tp1057_plants.py',{'geometry_graph'},ns);geometry_graph=ns['geometry_graph']
# Exact builder extraction code from1063, changing only task paths and seeds.
node=next(n for n in ast.parse((ROOT/'scripts/mt1053_plants.py').read_text()).body if isinstance(n,ast.FunctionDef)and n.name=='choose')
code=ast.unparse(node).replace('def choose(books, seed):','def choose(books, seed, margin=0):').replace('geometry_graph()','geometry_graph(margin)')
code=code.replace('windows = []','''windows = []
    for r, loc in classes.items():
        fixed = {base[b][t] for b,t in loc if t < OPEN[b]}
        if len(fixed)>1: raise ValueError('Margin geometry conflicts with unchanged opening forks')
        if fixed: values[r] = next(iter(fixed))''')
code=code.replace('constrained_positions=363, classes=111','constrained_positions=sum(map(len, classes.values())), classes=len(classes)')
exec(compile(code,'unchanged1063_margin0_builder1066','exec'),globals())
def prepare():
 clock('stage1_sources_before');r=read(R/'RESERVATIONS1066.json');inv=read(G/'freshness_1066_inventory.json');hashes=set(inv['hashes']);selected=[];reject=[]
 for role,n in [('plant_candidate',4),('decoy_candidate',16)]:
  for candidate in r['books']:
   if candidate['role']!=role:continue
   try:
    b=fetch(candidate['book'],27);hs={b['raw_sha256'],b['normalized_sha256'],b['collapsed_sha256']};assert not hs&hashes,'source hash reused'
   except(OSError,UnicodeError,AssertionError)as e:reject.append(dict(book=candidate['book'],error=str(e)));continue
   b['role']=role;b['used']=True;selected.append(b);hashes.update(hs);print('selected public source',role,b['book'],flush=True)
   write(R/'SOURCES1066.json',dict(books=selected,rejects=reject,source_only_before_plants=True))
   if sum(b['role']==role for b in selected)==n:break
  assert sum(b['role']==role for b in selected)==n,('fresh source count',role,reject)
 clock('stage1_sources_complete',books=len(selected));return selected

def generate():
 books=prepare();pb=[b for b in books if b['role']=='plant_candidate'];cases=[]
 for folder,seal in [('tied_faithful_1057_20261105','PILOT_INPUT_SEAL1057.json'),('anneal48_1063_20261105','DEVELOPMENT_INPUT_SEAL1063.json')]:
  for c in read(ROOT/'results'/folder/seal)['cases']:
   if c['kind']=='plant':cases.append(dict(name=f'exposed_{folder.split("_")[0]}_{c["case"]}',packet=c['packet'],answer=c['answer'],fresh=False))
 assert len(cases)==8
 clock('stage1_fresh_generation_before')
 for i in range(4):
  text,source=choose(pb,1066100000+i,0);rng=random.Random(1066110000+i);w=[rng.randrange(27),rng.randrange(27),0,0];q=list(range(83));rng.shuffle(q);ct=encrypt(w,q,text,27);framing(text);framing(ct);assert decode_legal(w,q,ct,[[]for _ in ct],27)==text
  ip=G/f'inputs/fresh{i}.json';ap=G/f'answers/fresh{i}.json';write(ip,dict(n=83,a=27,ct=ct,cr=[row[:n]for row,n in zip(text,SHAPE)]));write(ap,dict(w=w,q=q,text=text,source=source));cases.append(dict(name=f'fresh{i}',packet=pin(ip),answer=pin(ap),fresh=True,source_seed=1066100000+i,key_seed=1066110000+i))
  clock('stage1_fresh_generated',case=i)
 decoy_books=[b for b in books if b['role']=='decoy_candidate'];decoys=[];eye_decoys=[]
 for bi,b in enumerate(decoy_books):
  corpus=Path(b['normalized']['path']).read_text();starts=[m.end()for m in re.finditer(' ',corpus)if m.end()+64<len(corpus)];rng=random.Random(1066120000+bi);rng.shuffle(starts)
  assert len(starts)>=44
  for i in range(12):
   at=starts[i];s=corpus[at:at+24];v=[ABC[27].index(c)for c in s];decoys.append(dict(plant=i,book=b['book'],offset=at,prefixes=[s,s]+['']*7,cr=[v,v]+[[]for _ in range(7)],source_seed=1066120000+bi))
  for k in range(32):
   at=starts[12+k];s=corpus[at:at+24];v=[ABC[27].index(c)for c in s];eye_decoys.append(dict(book=b['book'],offset=at,prefixes=[s,s]+['']*7,cr=[v,v]+[[]for _ in range(7)],source_seed=1066120000+bi))
 assert len(decoys)==192 and len(eye_decoys)==512
 write(G/'calibration_decoys.json',decoys);write(G/'eye_decoys_A27.json',eye_decoys)
 write(R/'PLANTS1066.json',dict(cases=cases,all_draws_retained=True,fresh_plants=4,exposed_plants=8,builder=pin(ROOT/'scripts/an1063_plants.py'),margin=0,calibration_decoys=pin(G/'calibration_decoys.json'),eye_decoys=pin(G/'eye_decoys_A27.json'),decoy_books_disjoint_from_plants=True,per_plant_decoy_books=16,source_selection='First4/16 language-length-hash-valid reserved sources; no plant outcomes used.'))
 clock('stage1_generation_complete');return cases
if __name__=='__main__':generate()
