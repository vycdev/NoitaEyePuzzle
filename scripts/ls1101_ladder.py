"""Fresh four-book964 plants and descending KL ladder, synthetic only."""
from ls1101_common import *
from ls1101_geometry import equality_plan,input_plan,check
from ls1101_physical import physical
from ls1101_independent import encode,keyseed
from ls1101_benchmark import grade,LENGTHS
from ls1101_calls import call
import urllib.request
FORM=read(ROOT/'results/crib_rung_20261102/FORM.json')
def generate():
 assert read(R/'PILOT1101.json')['passed'];freeze=read(R/'LATENTSUPPORT1101.json');books=[];plants=[]
 topo=ast.literal_eval(next(n.value for n in ast.parse((ROOT/'scripts/jl964_source.py').read_text()).body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='TOPO' for t in n.targets)))
 builder=definitions(ROOT/'results/crib_rung_20261102/pins/sampler867.py',{'build_key'})['build_key']
 for i,bid in enumerate(freeze['fresh']['books']):
  assert clock('stage3_before_source',book=bid)<180*60-2400
  url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt';rawpath=G/'books'/f'pg{bid}.txt';rawpath.parent.mkdir(exist_ok=True)
  rawpath.write_bytes(urllib.request.urlopen(url,timeout=30).read());raw=rawpath.read_text(encoding='utf-8-sig')
  start=re.search(r'\*\*\* START OF .*?\*\*\*',raw);end=re.search(r'\*\*\* END OF .*?\*\*\*',raw)
  assert start and end and re.search(r'Language:\s*English\b',raw[:start.end()]),('PUBLIC_SOURCE_NOT_ENGLISH',bid)
  text=re.sub('[^a-z]+',' ',raw[start.end():end.start()].lower()).strip();assert len(text)>50000,('PUBLIC_SOURCE_TOO_SHORT',bid)
  norm=G/'books'/f'text{bid}.txt';norm.write_text(text);books.append(dict(book=bid,url=url,raw=pin(rawpath),normalized=pin(norm),characters=len(text)))
  ns=definitions(ROOT/'scripts/jl964_source.py',{'book','choose','context_groups','draw'},dict(G=G,FORM=FORM,equality_plan=equality_plan,CACHE={},BOOKIDS=[bid]*4,TOPO=topo))
  src=ns['draw'](0,freeze['fresh']['source_seeds'][i])
  if i==4:
   write(G/'wrong_crib_source.json',src);continue
  key=builder(freeze['fresh']['key_seeds'][i]);assert key==keyseed(freeze['fresh']['key_seeds'][i])
  rng=random.Random(freeze['fresh']['naming_seeds'][i]);a=rng.randrange(1,83);b=rng.randrange(83);key['D']=[(a*q+b)%83 for q in range(83)]
  cipher=physical(key,src['pt']);assert encode(key,src['pt'])==cipher and check(cipher)['passed']
  p=dict(id=f'plant{i}',N=83,A=27,K=3,cipher=cipher,tree=FORM['tree'],passages=FORM['passages'],full_size=True,solver_seed=freeze['fresh']['solver_seeds'][i],language='en',crib=src['pt'],fixed={});p['class_digest']=digest(input_plan(p))
  ap=G/'fresh_answers'/f'plant{i}.json';write(ap,dict(source=src,key=key,affine=[a,b],seeds=dict(source=freeze['fresh']['source_seeds'][i],key=freeze['fresh']['key_seeds'][i],naming=freeze['fresh']['naming_seeds'][i])))
  ip=G/'fresh_inputs'/f'plant{i}.json';write(ip,p)
  plants.append(dict(plant=i,book=bid,input=pin(ip),answer=pin(ap),true_origin=key['read'][0],wrong_origin=(key['read'][0]+1)%83))
 write(R/'SOURCES1101.json',dict(books=books,used_ids=[z['book'] for z in books]));write(R/'FRESH_PLANTS1101.json',dict(plants=plants,owner_gate_credit=0,blinding='Same-executor procedural input/answer separation; solver never reads answers, outputs sealed before grading. Not technical blinding and not an owner-rule gate.'))
 return plants

def main():
 clock('stage3_before');plants=generate();rows=[];recoveries={};times={};reached=[]
 for rung in ['P4','P2','P1']:
  reached.append(rung);tic=time.monotonic();local=[]
  for i,row in enumerate(plants):
   assert clock('stage3_before_call',rung=rung,plant=i)<180*60-620, 'Stage3 time limit'
   p=read(ROOT/row['input']['path']);true=p['crib'];p['crib']=[r[:n]+[-1]*(len(r)-n) for r,n in zip(true,LENGTHS[rung])];p['affine_prior']=True;p['cube']=dict(origin=row['true_origin'],path=[],depth=0);p['arm']=read(R/'PILOT1101.json')['chosen_arm']
   z,s=call(p,f'{rung}_plant{i}',600,'ladder');r=grade(p,z,s,ROOT/row['answer']['path']);r.update(rung=rung,plant=i,role='true');rows.append(r);local.append(r)
   write(R/'LADDER_CHECKPOINT1101.json',dict(rows=rows,reached=reached));assert z['status']!='UNSAT','TRUE_FRESH_PACKET_UNSAT'
   clock('stage3_call_checkpoint',rung=rung,plant=i,status=r['status'],seconds=r['seconds'])
  for role in ['wrong_crib','wrong_origin']:
   assert clock('stage3_before_null',rung=rung,role=role)<180*60-620,'Stage3 time limit'
   row=plants[0];p=read(ROOT/row['input']['path']);true=read(G/'wrong_crib_source.json')['pt'] if role=='wrong_crib' else p['crib']
   p['crib']=[r[:n]+[-1]*(len(r)-n) for r,n in zip(true,LENGTHS[rung])];p['affine_prior']=True;p['cube']=dict(origin=row['wrong_origin'] if role=='wrong_origin' else row['true_origin'],path=[],depth=0);p['arm']=read(R/'PILOT1101.json')['chosen_arm']
   z,s=call(p,f'{rung}_{role}',600,'ladder');r=grade(p,z,s);r.update(rung=rung,plant=0,role=role);rows.append(r)
   write(R/'LADDER_CHECKPOINT1101.json',dict(rows=rows,reached=reached))
   if role=='wrong_crib':assert z['status']!='SAT','Wrong crib returned a legal key; null rule fails.'
  recoveries[rung]=sum(r['status']=='RECOVERED' for r in local);times[rung]=time.monotonic()-tic
  write(R/'LADDER1101.json',dict(rows=rows,reached=reached,recoveries=recoveries,seconds_per_rung=times,owner_gate_credit=0,lowest_recovering_rung=next((r for r in reversed(reached) if recoveries[r]>=3),'FULLTEXT inherited1092')))
  clock('stage3_rung_checkpoint',rung=rung,recoveries=recoveries[rung],seconds=times[rung])
  if recoveries[rung]<3:break
 clock('stage3_checkpoint',recoveries=recoveries)
if __name__=='__main__':main()
