"""Independent TCDECK replay of seeds, physical witnesses, scores and seals."""
from td1292_run import *

def projection(packet,key):
 n=packet['n'];lookup={r:j for j,r in enumerate(packet['readers'])};push=[inverse([(v+1)%n for v in t]) for t in key['T']]
 with np.load(G/f'lm_{packet["language"]}.npz') as archive:tables={k:archive[k] for k in archive.files}
 rows=[];objective=0.;lm=0.;hits=0;known=0
 def lp(text,x):
  k=min(4,len(text)+1);return float(tables[f'lp{k}'][tuple((text+[x])[-k:])])
 for ct,crib in zip(packet['ciphertext'],packet['crib']):
  pos=inverse(key['q']);text=[]
  for y,forced in zip(ct,crib):
   r=pos[y];x=lookup.get(r,-1)
   if x>=0:hits+=1
   else:objective-=12
   if forced is not None:
    if r==packet['readers'][forced]:objective+=20;known+=1
    else:
     d=abs(r-packet['readers'][forced]);objective-=.3*min(d,n-d)
    x=forced
   elif x<0:x=max(range(27),key=lambda j:lp(text,j))
   val=lp(text,x);lm+=val;objective+=val;text.append(x);pos=[push[x][v] for v in pos]
  rows.append(text)
 return dict(plaintext=rows,objective=objective,lm=lm,reader_hits=hits,crib_hits=known)

