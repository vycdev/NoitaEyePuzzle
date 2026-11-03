"""Frozen serial menu puzzle gate and one Eye run per passing cell."""
from m68c982_common import *
from m68c982_source import fill,PAIRS,TREE
from m68c982_nulls import null904
from m68c982_verify import reencrypt,certify

def menu(A,kind='real'):
 item=load(ROOT/'results/marathon68_980_20261103/MENU_INDEX980.json')[f'A{A}_{kind}'];assert sha(ROOT/item['path'])==item['sha256'];return[json.loads(s)for s in(ROOT/item['path']).read_text().splitlines()]
def crib(e,A,shape):return[[alphabet(A).index(c)for c in row[:n]]for row,n in zip(e['prefixes'],SHAPES[shape])]
def call(name,ct,cr,A,R,meta):
 assert used()+62+120<12000,'TIME_LIMIT machine budget'
 assert time.time()-START+62+120<14400,'TIME_LIMIT awake budget'
 args=[83,A,RULES.index(R),9,60,10000000,0,0]
 for d in domains(A,R):args +=[len(d)]+d
 args +=[-1]*83
 for b,p in zip(ct,cr):args +=[len(b),len(p)]+b+p
 inp=GEN/'calls'/(name+'.in');out=GEN/'calls'/(name+'.jsonl');inp.parent.mkdir(exist_ok=True)
 assert not inp.exists()and not out.exists(),('No rerun',name)
 inp.write_text(' '.join(map(str,args))+'\n');t=time.monotonic()
 with inp.open()as fi,out.open('w')as fo:p=subprocess.run([str(GEN/'engine')],stdin=fi,stdout=fo,stderr=subprocess.PIPE,text=True,timeout=90)
 dt=time.monotonic()-t;charge(name,dt);assert p.returncode==0,p.stderr
 rows=[json.loads(s)for s in out.read_text().splitlines()];s=rows[-1];assert s.get('summary')and s['hits']==len(rows)-1
 record=dict(s,name=name,A=A,rule=R,wall_seconds=dt,input_sha256=sha(inp),output_sha256=sha(out),**meta);log(GEN/'CALLS982.jsonl',record)
 return record

def prepare(j,cell):
 A=cell['A'];R=cell['rule'];shape=cell['S_star'];entries=menu(A);cohort=[]
 for i,book in enumerate(load(OUT/'FRESHNESS982.json')['chosen'][str(A)]):
  seed=982000000+10000*j+100*i;rng=random.Random(seed);hidden=rng.randrange(2000);cr=crib(entries[hidden],A,shape)
  stream=[alphabet(A).index(c)for c in(ROOT/book['normalized'][str(A)]['path']).read_text()]
  t=time.monotonic();text,windows=fill([stream]*9,A,seed+1,crib=cr)
  w=[rng.choice(d)for d in domains(A,R)];q=list(range(83));rng.shuffle(q);ct=reencrypt(text,w,q,A,R);framing(ct)
  for b,s,c,t0,n in PAIRS:assert pattern(ct[b][s-3:s+n])==pattern(ct[c][t0-3:t0+n])
  assert all(text[b][:n]==text[c][:n]and text[b][n]!=text[c][n]for b,c,n in TREE)
  name=f'{R}_A{A}_p{i}';answer=dict(text=text,w=w,q=q,hidden=hidden,entry=entries[hidden]['id'],book=book['book'],seed=seed,windows=windows);save(GEN/'answers'/(name+'.json'),answer)
  save(GEN/'packets'/(name+'.json'),dict(ciphertext=ct,copy_pairs=PAIRS,passages_checked=18,forks_checked=36,seed=seed))
  nullnames=[]
  for k in range(2):
   ns=seed+10+k;null,cert=null904(ct,ns,PAIRS);assert null is not None,cert
   nn=name+f'_n{k}';save(GEN/'packets'/(nn+'.json'),dict(ciphertext=null));save(GEN/'nullcerts'/(nn+'.json'),dict(parent=name,**cert))
   subset=sorted(set([hidden]+random.Random(seed+20+k).sample([v for v in range(2000)if v!=hidden],499)));nullnames.append(dict(name=nn,indices=subset))
  cohort.append(dict(name=name,hidden_commitment=digest(dict(hidden=hidden,seed=seed)),nulls=nullnames))
  charge('plant_null_build_'+name,time.monotonic()-t)
 save(GEN/'cohorts'/(f'{R}_A{A}.json'),cohort);return cohort

