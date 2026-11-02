"""Pre-Eye pins, deterministic gate replay, source import and cost pilot."""
from b2_eye_crib_common import *
import subprocess,shutil,urllib.request

def build():
 checkpoint('stage0_before');t=time.monotonic()
 files=[OLD/x for x in ['CRIB_MODE.md','GATE.md','search919.cpp','check919.cpp']]+[S/x for x in ['independent898.py','checker898.py','search898.cpp']]+[D/x for x in ['plan904.py','filler904.py','nulls904.py','source759_904.cpp','detect759_904.cpp']]+[B/'BOOKS.json',B/'common902.py',ROOT/'results/small_key_longjob_20261102/READABILITY_V3.md',ROOT/'results/small_key_longjob_20261102/readability917.py']
 pins=[]
 for p in files:
  rel=str(p.relative_to(ROOT));assert p.read_bytes()==subprocess.check_output(['git','show','HEAD:'+rel]);pins.append(dict(path=rel,sha256=sha(p),bytes=p.stat().st_size))
 assert sha(ROOT/'results/small_key_longjob_20261102/READABILITY_V3.md')=='cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69'
 for p,h in read(OLD/'GATE_FREEZE.json')['files'].items():assert sha(ROOT/p)==h
 write(R/'START.json',dict(start_utc=START.isoformat(),awake_cap_seconds=12600,machine_cap_seconds=4200,eye_controls_planning_cap_seconds=3300,max_workers=2,actual_workers=1))
 write(R/'PINS.json',dict(files=pins,raw_eye_access=False,gate_labels=read(OLD/'GATE.json')['alphabets']))
 m=types.ModuleType('common904');m.__dict__.update(globals());sys.modules['common904']=m;load('plan921',D/'plan904.py').run()
 for src,dst in [(OLD/'search919.cpp','search921.dylib'),(OLD/'check919.cpp','check921.dylib'),(D/'source759_904.cpp','source921.dylib'),(D/'detect759_904.cpp','detect759.dylib')]:
  subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(src),'-o',str(G/dst)],check=True)
 # Byte-identical fresh reconstruction of one 919 gate pair from pinned public book.
 for r in BOOKS['rows']:
  if r['role'] not in ['H','P']:continue
  for ext,kind in [('txt','text'),('npy','seq')]:
   src=OTHER/f'results/small_key_gate_20261102/generated/{kind}{r["book"]}.{ext}';dst=O/src.name
   if kind=='text':assert sha(src)==r['normalized_sha256']
   shutil.copyfile(src,dst)
 f=filler();null=kernel(f);A=27;seed=919030000+2700;bid=SETS[A]['P'][0]
 p=f.natural(A,bid,seed);key=ENC.key(random.Random(seed+1),A);p=dict(kind='PLANT',key=key,ciphertext=ENC.encode(p['plaintext'],**key),**p);q=null.output759(p,seed+10000)
 replay=[];native=Native()
 for kind,packet in [('PLANT',p),('NULL',q)]:
  oldcase=f'gate_27_0_{kind}';ap=OLD/f'generated/gate_sealed_answers/{oldcase}.json';assert packet==read(ap)['packet']
  # Exact serialized packet byte comparison with deterministic JSON representation.
  ref=read(ap)['packet'];assert canon(packet).encode()==canon(ref).encode()
  inp=read(OLD/f'generated/gate_inputs/{oldcase}.json');prior=read(OLD/f'generated/gate_outputs/{oldcase}.json');crib=p['plaintext'][0][:6]
  j=next(j for j,c in enumerate(inp['menu']) if c[:6]==crib);ans=native.search(packet['ciphertext'],A,crib);old=prior['searches'][j]
  for k in ['labels','label_stats','expected_words','tested_words','capped','count','hits']:assert ans[k]==old[k],k
  if kind=='PLANT':assert ans['count']==1 and ans['hits'][0]['key']==key and ans['hits'][0]['plaintext']==p['plaintext'];assert PH.physical(p['plaintext'],key)==packet['ciphertext']
  else:assert ans['count']==0 and not ans['capped']
  replay.append(dict(kind=kind,packet_sha256=digest(packet),answer_file_sha256=sha(ap),result_sha256=digest({k:ans[k] for k in ['labels','label_stats','expected_words','tested_words','capped','count','hits']}),tested_words=ans['tested_words'],count=ans['count'],bytes_equal=True))
 write(R/'REPLAY.json',dict(passed=True,rows=replay,characters=1027,scope='Canonical packet/key/plaintext/output bytes and all deterministic search fields identical; elapsed timings excluded.'))
 charge('stage0_pins_build_replay',time.monotonic()-t);checkpoint('stage0_replay_complete',passed=True)