def readability():
 old=read(ROOT/'results/tcladder_1283_20261110/v2/PROTOCOL.json')['null_readability']
 for row in old['training']:
  dest=G/'books'/Path(row['path']).name
  if not dest.exists():
   assert not globals().get('READ_ONLY',False),'Run --restore before read-only replay'
   src=ROOT/row['path']
   if not src.exists():src=BASE/row['path']
   if src.exists():data=src.read_bytes()
   else:
    bid=int(re.search(r'TRAIN(\d+)',dest.name)[1]);req=urllib.request.Request(f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt',headers={'User-Agent':'Mozilla/5.0 (public puzzle corpus restoration)'})
    text=urllib.request.urlopen(req,timeout=40).read().decode('utf-8-sig');lo=re.search(r'\*\*\* START OF .*?\*\*\*',text);hi=re.search(r'\*\*\* END OF .*?\*\*\*',text);assert lo and hi
    data=' '.join(re.sub('[^a-z]+',' ',text[lo.end():hi.start()].lower()).split()).encode()
   assert hashlib.sha256(data).hexdigest()==row['sha256'];dest.write_bytes(data)
  assert hashlib.sha256(dest.read_bytes()).hexdigest()==row['sha256']
 table=G/'lm27.npy'
 if not table.exists():
  assert not globals().get('READ_ONLY',False),'Run --restore before read-only replay'
  src=ROOT/old['table']['path']
  if not src.exists():src=BASE/old['table']['path']
  if src.exists():table.write_bytes(src.read_bytes())
  else:
   ns=dict(globals());ns['_MODEL']=None;defs(ROOT/'scripts/fs1076_readability.py',{'model'},ns);ns['model']()
 assert hashlib.sha256(table.read_bytes()).hexdigest()==old['table']['sha256']
 texts=[(G/f'books/TRAIN{b}.txt').read_text() for b in (11,84)];counts=collections.Counter(w for s in texts for w in s.split());pairs=collections.Counter((a,b) for s in texts for a,b in zip(s.split(),s.split()[1:]))
 model=dict(counts=counts,pairs=pairs,total=sum(counts.values()),V=len(counts),lp=np.load(G/'lm27.npy'),base=dict(ngram_floor=-2007.5453470565105,word_ceiling=2076.646370214399),rule=dict(alpha=1,llr_floor=-2.5039815487179156,repeat_ceiling=.07380952380952381,ascending_ceiling=.6561797752808989))
 ns=dict(globals());ns['model']=lambda:model;defs(ROOT/'scripts/m74g_1014_v3.py',{'features','independent_features'},ns)
 return ns['features'],ns['independent_features'],old

def deck_structure():
 rows=[]
 for n in (29,43,59,83):
  bank=readers(n);total=1+2*math.comb(n,3)+3*math.comb(n,4);offdiag=math.comb(n-1,2)
  forced=[j for j in range(1,27) if (bank[j]-1)%n in bank]
  small=(n-27)*offdiag;large=total-27*offdiag
  logkeys=math.lgamma(n+1)/math.log(2)+len(forced)*math.log2(small)+(26-len(forced))*math.log2(large)
  rows.append(dict(p=n,readers=bank,unknown_move_rows=26,identity_forbidden_rows=len(forced),identity_forbidden_letters=forced,all_endpoint_actions_before_no_double=total,legal_actions_per_forced_row=small,legal_actions_per_unforced_row=large,nominal_log2_keys=logkeys))
 # Complete independent7! endpoint enumeration checks both formula branches.
 n=7;a=4;bank=readers(n,a);counts=[0]*a
 for p in itertools.permutations(range(n)):
  if defect(p) not in (0,2):continue
  for j in range(a):
   if all((p[r]+1)%n!=bank[j] for r in bank):counts[j]+=1
 total=1+2*math.comb(n,3)+3*math.comb(n,4);b=math.comb(n-1,2)
 expected=[(n-a)*b if (r-1)%n in bank else total-a*b for r in bank];assert counts==expected
 return dict(rows=rows,tiny=dict(p=n,a=a,enumerated=math.factorial(n),counts=counts,formula=expected),proof='All even defect<=2 endpoints:1+2*C(n,3)+3*C(n,4). For a fixed off-diagonal image T[s]=f there are C(n-1,2) endpoints, by symmetry over moved f. No-double requires T^{-1}(r_j-1) outside the a-reader bank. If that predecessor is a reader, legal count=(n-a)*C(n-1,2); otherwise total-a*C(n-1,2). Letter0 is fixed identity. Counts are named parameter keys, not distinct plaintext or ciphertext classes.',interpretation='Deck growth increases naming dimension and weakens the same no-double prior. This exact structural fact is not a causal ablation or a universal recovery threshold.')

def run():
 clock('audit_before');protocol=read(R/'PROTOCOL.json')
 import scipy
 clocks=[json.loads(v) for v in (R/'CLOCK.jsonl').read_text().splitlines()]
 dump('ENVIRONMENT',dict(python=sys.version,executable=sys.executable,numpy=np.__version__,scipy=scipy.__version__,platform=sys.platform,worker_limit=2,numerical_thread_environment={k:os.environ[k] for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS')},minimum_recorded_free_bytes=min(v['free_bytes'] for v in clocks),compiler=read(R/'PINS.json')['compiler'],installs=0,awake_charge='UTC elapsed from01:38:34, conservatively charged as awake on the nonsleeping Mac;12600s limit'))
 dump('DECK_STRUCTURE',deck_structure())
 for p in protocol['pins']:assert pin(ROOT/p['path'])==p
 for p in protocol['inherited']['inherited']:assert pin(ROOT/p['path'])==p
 regenerated=[];records=[json.loads(x) for x in (R/'INPUTS.jsonl').read_text().splitlines()]
 for rec in records:
  tag=rec['tag'];p=read(G/'inputs'/(tag+'.json'));ans=read(G/'answers'/(tag+'.json'));b=next(b for b in read(R/'RESERVATIONS1292.json')['books'] if b['id']==ans['book'])
  pt,draws=source((ROOT/b['body']['path']).read_text(),ans['seed'],ans['kind']=='shuffled');key,tries=keygen(ans['seed']+10**13,p['n'])
  assert pt==ans['plaintext'] and draws==ans['draw_offsets'] and key==ans['key'] and tries==ans['rejection_attempts'];assert encrypt(pt,key,p['n'])==p['ciphertext'];assert decrypt(p['ciphertext'],key,p['n'])==pt
  assert pin(G/'inputs'/(tag+'.json'))==rec['input'];assert pin(G/'answers'/(tag+'.json'))==rec['answer'];regenerated.append(tag)
 rows=read(R/'SUMMARY.json')['rows'];checked=[];reading=[];key_diagnostics=[];features,independent,readingpins=readability()
 for row in rows:
  tag=row['tag'];out=read(G/'outputs'/(tag+'.json'));p=read(G/'inputs'/(tag+'.json'));ans=read(G/'answers'/(tag+'.json'));seal=read(R/(row['seal']+'.json'));s=next(s for s in seal['rows'] if s['tag']==tag)
  assert pin(G/'outputs'/(tag+'.json'))==s['output']
  if 'key' not in out:continue
  assert legal(out['key'],p['n']);e=projection(p,out['key'])
  for k in ('objective','lm'):assert abs(e[k]-out[k])<1e-7,(tag,k)
  for k in ('plaintext','reader_hits','crib_hits'):assert e[k]==out[k],(tag,k)
  assert certificate(p,out['key'],out['plaintext'])==row['certified'];assert sum(x==y for r,t in zip(out['plaintext'],ans['plaintext']) for x,y in zip(r,t))==row['characters_correct']
  assert sum(x==y for x,y in zip(out['key']['q'],ans['key']['q']))==row['names_correct'];assert out['seconds']<=CAP
  assert row['success']==(row['certified'] and row['characters_correct']>=1007)
  f=features(out['plaintext']);g=independent(out['plaintext']);assert all(abs(f[k]-g[k])<1e-7 for k in f)
  reading.append(dict(tag=tag,kind=row['kind'],language=row['language'],certified=row['certified'],EN_v3=f,EN_v3_valid_readable=row['certified'] and f['accepted_v3'],FI_scope='EN diagnostic only; no validated FI readability rule' if row['language']=='fi' else None))
  def actionstats(key):
   return dict(identity_rows=sum(t==list(range(p['n'])) for t in key['T']),exact_planted_rows=sum(t==u for t,u in zip(key['T'],ans['key']['T'])),support_sizes=[sum(i!=v for i,v in enumerate(t)) for t in key['T']])
  kd=dict(tag=tag,selected=actionstats(out['key']),planted=actionstats(ans['key']),used_letters=sorted({x for r in ans['plaintext'] for x in r}))
  path=G/'outputs'/(tag+'.warm')
  if path.exists():
   vals=list(map(int,path.read_text().split()));n=p['n'];kd['warm']=actionstats(dict(q=vals[:n],T=[vals[n+j*n:n+(j+1)*n] for j in range(27)]))
  key_diagnostics.append(kd)
  checked.append(tag)
 dump('READABILITY',dict(pins=readingpins,rows=reading,scope='Unchanged1283 ENv3; independent scalar recount agrees. Readability is evaluated separately from physical validity and plaintext recovery. No FI validation credit.'))
 dump('KEY_DIAGNOSTICS',dict(rows=key_diagnostics,scope='Post-seal diagnostics only. Exact planted action equality is not required for recovery: unused or equivalent actions can differ.'))
 fresh=[r for r in rows if r['tag'].startswith('fresh')]
 if fresh:
  latestseal=max(read(R/(r['seal']+'.json'))['sealed_utc'] for r in fresh)
  earliestgrade=min(read(R/('GRADE_'+'_'.join(s['tag'] for s in read(R/(r['seal']+'.json'))['rows'])+'.json'))['graded_utc'] for r in fresh)
  assert latestseal<earliestgrade
 children=[json.loads(x) for x in (R/'CHILDREN.jsonl').read_text().splitlines()];launched=[x['pid'] for x in children if x['event'] in ('launch','native_launch')];reaped=[x['pid'] for x in children if x['event'] in ('reap','native_reap')]
 interrupted=collections.Counter(launched)-collections.Counter(reaped)
 assert not interrupted or interrupted==collections.Counter({67873:1}),interrupted
 selections=[]
 for row in rows:
  path=G/'outputs'/(row['tag']+'.json');out=read(path)
  selections.append(dict(tag=row['tag'],output=pin(path),record={k:v for k,v in out.items() if k!='plaintext'}))
 dump('SELECTIONS',dict(rows=selections,note='Compact selected keys and metadata; plaintext is regenerated from the input packet and key. No plaintext bulk dump.'))
 dump('AUDIT',dict(status='PASS',utc=utc(),regenerated_seed_packets=regenerated,selected_outputs_independently_replayed=checked,character_checks=len(checked)*1027,pins_equal=True,monitored_children_reaped=len(reaped),initial_interrupted_wrapper_pids=list(interrupted),initial_interruption='The first setup coordinator exited after a source-pagination error. Its wrapper did not return a credited output; its initial TERM was caught by the inherited smoother. Sandbox denied a later signal/ps probe. Its native search had its own1200s deadline. This setup attempt earns no result or replay credit.',fresh_all_outputs_sealed_before_grading=True if fresh else None,scope='Independent Python glyph push, full deck pull re-encryption, objective recount including forced invalid projections; no solver rerun and no Eye access.'))
 bulk=[]
 for p in sorted(G.rglob('*')):
  if p.is_file() and p.name!='.gitignore' and not (p.parent==G and p.suffix=='.log'):bulk.append(pin(p))
 dump('BULK_MANIFEST',dict(utc=utc(),files=bulk,total_bytes=sum(x['bytes'] for x in bulk),ignored_by='generated/td1292/.gitignore contains *',commands=[f'{PY} -B scripts/td1292_audit.py --restore (exact sources, tables, inputs, answers and selected outputs; no search)','clang++ -O3 -std=c++17 scripts/tq1283_search.cpp -o generated/td1292/search',f'{PY} -B scripts/td1292_audit.py --read-only'],dependencies=dict(python=sys.version,numpy=np.__version__),note='Historical public source bodies and requestedFI75 replay input/answer copied from exact pinned lane1 paths; newly reserved public URLs are inRESERVATIONS1292. Native intermediate traces and soft tables are hashed but not restored by --restore. Exact selected keys and metadata are inSELECTIONS; projected text is reconstructed independently.'))
 clock('audit_after');print(json.dumps(read(R/'AUDIT.json')))

def restore():
 def put(path,data,expected):
  assert hashlib.sha256(data).hexdigest()==expected['sha256'],('REGENERATION_MISMATCH',str(path))
  if path.exists():assert path.read_bytes()==data
  else:path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(data)
 def putjson(path,obj,expected):
  put(path,(json.dumps(obj,indent=2,sort_keys=True,ensure_ascii=False,allow_nan=False)+'\n').encode(),expected)
 for b in read(R/'SOURCES.json')['books']+read(R/'RESERVATIONS1292.json')['books']:
  path=ROOT/b['body']['path']
  if path.exists():assert pin(path)==b['body'];continue
  req=urllib.request.Request(b['url'],headers={'User-Agent':'Mozilla/5.0 (public prose puzzle restoration)'})
  s=urllib.request.urlopen(req,timeout=40).read().decode('utf-8-sig')
  if b['id'].startswith('PG:'):
   lo=re.search(r'\*\*\* START OF .*?\*\*\*',s);hi=re.search(r'\*\*\* END OF .*?\*\*\*',s);assert lo and hi;body=s[lo.end():hi.start()]
  else:
   ps=[html.unescape(re.sub('<[^>]+>','',v)).strip() for v in re.findall(r'<p\b[^>]*>(.*?)</p>',s,re.S)];body='\n\n'.join(v for v in ps if len(v)>160 and len(v.split())>25)+'\n'
  put(path,body.encode(),b['body'])
 if any(not (G/f'lm_{lang}.{suffix}').exists() for lang in ('en','fi') for suffix in ('npz','bin')):
  ns=dict(globals());ns['dump']=lambda *args:None;defs(ROOT/'scripts/tq1283_model.py',{'train'},ns);ns['train']()
 for row in read(R/'LM.json')['models']:
  for field in ('native_table','tables'):assert pin(ROOT/row[field]['path'])==row[field]
 records=[json.loads(x) for x in (R/'INPUTS.jsonl').read_text().splitlines()]
 for rec in records:
  tag=rec['tag'];p=rec['n'];lang=rec['language'];i=rec.get('book');b=next(b for b in read(R/'RESERVATIONS1292.json')['books'] if b['id']==i)
  # Seeds are frozen by role and tag rather than recovered from any text.
  if tag.startswith('fresh'):
   j=int(tag.rsplit('_',1)[1]);seed=1292000200000+1000*p+j
  else:seed=(1292000100000 if rec['kind']=='shuffled' else 1292000000000)+1000*p+(lang=='fi')
  pt,draws=source((ROOT/b['body']['path']).read_text(),seed,rec['kind']=='shuffled');key,tries=keygen(seed+10**13,p)
  packet=dict(n=p,a=27,readers=readers(p),ciphertext=encrypt(pt,key,p),crib=[[x if t<int(len(rr)*rec['fraction']) else None for t,x in enumerate(rr)] for rr in pt],language=lang)
  answer=dict(key=key,plaintext=pt,seed=seed,law='L1249',book=b['id'],draw_offsets=draws,rejection_attempts=tries,kind=rec['kind'])
  putjson(G/'inputs'/(tag+'.json'),packet,rec['input']);putjson(G/'answers'/(tag+'.json'),answer,rec['answer'])
 old=read(R/'REBUILD.json')
 # Regenerate the explicitly requested old replay from its public source and
 # frozen seed too; no upstream answer file is needed by this restoration.
 original=read(ROOT/'results/tcladder_1283_20261110/v2/PROTOCOL.json')
 spec=next(s for s in original['stage1'] if s['tag']=='p29_fi')
 b=[b for b in read(R/'SOURCES.json')['books'] if b['language']=='fi' and b['role']=='plant'][spec['book_index']]
 pt,draws=source((ROOT/b['body']['path']).read_text(),spec['seed']);key,tries=keygen(spec['seed']+10**13,29)
 packet=dict(n=29,a=27,readers=readers(29),ciphertext=encrypt(pt,key,29),crib=[[x if t<int(.75*len(rr)) else None for t,x in enumerate(rr)] for rr in pt],language='fi')
 answer=dict(key=key,plaintext=pt,seed=spec['seed'],law='L1249',book=b['id'],draw_offsets=draws,rejection_attempts=tries)
 for role,field,obj in (('inputs','old_replay_input',packet),('answers','old_replay_answer',answer)):
  for tag in ('replay29_fi75','replay29_fi75_clean'):putjson(G/role/(tag+'.json'),obj,old[field])
 manifest={v['path']:v for v in read(R/'BULK_MANIFEST.json')['files']}
 for row in read(R/'SUMMARY.json')['rows']:
  tag=row['tag']
  if tag.endswith('_100'):
   base=tag[:-4]+'_75';ans=read(G/'answers'/(base+'.json'));p=read(G/'inputs'/(base+'.json'));p['crib']=ans['plaintext']
   for role,obj in (('inputs',p),('answers',ans)):
    path=G/role/(tag+'.json');putjson(path,obj,manifest[str(path.relative_to(ROOT))])
 for row in read(R/'SELECTIONS.json')['rows']:
  out=dict(row['record'])
  if 'key' in out:out['plaintext']=projection(read(G/'inputs'/(row['tag']+'.json')),out['key'])['plaintext']
  putjson(G/'outputs'/(row['tag']+'.json'),out,row['output'])
 readability()
 print('Exact source/table/input/answer/selected-output restoration PASS; no search run.')

if __name__=='__main__':
 if '--restore' in sys.argv:restore()
 else:
  if '--read-only' in sys.argv:
   READ_ONLY=True
   clock=lambda *args,**kwargs:None
   dump=lambda *args,**kwargs:None
  run()
