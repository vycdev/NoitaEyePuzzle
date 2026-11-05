"""Fresh toy genre records, not quotations or factual catalogue claims."""
from m83_1067_common import *
GENRES=['BLAZON','ARTIC','JUGGLE','CRYSTAL']
NUM=['zero','one','two','three','four','five','six','seven','eight','nine','ten','eleven','twelve']
def render(genre,rng):
 def pick(xs):return rng.choice(xs)
 if genre=='BLAZON':
  head=pick(['field','shield','banner','arms','crest','quarter','bearing','standard'])
  color=pick(['argent','azure','gules','or','sable','vert','purpure','ermine'])
  beast=pick(['lion','raven','serpent','eagle','stag','wolf','swan','dragon','fox','horse','otter','hare'])
  pose=pick(['rampant','passant','displayed','regardant','couchant','guardant','rising','sejant'])
  return f'{head} {color} a {beast} {pose} border {pick(["silver","gold","black","red","green","blue"])} charge {pick(["star","moon","sun","key","ring","crown"])} above {pick(NUM[1:])} {beast} repeat {head} {color} end of bearing '
 if genre=='ARTIC':
  head=pick(['repeat','contrast','speak','sound','voice','read','compare','practice'])
  pair=pick(['pat bat','pit bit','coat goat','fan van','sip zip','thin then','cap cab','rice rise','seal zeal','ten den','tame dame','fine vine','back bag','pick pig','tuck tug','seat seed','tie die','curl girl','fast vast','safe save'])
  order=pick(['slowly','softly','clearly','once','twice','again','aloud','in turn'])
  return f'{head} {pair} {order} {pick(["left","right","first","next"])} voice {pick(["open","close","raise","lower"])} lips {pick(["long","short","clear","soft"])} sound {pair} {pick(NUM[1:])} times then {pair} end of drill '
 if genre=='JUGGLE':
  head=pick(['throw','catch','pattern','cycle','beat','hold','pass','hand'])
  seq=' '.join(pick(NUM)for _ in range(7))
  return f'{head} {seq} {pick(["left","right"])} hand {pick(["high","low","inside","outside"])} catch then {pick(NUM)} {pick(NUM)} {pick(NUM)} swap hands repeat from {pick(["first","next","last"])} beat end of pattern '
 if genre=='CRYSTAL':
  head=pick(['face','axis','plane','zone','habit','prism','index','normal'])
  adj=pick(['basal','axial','polar','oblique','normal','lateral','upper','lower','front','rear','left','right'])
  seq=' '.join(pick(['minus '+v for v in NUM[1:]]+NUM)for _ in range(4))
  return f'{head} {adj} {seq} axis {pick(["alpha","beta","gamma"])} face {pick(["upper","lower","front","rear"])} {pick(NUM)} zone {pick(NUM)} {pick(NUM)} repeat plane {adj} end of record '
 raise ValueError(genre)
def entry(s,ident):
 s=s[:24];assert len(s)==24
 v=[ABC[27].index(c)for c in s]
 return dict(id=ident,prefix=s,cr=[v,v]+[[]for _ in range(7)])
def duplicate_prefixes():
 pins=read(R/'PINS1067.json');out=set()
 def walk(x):
  if isinstance(x,dict):
   if 'prefixes'in x and len(x['prefixes'])>=2 and len(x['prefixes'][0])>=24:out.add(x['prefixes'][0][:24])
   if 'cr'in x and x['cr'] and len(x['cr'][0])>=24:out.add(''.join(ABC[27][v]for v in x['cr'][0][:24]))
   for v in x.values():walk(v)
  elif isinstance(x,list):
   for v in x:walk(v)
 for p in pins['files']:
  if p['role']in ['entries','1013_menu_duplicate_filter_only']:walk(read(p['path']))
 return out

def menus():
 clock('stage2_menu_build_before');old=duplicate_prefixes();receipts=[]
 for gi,genre in enumerate(GENRES):
  rng=random.Random(1067130000+gi);seen=set(old);rows=[];dropped=collections.Counter();trials=0
  # Output order and all role splits are fixed before encrypting any plant.
  while len(rows)<2116 and trials<100000:
   s=render(genre,rng);trials+=1;p=s[:24]
   if p in seen:dropped['old_menu'if p in old else'within_genre']+=1;continue
   seen.add(p);rows.append(dict(text=s,**entry(s,f'{genre}:{len(rows)}')))
  assert len(rows)==2116,(genre,len(rows))
  groups=dict(real=rows[:1024],eye_decoy=rows[1024:2048],cal_decoy=rows[2048:2112],plants=rows[2112:2116])
  for role,data in groups.items():write(G/f'{genre}_{role}.json',data)
  receipts.append(dict(candidate=genre,seed=1067130000+gi,trials=trials,dropped=dict(dropped),roles={role:pin(G/f'{genre}_{role}.json')for role in groups}))
 write(R/'MENUS1067.json',dict(genre_menus=receipts,old_duplicate_prefixes=len(old),disjoint_role_prefixes=True,grammar=pin(ROOT/'scripts/m83_1067_templates.py'),not_exhaustive_source_claim=True))
 clock('stage2_menu_build_complete',genres=4,real_entries=4096)