def sources():
 checkpoint('stage0_sources_before');t=time.monotonic();rows=[]
 choices=[(27,1400,'Great Expectations'),(27,1342,'Pride and Prejudice'),(30,11940,'Seitsemän veljestä'),(30,13920,'Rautatie')]
 excluded={r['book'] for r in BOOKS['rows']}
 for A,bid,title in choices:
  assert bid not in excluded
  src=ROOT/f'results/near_class_replication_20261025/generated/sources/pg{bid}.txt';p=G/f'pg{bid}.txt';url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
  if src.exists():shutil.copyfile(src,p)
  else:
   req=urllib.request.Request(url,headers={'User-Agent':'Public-domain text research'});p.write_bytes(urllib.request.urlopen(req,timeout=45).read())
  raw=p.read_text(encoding='utf-8-sig');s=re.search(r'\*\*\* START OF .*?\*\*\*',raw);e=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert s and e
  text=normalize(raw[s.end():e.start()],A);assert len(text)>8000
  (O/f'text{bid}.txt').write_text(text);np.save(O/f'seq{bid}.npy',sequence(text,A))
  rows.append(dict(A=A,book=bid,title=title,url=url,raw_sha256=sha(p),normalized_sha256=sha(O/f'text{bid}.txt'),characters=len(text),disjoint_from_902_919=True))
 write(R/'SOURCES.json',rows);charge('stage0_public_sources',time.monotonic()-t);checkpoint('stage0_sources_complete',books=len(rows))

def pilot():
 checkpoint('stage0_nulls_timing_before');t=time.monotonic();f=filler();null=kernel(f);native=Native();rows=[];inputs=[]
 for A in [27,30]:
  bid=1400 if A==27 else 11940
  for i in range(4):
   seed=921000000+A*100+i;p=f.natural(A,bid,seed);key=ENC.key(random.Random(seed+1),A);p=dict(kind='PLANT',key=key,ciphertext=ENC.encode(p['plaintext'],**key),**p);q=null.output759(p,seed+10000)
   case=f'null_{A}_{i}';write(G/(case+'.json'),q);inputs.append(dict(case=case,A=A,seed=seed,parent_sha256=digest(p),sha256=sha(G/(case+'.json')),histogram_preserved=True,isomorph_hits=q['receipt']['hits'],opening_tree=True))
  bk=(O/f'text{bid}.txt').read_text();rng=random.Random(921010000+A);grams=[]
  while len(grams)<32:
   j=rng.randrange(len(bk)-6);c=bk[j:j+6]
   if c not in grams:grams.append(c)
  for j,c in enumerate(grams):
   packet=read(G/f'null_{A}_{j%4}.json');r=native.search(packet['ciphertext'],A,sequence(c,A).tolist());assert r['count']==0 and not r['capped']
   rows.append(dict(index=j,crib=c,null=j%4,**r))
  print('timed',A,'median',float(np.median([r['seconds'] for r in rows if r['A']==A])),flush=True)
 write(G/'timing_rows.json',rows);cost={str(A):float(np.median([r['seconds'] for r in rows if r['A']==A])) for A in [27,30]}
 # Reserve 240 seconds for four true-entry searches/faults in addition to menu-sized cost.
 forecasts=[dict(M=M,seconds=sum((M+4*256+2*256+2)*cost[str(A)] for A in [27,30])+240) for M in [4096,2048,1024,512,256]]
 eligible=[r for r in forecasts if r['seconds']<=3300];assert eligible,'NO_MENU_FITS_55MIN'
 M=eligible[0]['M'];write(R/'NULL_INPUTS.json',dict(rows=inputs,scope='Unchanged919 null construction: Eye lengths and opening tree; 904 kernel preserves each synthetic parent histogram, fixed openings and discovered isomorph blocks. These are not literal Eye-histogram-conditioned packets.'))
 write(R/'COST.json',dict(medians=cost,forecasts=forecasts,M_per_alphabet=M,cap_per_entry_seconds=120,positive_reserve_seconds=240,timing_rows_sha256=sha(G/'timing_rows.json'),null_scope='919 synthetic Eye-framed conditional histograms',planning_limit_seconds=3300))
 charge('stage0_null_generation_timing',time.monotonic()-t);checkpoint('stage0_complete',M=M,median_seconds=cost)
if __name__=='__main__':
 try:build();sources();pilot()
 except Exception as e:
  write(R/'PREPARATION_ERROR.json',dict(error=repr(e),utc=datetime.datetime.now(datetime.timezone.utc).isoformat()));raise
