import sys;sys.dont_write_bytecode=True
from fcl1041_common import *
from fcl1041_physical import brute,enc,dec
from fcl1041_nulls import null

def independent(name,p):
 ip=G/'inputs'/(name+'.in');op=G/'outputs'/(name+'.jsonl');assert not op.exists()
 z=[p['n'],p['a'],len(p['ct']),0,60,1041120000,0]
 for d in p['dom']:z.extend([len(d),*d])
 z+=p['q']
 for c,k in zip(p['ct'],p['cr']):z.extend([len(c),len(k),*c,*k])
 ip.write_text(' '.join(map(str,z))+'\n');began=time.monotonic()
 with ip.open()as fi,op.open('w')as fo:subprocess.run([str(G/'independent'),'-'],stdin=fi,stdout=fo,check=True,timeout=90)
 rows=[json.loads(x)for x in op.read_text().splitlines()];summary=rows[-1];ids=sorted(x[0]for x in rows[0]['rows'])
 assert summary['keyword_visits']==math.prod(map(len,p['dom']))and summary['status']=='CENSUS_COMPLETE'and not summary['keys']
 rec=dict(name=name,engine='independent',input=pin(ip),output=pin(op),summary=summary,survivor_ids=ids,wall_seconds=time.monotonic()-began)
 with (G/'CALLS1041.jsonl').open('a')as f:f.write(json.dumps(rec)+'\n')
 return rec

def controls():
 clock('stage1_controls_start');reduced=[];faults={};truths=[]
 for i in range(12):
  rng=random.Random(1041100000+i);n=6;a=2;w=[rng.randrange(a)for _ in range(4)];q=list(range(n));rng.shuffle(q);text=[[rng.randrange(a)for _ in range(7+b)]for b in range(3)];ct=enc(text,w,q,n,a)
  if i%3==2:ct[2][-1]=(ct[2][-1]+1)%n
  p=dict(n=n,a=a,base=a,cap=30,limit=1000000,mode=1,fault=0,skip=-1,dom=[list(range(a))for _ in range(4)],q=[-1]*n,ct=ct,cr=text)
  expect=brute(p);ids=sorted({sum(v*a**(3-j)for j,v in enumerate(w))for w,q,t in expect});r=census('control_reduced'+str(i),p);assert r['summary']['survivor_ids']==ids
  # Full exact P1 completion checks more than necessary root survival.
  rows,comp=call('control_complete'+str(i),p,'portfolio',5,1041110000+i,False)
  got={(tuple(x['w']),tuple(x['q']),tuple(map(tuple,x['text'])))for x in rows if 'w'in x};assert got==expect and comp['summary']['exhaustive']
  ir=independent('control_independent'+str(i),p);assert ir['survivor_ids']==ids
  reduced.append(dict(case=i,nominal_keys=16*math.factorial(6),complete_keys=len(expect),survivor_ids=ids,census=r,completion=comp,independent=ir))
  for f,label in [(3,'wrong_action'),(4,'omitted_forced_binding'),(6,'overstrong_root_prune')]:
   if label in faults:continue
   x=census(f'control_fault{f}_{i}',dict(p,fault=f));different=x['summary']['survivor_ids']!=ids
   if different:faults[label]=dict(caught=True,brute_case=i,expected=ids,observed=x['summary']['survivor_ids'],call=x)
 assert len(faults)==3,faults
 books=read(R/'RESERVATIONS1041.json')['pilot_books']
 for i in range(4):
  rng=random.Random(1041130000+i);corpus=Path(books[i%2]['normalized']['path']).read_text();off=rng.randrange(len(corpus)-1027);letters=[ALPH.index(c)for c in corpus[off:off+1027]];text=[];k=0
  for n in LENGTHS:text.append(letters[k:k+n]);k+=n
  w=[rng.randrange(30)for _ in range(4)];q=list(range(83));rng.shuffle(q);ct=enc(text,w,q);assert ct==encrypt(text,w,q)
  p=default(ct,text);p['q']=q;r=census('control_truth'+str(i),p);ident=sum(v*30**(3-j)for j,v in enumerate(w));assert r['summary']['survivor_ids']==[ident],r['summary']['survivor_ids']
  ir=independent('control_truth_independent'+str(i),p);assert ir['survivor_ids']==[ident]
  truths.append(dict(case=i,book=books[i%2]['book'],exact_keyword=ident,physical_characters=1027,census=r,independent=ir))
 write(R/'CONTROLS1041.json',dict(status='PASS',reduced_sets=12,complete_nominal_keys=12*16*math.factorial(6),reduced=reduced,supplied_key_finnish_truths=truths,faults=faults,A27_reproduction='pending after pushed census protocol',no_eye_payload_read=True))
 clock('stage1_controls_complete',reduced=12,truths=4,faults=3)