# Keep the1063 margin-zero copied-passage overlay verbatim. Its natural base
# callback receives same-genre template fragments instead of book clauses.
def base_template(books,a,seed):
 genre=books[0]['genre'];gi=GENRES.index(genre);ci=seed-1067100000-gi*100
 rng=random.Random(seed);s=read(G/f'{genre}_plants.json')[ci]['text'];pool=[render(genre,rng)for _ in range(200)]
 fragments=[v for row in pool for v in row.split()if len(v)>=2]
 byfirst=collections.defaultdict(list)
 for word in fragments:byfirst[word[0]].append(word+' ')
 letters=sorted(byfirst);assert len(letters)>=5
 def tail(c=None):
  return (rng.choice(byfirst[c])if c else '')+' '.join(rng.choice(fragments)for _ in range(50))
 # Exact historical opening tree using explicit fixed-width fragment joins.
 # This conditions the grammar at joins; it is not an unedited document law.
 main=s[:24];endletters=rng.sample(letters,3)
 rows=[(main+tail(c))[:n]for c,n in zip(endletters,L[:3])]
 other=rng.choice([v for v in letters if v!=main[2]])
 lower=main[:2]+tail(other);stem5=lower[:5]
 branch=rng.sample(letters,3);deepstem=(stem5+tail(branch[0]))[:20]
 lowerrows={3:stem5+tail(branch[1]),5:stem5+tail(branch[2])}
 nine=deepstem[:9];different=rng.choice([v for v in letters if v!=deepstem[9]])
 lowerrows[4]=nine+tail(different)
 for b,c in zip([6,7,8],rng.sample(letters,3)):lowerrows[b]=deepstem+tail(c)
 rows +=[lowerrows[b][:L[b]]for b in range(3,9)]
 text=[[ABC[27].index(c)for c in row]for row in rows];framing(text)
 return text,dict(status='GENRE_TEMPLATE_WITH_DISCLOSED_FIXED_WIDTH_JOINS',genre=genre,seed=seed,main24=main,joins=[2,5,9,20,24],scope='Every fragment from the same invented genre grammar; fixed-width joins condition exact fork lengths. No claim of uninterrupted prose or full ciphertext-mask generation.')
def natural_builder():return dict(choose_text=base_template)
ns=dict(globals(),R=ROOT/'results/tied_faithful_1057_20261105')
definitions(ROOT/'scripts/tp1057_plants.py',{'geometry_graph'},ns);geometry_graph=ns['geometry_graph']
node=next(n for n in ast.parse((ROOT/'scripts/mt1053_plants.py').read_text()).body if isinstance(n,ast.FunctionDef)and n.name=='choose')
code=ast.unparse(node).replace('def choose(books, seed):','def choose(books, seed, margin=0):').replace('geometry_graph()','geometry_graph(margin)')
code=code.replace('windows = []', '''windows = []
    for r, loc in classes.items():
        fixed = {base[b][t] for b,t in loc if t < OPEN[b]}
        if len(fixed)>1: raise ValueError('Margin geometry conflicts with unchanged opening forks')
        if fixed: values[r] = next(iter(fixed))''')
code=code.replace('constrained_positions=363, classes=111','constrained_positions=sum(map(len, classes.values())), classes=len(classes)')
exec(compile(code,'unchanged1063_overlay_1067_genre_callback','exec'),globals())
def plants():
 assert read(R/'PUBLISHED1067.json')['reservations'];clock('stage2_plants_before');cases=[]
 for gi,genre in enumerate(GENRES):
  rng=random.Random(1067140000+gi);corpus=' '.join(render(genre,rng)for _ in range(500));bp=G/f'books/A27_local_{genre}.txt';bp.write_text(corpus)
  books=[dict(book=f'local_{genre}',genre=genre,locally_authored_template=True)]
  for i in range(4):
   seed=1067100000+gi*100+i;text,source=choose(books,seed,0);rng=random.Random(1067110000+gi*100+i);w=[rng.randrange(27),rng.randrange(27),0,0];q=list(range(83));rng.shuffle(q)
   ct=encrypt(w,q,text,27);framing(ct);assert decode_legal(w,q,ct,[[]for _ in ct],27)==text
   p=dict(a=27,n=83,ct=ct,cr=[row[:n]for row,n in zip(text,SHAPE)])
   ip=G/f'inputs/{genre}_plant{i}.json';ap=G/f'answers/{genre}_plant{i}.json';write(ip,p);write(ap,dict(w=w,q=q,text=text,source=source))
   cases.append(dict(candidate=genre,case=i,packet=pin(ip),answer=pin(ap),source_seed=seed,key_seed=1067110000+gi*100+i,genre_source=pin(bp)))
 write(R/'PLANTS1067.json',dict(cases=cases,all_draws_retained=True,builder='1063 margin-zero copy overlay with explicitly disclosed same-genre fixed-width template base callback',no_book_ids_used=True))
 clock('stage2_plants_complete',cases=16)
if __name__=='__main__':globals()[sys.argv[1]]()
