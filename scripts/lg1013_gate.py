import sys;sys.dont_write_bytecode=True
"""Fresh owner gates, sealed before answer grading; never reads Eye values."""
from lg1013_run import *
from lg1013_batch import Batch
from lg1013_menus import build as menu_build
from lg1013_sources import inventory
import urllib.request,unicodedata

def selections():
 cells=read(R/'LADDER1013.json')['cells'];out=[]
 for A in [27,30]:
  eligible=[c for c in cells if c['A']==A and c['status']=='PASS']
  if eligible:
   c=min(eligible,key=lambda c:(sum(read(R/'LADDER_FREEZE1013.json')['shapes'][c['rung']]),-c['positive_passes'],sum(x.get('seconds',0)for x in c['calls']),c['arm']));out.append(dict(A=A,arm=c['arm'],rung=c['rung'],shape=read(R/'LADDER_FREEZE1013.json')['shapes'][c['rung']]))
 return sorted(out,key=lambda r:sum(x.get('seconds',0)for c in cells if c['A']==r['A']and c['arm']==r['arm']and c['rung']==r['rung']for x in c['calls']))

def freeze():
 clock('stage4_freeze_begin');assert read(R/'BATCH_CONTROLS1013.json')['status']=='PASS';selected=selections();assert selected
 ids,hashes,rows,_=inventory('_gate');ids.update(read(R/'RESERVATION_RELEASE1013.json')['all_reserved_or_used_ids']);hashes.update(read(R/'RESERVATION_RESOLUTION1013.json')['comparison_hashes'])
 for filename in ['SOURCES1013.json','LADDER_SOURCES1013.json']:
  for b in read(R/filename)['chosen']:ids.add(b['book']);hashes.update(b[k]for k in ['raw_sha256','normalized_sha256','collapsed_sha256'])
 listing=(G/'books/fi_catalog.html').read_bytes();fi=sorted(set(map(int,re.findall(rb'/ebooks/(\d+)',listing))));random.Random(1013040000).shuffle(fi);books=[]
 for cell in selected:
  A=cell['A'];candidates=list(range(56007,56300))if A==27 else fi
  for bid in candidates:
   if bid in ids:continue
   if(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()>9600:break
   try:
    url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt';p=G/f'books/pg{bid}.txt'
    if not p.exists():p.write_bytes(urllib.request.urlopen(url,timeout=20).read())
    raw=p.read_text(encoding='utf-8-sig');begin=re.search(r'\*\*\* START OF .*?\*\*\*',raw);end=re.search(r'\*\*\* END OF .*?\*\*\*',raw);lang=re.search(r'^Language:\s*(.*)',raw,re.M);assert begin and end and lang and lang[1].strip()==('English'if A==27 else'Finnish')
    body=unicodedata.normalize('NFC',raw[begin.end():end.start()].lower());text=''.join(c for c in body if c in ALPH[A]);assert len(text)>100000;norm=hashlib.sha256(text.encode()).hexdigest();collapsed=hashlib.sha256(' '.join(re.sub('[^'+ALPH[A][:-1]+']+',' ',body).split()).encode()).hexdigest();assert not{sha(p),norm,collapsed}&hashes
    (G/f'books/A{A}_{bid}.txt').write_text(text);books.append(dict(A=A,book=bid,url=url,raw_sha256=sha(p),normalized_sha256=norm,collapsed_sha256=collapsed));ids.add(bid);hashes.update([sha(p),norm,collapsed])
   except Exception:continue
   if sum(b['A']==A for b in books)==4:break
  assert sum(b['A']==A for b in books)==4,('TIME_OR_PUBLIC_SOURCE_LIMIT',A)
 menus=[menu_build(c['A'],c['shape'])for c in selected]
 freeze=dict(selected=selected,books=books,menus=menus,cap_native_seconds=300,limit=1,keywords='all A4 pairs',selection='first complete emitted witness',success='>=3/4 cases reach>=1007/1027, all residuals only at reset-leading positions and both legal keys exactly re-encrypt all9bodies; exact required when equivalence trivial',nulls='two995structural nulls per fresh plant, fixed seeds; all8 must exhaust EMPTY with0keys; any cap/key fails; no retry',execution='alphabets in ascending measured passing-cell wall cost; four positives then8nulls; after2positivecalls without any complete witness stop because3/4 is impossible;  stop remaining nulls after first failed negative; all outputs sealed before any answer comparison; unrun required calls prevent PASS',budget='do not start call unless300s plus60s overhead fits175machine-minute research cutoff;25reserved for closeout',seeds=dict(source='1013041000+100alphabet_index+i',key='1013042000+100alphabet_index+i',null='1013049000+100alphabet_index+2i+k',search='1013043000+100alphabet_index+i'),batch_source_sha256=sha(ROOT/'scripts/lg1013_batch_engine.cpp'),batch_binary_sha256=sha(G/'batch_engine'),model_sha256=sha(R/'MODELS1013.json'),ladder_sha256=sha(R/'LADDER1013.json'))
 write(R/'GATE_FREEZE1013.json',freeze)
 text='# GATE1013\n\n'+json.dumps(freeze,indent=2,ensure_ascii=False)+'\n';(R/'GATE1013.md').write_text(text)
 eye=dict(selected=selected,menus=menus,packet_sha256='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f',null_seeds='1013900000+4alphabet_index+i, i0..3',null_builder='unchanged959certificate/generator,947family forA27,942forA30; no redraw',rule='all four frozen Eye-parent null menus must exhaust EMPTY with0keys before any actual parent call; a cap/key blocks parent',order='real eligible entries then200D1decoys; uncalibrated shorter prefixes stay unrun and priced in request draft',cap_native_seconds=300,per_alphabet_wall_seconds=2400,global_research_cutoff_minutes=175,stop='first parent key triggers exact9body physical replay, frozenA27v3check, full text/key/commit in report; no further parent search',resume='only next untouched entry; completed/capped calls never retried; interrupted entry UNKNOWN; request unsubmitted',readability_source_sha256=sha(ROOT/'scripts/m74g_1014_v3.py'),owned_readability_sha256=sha(ROOT/'scripts/lg1013_v3.py'),Eye_helper_manifest_sha256=sha(R/'EYE_HELPERS1013.json'),Eye_runner_sha256=sha(ROOT/'scripts/lg1013_eye.py'),menu_builder_sha256=sha(ROOT/'scripts/lg1013_menus.py'),batch_controls_sha256=sha(R/'BATCH_CONTROLS1013.json'),kill_resume_sha256=sha(R/'KILL_RESUME1013.json'))
 write(R/'EYE_RUN_FREEZE1013.json',eye);(R/'EYE_RUN1013.md').write_text('# EYE_RUN1013\n\n'+json.dumps(eye,indent=2,ensure_ascii=False)+'\n')
 clock('stage4_frozen_before_plants',selected=selected)

def generate():
 clock('stage4_generate_begin');assert(R/'GATE_PUBLISHED1013.json').exists();f=read(R/'GATE_FREEZE1013.json');source=load_module(ROOT/'scripts/lg1013_sourceplant.py','gate_source');nulls=load_module(ROOT/'scripts/lg1013_nulls.py','gate_nulls');jobs=[]
 for cell in f['selected']:
  A=cell['A'];j=int(A==30)
  for i,b in enumerate(x for x in f['books']if x['A']==A):
   src=source.packet(f'A{A}',b['book'],1013041000+100*j+i);assert source.provenance(src)==1027;rng=random.Random(1013042000+100*j+i);q=list(range(83));rng.shuffle(q);w=[rng.randrange(A),rng.randrange(A),0,0];ct=PHYSICAL.encrypt('M61_A4',w,q,src['plaintext'],A);crib=[p[:n]for p,n in zip(src['plaintext'],cell['shape'])];write(G/f'answers/gate_A{A}_p{i}.json',dict(text=src['plaintext'],q=q,keyword=w,source=src))
   p=default(ct,crib,A,cap=300,limit=1);p['seed']=1013043000+100*j+i;path=G/f'inputs/gate_A{A}_p{i}_plant.json';write(path,p);jobs.append(dict(A=A,arm=cell['arm'],plant=i,kind='plant',path=str(path),sha256=sha(path)))
   for k in range(2):
    null,cert=nulls.null904(ct,1013049000+100*j+2*i+k,src['pairs']);assert null is not None and cert['label']=='NULL_CERTIFIED';p=default(null,crib,A,cap=300,limit=1);p['seed']=1013043000+100*j+i;path=G/f'inputs/gate_A{A}_p{i}_null{k}.json';write(path,p);write(G/f'inputs/gate_A{A}_p{i}_null{k}_cert.json',cert);jobs.append(dict(A=A,arm=cell['arm'],plant=i,kind=f'null{k}',path=str(path),sha256=sha(path)))
 write(R/'GATE_INPUT_SEAL1013.json',dict(jobs=jobs,answers_excluded_from_solver=True));clock('stage4_gate_inputs_sealed')

def run():
 clock('stage4_gate_begin');jobs=read(R/'GATE_INPUT_SEAL1013.json')['jobs'];summaries=[];records=[]
 for cell in read(R/'GATE_FREEZE1013.json')['selected']:
  A=cell['A'];failed=False;timed=False;no_witness=0;positive_futile=False;ordered=[x for kind in ['plant','null0','null1']for x in jobs if x['A']==A and x['kind']==kind]
  with Batch(A)as batch:
   for job in ordered:
    name=f'gate_A{A}_p{job["plant"]}_{job["kind"]}'
    if failed or positive_futile or timed or(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()+360>10500:
     timed=timed or not(failed or positive_futile);records.append(dict(name=name,A=A,plant=job['plant'],kind=job['kind'],status='NOT_RUN_FAILED_NEGATIVE'if failed else'NOT_RUN_POSITIVE_FUTILITY'if positive_futile else'NOT_RUN_TIME_LIMIT'));continue
    p=read(job['path']);hs,s=batch.solve(name,p,cell['arm']);summaries.append(s);records.append(dict(name=name,A=A,plant=job['plant'],kind=job['kind'],status=s['status'],keys=s['keys'],nodes=s['nodes'],seconds=s['wall_seconds']))
    if job['kind']=='plant':no_witness+=not hs;positive_futile=no_witness>=2
    elif not(s['status']=='EMPTY'and s['keys']==0):failed=True
 seal('GATE_OUTPUT_SEAL1013.json',summaries)
 from lg1013_ladder import physical_grade
 grades=[]
 for cell in read(R/'GATE_FREEZE1013.json')['selected']:
  A=cell['A'];rr=[r for r in records if r['A']==A];positive=[]
  for r in rr:
   if r['kind']!='plant':continue
   if r['status'].startswith('NOT_'):positive.append(dict(plant=r['plant'],pass_owner=False,status=r['status']));continue
   p=read(next(j['path']for j in jobs if j['A']==A and j['plant']==r['plant']and j['kind']=='plant'));hs=[json.loads(z)for z in(G/f'outputs/{r["name"]}.jsonl').read_text().splitlines()][:-1];ans=read(G/f'answers/gate_A{A}_p{r["plant"]}.json');g=physical_grade(p,hs,ans);positive.append(dict(plant=r['plant'],**g))
  passed=sum(g['pass_owner']for g in positive)>=3 and all(r['status']=='EMPTY'and r['keys']==0 for r in rr if r['kind']!='plant');verdict='PASS'if passed else'INCOMPLETE_TIME'if any(r['status']=='NOT_RUN_TIME_LIMIT'for r in rr)else'FAIL'
  grades.append(dict(A=A,arm=cell['arm'],rung=cell['rung'],verdict=verdict,positive_passes=sum(g['pass_owner']for g in positive),positives=positive,calls=rr))
 write(R/'GATE_RESULTS1013.json',dict(grades=grades,calls=len(summaries),keys=sum(s['keys']for s in summaries),caps=sum(s['status']=='UNKNOWN'for s in summaries)));clock('stage4_gate_complete',verdicts=[(g['A'],g['verdict'])for g in grades])
if __name__=='__main__':{'freeze':freeze,'generate':generate,'run':run}[sys.argv[1]]()
