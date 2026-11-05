"""Fresh invented narrative and list records with disclosed opening joins."""
from oc1068_common import *
def render(genre,rng):
 pick=rng.choice
 places=['harbour','orchard','workshop','hillside','river','village','garden','quarry','meadow','forest','island','valley']
 things=['lantern','basket','compass','ribbon','ledger','vessel','parcel','mirror','hammer','bottle','spindle','tablet']
 qualities=['silver','wooden','broken','painted','narrow','yellow','quiet','little','polished','weathered','scarlet','woven']
 if genre=='PROSE':
  start=pick(['beyond the','beside the','under the','along the','above the','within the','across the','near the','before the','through the','outside the','behind the'])
  return f'{start} {pick(places)} {pick(["anna","elias","marta","jonas","helen","simon","agnes","tomas"])} {pick(["found","carried","noticed","opened","counted","lifted","followed","remembered"])} a {pick(qualities)} {pick(things)} while the {pick(["morning","evening","winter","summer","passing","distant"])} {pick(["rain","wind","light","cloud","bell","mist"])} {pick(["returned","faded","gathered","settled","rose","changed"])} and the road led towards the {pick(places)} where a friend waited with another {pick(things)} '
 if genre=='LIST':
  heading=pick(['catalogue of','register of','inventory of','first section','second section','third section','fourth section','ordered list of','index of','schedule of','record of','table of'])
  return f'{heading} {pick(qualities)} {pick(things)} {pick(["entries","items","specimens","records","objects","samples"])} first {pick(qualities)} {pick(things)} from the {pick(places)} second {pick(qualities)} {pick(things)} from the {pick(places)} third {pick(qualities)} {pick(things)} fourth {pick(qualities)} {pick(things)} end of section '
 raise ValueError(genre)
def crib(s):
 s=s[:20];assert len(s)==20
 v=[ABC[27].index(c) for c in s]
 return [v[:n] for n in SHAPE]
def base_template(books,a,seed):
 case=seed-1068100000;genre=books[0]['genre'];rng=random.Random(seed)
 header=read(G/'calibration_source_pool.json')[case]['truth']['text'][:20]
 pool=[render(genre,rng) for _ in range(200)]
 byfirst=collections.defaultdict(list)
 for s in pool:byfirst[s[0]].append(s)
 letters=sorted(byfirst)
 def tail(c=None):return (rng.choice(byfirst[c]) if c else '')+''.join(rng.choice(pool) for _ in range(6))
 def different(c,n):return rng.sample([x for x in letters if x!=c],n)
 main=(header[:2]+tail(different(header[2],1)[0]))[:24]
 rows=[(main+tail(c))[:n] for c,n in zip(rng.sample(letters,3),L[:3])]
 branches=different(header[5],2)
 lower={3:header[:5]+tail(branches[0]),5:header[:5]+tail(branches[1]),4:header[:9]+tail(different(header[9],1)[0])}
 for b,c in zip([6,7,8],rng.sample(letters,3)):lower[b]=header+tail(c)
 rows +=[lower[b][:L[b]] for b in range(3,9)]
 text=[[ABC[27].index(c) for c in row] for row in rows];framing(text)
 return text,dict(status='FRESH_TEMPLATE_WITH_DISCLOSED_FIXED_WIDTH_JOINS',genre=genre,seed=seed,second_header20=header,main24=main,joins=[2,5,9,20,24],scope='Prose/list vocabulary and exact20letter supplied header; fixed-width fragment joins condition the fork tree. Not unedited natural documents.')
def natural_builder():return dict(choose_text=base_template)
ns=dict(globals(),R=ROOT/'results/tied_faithful_1057_20261105')
definitions(ROOT/'scripts/tp1057_plants.py',{'geometry_graph'},ns);geometry_graph=ns['geometry_graph']
node=next(n for n in ast.parse((ROOT/'scripts/mt1053_plants.py').read_text()).body if isinstance(n,ast.FunctionDef) and n.name=='choose')
code=ast.unparse(node).replace('def choose(books, seed):','def choose(books, seed, margin=0):').replace('geometry_graph()','geometry_graph(margin)')
code=code.replace('windows = []', '''windows = []
    for r, loc in classes.items():
        fixed = {base[b][t] for b,t in loc if t < OPEN[b]}
        if len(fixed)>1: raise ValueError('Margin geometry conflicts with unchanged opening forks')
        if fixed: values[r] = next(iter(fixed))''')
code=code.replace('constrained_positions=363, classes=111','constrained_positions=sum(map(len, classes.values())), classes=len(classes)')
exec(compile(code,'unchanged1063_overlay1068','exec'),globals())
def main():
 assert read(R/'PUBLISHED1068.json')['reservations'];clock('stage1_generation_before')
 pools=[];seen=set()
 for i in range(8):
  genre='PROSE' if i<4 else 'LIST';rng=random.Random(1068120000+i);rows=[]
  while len(rows)<17:
   s=render(genre,rng)
   if s[:20] in seen:continue
   seen.add(s[:20]);rows.append(dict(text=s,prefix=s[:20],cr=crib(s)))
  pools.append(dict(case=i,genre=genre,truth=rows[0],wrong=rows[1:],seed=1068120000+i))
 write(G/'calibration_source_pool.json',pools);cases=[]
 for i,pool in enumerate(pools):
  genre=pool['genre'];rng=random.Random(1068130000+i);corpus=' '.join(render(genre,rng) for _ in range(500));bid=f'local1068_{i}';bp=G/f'books/A27_{bid}.txt';bp.write_text(corpus)
  text,source=choose([dict(book=bid,genre=genre)],1068100000+i,0)
  assert ''.join(ABC[27][v] for v in text[6][:20])==pool['truth']['prefix']
  rng=random.Random(1068110000+i);w=[rng.randrange(27),rng.randrange(27),0,0];q=list(range(83));rng.shuffle(q)
  ct=encrypt(w,q,text,27);framing(ct);assert decode_legal(w,q,ct,[[] for _ in ct],27)==text
  ip=G/f'inputs/plant{i}.json';ap=G/f'answers/plant{i}.json';write(ip,dict(a=27,n=83,ct=ct,cr=[row[:n] for row,n in zip(text,SHAPE)]));write(ap,dict(w=w,q=q,text=text,source=source))
  cases.append(dict(case=i,genre=genre,packet=pin(ip),answer=pin(ap),corpus=pin(bp),source_seed=1068100000+i,key_seed=1068110000+i))
 write(R/'PLANTS1068.json',dict(cases=cases,all_draws_retained=True,margin=0,copies=18,builder=pin(ROOT/'scripts/an1063_plants.py'),pool=pin(G/'calibration_source_pool.json'),fresh_sources=True,source_law='Locally authored narrative/list recipes with conditioned fork joins and unchanged1063 copied-passage overlay'))
 clock('stage1_generation_complete',plants=8)
if __name__=='__main__':main()