def price():
 clock('stage1_pricing_start');assert read(R/'CONTROLS1041.json')['status']=='PASS'
 menu=read(G/'menu_A30.json')['entries'];indices=sorted(random.Random(1041140000).sample(range(1480),40))
 # Synthetic stand-in with the1031equality-chain source law; no Eye values.
 src=load_pure(ROOT/'scripts/cl1031_sources.py',{'target_lcp','lcp','plant_text'},dict(GEN=G,LENGTHS=LENGTHS,SHAPE=SHAPE,COPIES=[(0,28,1,31,34),(0,28,2,34,34),(1,31,2,34,34),(0,64,1,67,34),(0,64,2,70,34),(1,67,2,70,34),(3,28,4,31,34),(3,28,5,34,34),(3,28,6,37,34),(3,28,7,40,34),(4,31,5,34,34),(4,31,6,37,34),(4,31,7,40,34),(5,34,6,37,34),(5,34,7,40,34),(6,37,7,40,34),(5,78,8,39,34),(3,65,8,73,34)],random=random,itertools=itertools,collections=__import__('collections')))
 book=read(R/'RESERVATIONS1041.json')['pilot_books'][0]['book'];text,_=src['plant_text'](book,30,1041140001);rng=random.Random(1041140002);q=list(range(83));rng.shuffle(q);parent=enc(text,[rng.randrange(30)for _ in range(4)],q);write(G/'pricing_parent.json',dict(ciphertext=parent))
 write(R/'PRICING_PROTOCOL1041.json',dict(indices=indices,seed=1041140000,parents='synthetic1031source-law only; no Eye values',null_seeds='1041141000+4*j',projection='Full1480paired entries from40null+40stand-in calls including construction/launch; >90machine minutes selects frozen random740half, seed1041142000; rest REQUEST_DRAFT',order='all40nulls then40stand-in parents',max_entry_seconds=60))
 rows=[]
 for kind in ['null','parent']:
  for j in indices:
   began=time.monotonic();ct=parent
   if kind=='null':ct,cert=null(parent,1041141000+4*j);write(G/f'pricing_null{j}.json',cert)
   cr=[[ALPH.index(c)for c in s]for s in menu[j]['prefixes']];r=census(f'price_{kind}_{j}',default(ct,cr));rows.append(dict(entry=j,kind=kind,total_wall_seconds=time.monotonic()-began,call=r))
  clock('stage1_pricing_'+kind,done=len(rows))
 projection=sum(x['total_wall_seconds']for x in rows)/40*1480/60
 selection=list(range(1480))if projection<=90 else sorted(random.Random(1041142000).sample(range(1480),740))
 write(R/'PRICING1041.json',dict(status='COMPLETE',subset_indices=indices,rows=rows,full_paired_projected_machine_minutes=projection,selected_count=len(selection),selection=selection,selection_seed=1041142000,qualification='synthetic stand-in timing forecast; actual null times will be reported without redrawing or changing selected entries'))
 if len(selection)<1480:write(R/'REQUEST_DRAFT_1041.json',dict(status='UNSUBMITTED',reason='full paired forecast exceeds90machine minutes',projection=projection,remaining_indices=sorted(set(range(1480))-set(selection)),frozen_menu=pin(G/'menu_A30.json'),no_external_submission=True))
 clock('stage1_pricing_complete',projected_minutes=projection,selected=len(selection))

if __name__=='__main__':{'controls':controls,'price':price}[sys.argv[1]]()