def seal_cell(name,records,kind):
 row=dict(cell=name,kind=kind,calls=len(records),outputs=[dict(name=r['name'],input_sha256=r['input_sha256'],output_sha256=r['output_sha256'])for r in records],utc=datetime.datetime.now(datetime.timezone.utc).isoformat());save(GEN/'seals'/(name+'_'+kind+'.json'),row);return sha(GEN/'seals'/(name+'_'+kind+'.json'))
def gate(j,cell):
 A=cell['A'];R=cell['rule'];name=f'{R}_A{A}';entries=menu(A);cohort=prepare(j,cell);records=[]
 for p in cohort:
  for kind,target,indices in [('parent',p['name'],range(2000))]+[('null',n['name'],n['indices'])for n in p['nulls']]:
   ct=load(GEN/'packets'/(target+'.json'))['ciphertext']
   for e in indices:
    records.append(call(target+f'_e{e:04}',ct,crib(entries[e],A,cell['S_star']),A,R,dict(cell=name,phase='gate',kind=kind,plant=p['name'],entry_index=e,entry_id=entries[e]['id'])))
    if len(records)%500==0:boundary(f'3 {name} gate {len(records)}/12000')
 seal=seal_cell(name,records,'gate') # All12000 outputs sealed before answer reveal/grade.
 recovered=0;wrong_keys=null_keys=caps=0;minimums=[];reasons=[]
 for p in cohort:
  answer=load(GEN/'answers'/(p['name']+'.json'));ct=load(GEN/'packets'/(p['name']+'.json'))['ciphertext'];good=[]
  for r in[r for r in records if r['plant']==p['name']]:
   hits=[json.loads(s)for s in(GEN/'calls'/(r['name']+'.jsonl')).read_text().splitlines()][:-1]
   caps+=int(not r['exhaustive'])
   if r['kind']=='null':null_keys+=len(hits)
   elif r['entry_index']!=answer['hidden']:wrong_keys+=len(hits)
   else:good.extend(hits)
   if hits:
    packet=ct if r['kind']=='parent'else load(GEN/'packets'/(r['name'].rsplit('_e',1)[0]+'.json'))['ciphertext']
    certify(r['name'],packet,hits,A,R,answer['text']if r['kind']=='parent'else None)
  scores=[sum(x==y for b,c in zip(h['text'],answer['text'])for x,y in zip(b,c))for h in good];minimums.append(min(scores)if scores else 0)
  recovered+=bool(scores and min(scores)>=1007)
 if recovered<3:reasons.append('fewer than3/4 plants >=1007/1027')
 if wrong_keys:reasons.append('wrong-entry key')
 if null_keys:reasons.append('null key')
 if caps:reasons.append('unresolved calls; wrong/null searches must be exhaustive empty')
 row=dict(cell=name,label='GATE_PASSES'if not reasons else'GATE_FAILS',recovered=recovered,correct_minimums=minimums,wrong_keys=wrong_keys,null_keys=null_keys,caps=caps,calls=len(records),reasons=reasons,seal_sha256=seal)
 save(OUT/(name+'_GATE982.json'),row);return row

def eye(j,cell):
 boundary('3 Eye authorization '+str(cell));A=cell['A'];R=cell['rule'];name=f'{R}_A{A}';expected=load(OUT/'PINS982.json')['eye_packet_sha256_record_only']
 # This exact supplied972 generated asset is the only permitted other-clone path.
 p=GEN/'EYE_INPUT.json'
 if not p.exists():
  src=ROOT/'data/derived/messages.json';rawbytes=src.read_bytes();assert hashlib.sha256(rawbytes).hexdigest()=='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
  raw=json.loads(rawbytes)['messages'];ct=[raw[k]['values'][1:]for k in ['east1','west1','east2','west2','east3','west3','east4','west4','east5']]
  # Original933 serialization, authenticated before using any candidate crib.
  p.write_text(json.dumps(dict(ciphertext=ct),indent=2)+'\n')
 assert sha(p)==expected;ct=load(p)['ciphertext']
 framing(ct);save(GEN/'packets'/('EYE_'+name+'.json'),dict(ciphertext=ct,source_sha256=expected));records=[]
 for kind in['real','decoy']:
  entries=menu(A,kind)
  for e,entry in enumerate(entries):records.append(call(f'EYE_{name}_{kind}_e{e:04}',ct,crib(entry,A,cell['S_star']),A,R,dict(cell=name,phase='eye',kind=kind,entry_index=e,entry_id=entry['id'])))
 entries=menu(A)
 for i in range(4):
  seed=982900000+4*j+i;null,cert=null904(ct,seed);assert null is not None,cert;nn='EYE_'+name+f'_n{i}';save(GEN/'packets'/(nn+'.json'),dict(ciphertext=null));save(GEN/'nullcerts'/(nn+'.json'),dict(parent='EYE_'+name,**cert))
  for e in sorted(random.Random(seed).sample(range(2000),1000)):records.append(call(nn+f'_e{e:04}',null,crib(entries[e],A,cell['S_star']),A,R,dict(cell=name,phase='eye',kind='null',entry_index=e,entry_id=entries[e]['id'])))
 seal=seal_cell(name,records,'eye');real=sum(r['hits']for r in records if r['kind']=='real');loose=sum(r['hits']for r in records if r['kind']!='real');caps=sum(not r['exhaustive']for r in records);control_caps=sum(not r['exhaustive']for r in records if r['kind']!='real')
 label='EYE_LOOSE'if loose else'EYE_CANDIDATE'if real and not control_caps else'EYE_PARTIAL'if caps else'EYE_EMPTY'
 for r in records:
  hits=[json.loads(s)for s in(GEN/'calls'/(r['name']+'.jsonl')).read_text().splitlines()][:-1]
  target=ct if r['kind']!='null'else load(GEN/'packets'/(r['name'].rsplit('_e',1)[0]+'.json'))['ciphertext'];certify(r['name'],target,hits,A,R)
  for h in hits:log(OUT/'DECODED982.jsonl',dict(cell=name,label=label,entry=r['entry_id'],kind=r['kind'],text=[''.join(alphabet(A)[a]for a in b)for b in h['text']],key=h));print('EYE DECODE',name,r['entry_id'],[''.join(alphabet(A)[a]for a in b)for b in h['text']],flush=True)
 row=dict(cell=name,label=label,real_keys=real,decoy_null_keys=loose,caps=caps,control_caps=control_caps,calls=len(records),seal_sha256=seal);save(OUT/(name+'_EYE982.json'),row);return row

def run():
 boundary('3 cells begin');freeze=load(OUT/'FREEZE982.json');push=load(OUT/'PUSHED982.json');assert push['pushed'];assert subprocess.run(['git','merge-base','--is-ancestor',push['commit'],'HEAD']).returncode==0
 for p,h in freeze['owned_scripts'].items():assert sha(ROOT/p)==h,p
 completed=[]
 for j,cell in enumerate(freeze['order']):
  forecast=cell['pilot_only_gate_forecast_seconds']*.5+cell['pilot_only_eye_forecast_seconds'];boundary('3 before cell '+str(j))
  if time.time()-START>=11100 or 12000-used()<1.5*forecast:
   save(OUT/'REQUEST_DRAFT_982.json',dict(status='DRAFT_NOT_SUBMITTED',remaining=freeze['order'][j:],reason='3:05 cell cutoff or less than1.5x frozen forecast remaining',machine_seconds=used()));break
  try:row=gate(j,cell)
  except AssertionError as e:
   if not str(e).startswith('TIME_LIMIT'):raise
   save(OUT/'INCOMPLETE982.json',dict(cell=cell,reason=str(e),machine_seconds=used()));save(OUT/'REQUEST_DRAFT_982.json',dict(status='DRAFT_NOT_SUBMITTED',remaining=freeze['order'][j:],reason=str(e)));break
  eye_row=None
  if row['label']=='GATE_PASSES':eye_row=eye(j,cell)
  completed.append(dict(gate=row,eye=eye_row));save(OUT/'CELLS982.json',completed);boundary('3 checkpoint '+row['cell'])
 save(OUT/'CELLS982.json',completed)
 boundary('3 cells complete checkpoint')
if __name__=='__main__':run()
