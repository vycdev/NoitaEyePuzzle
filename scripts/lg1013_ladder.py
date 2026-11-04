import sys;sys.dont_write_bytecode=True
"""Frozen unknown-key ladder with decisive-failure stopping, no Eye access."""
from lg1013_run import *
import urllib.request,unicodedata
from lg1013_sources import inventory

SHAPES=[OPEN,[n//2 for n in OPEN],[0]*9]
def prepare():
 clock('stage3_prepare_begin');pilot=read(R/'PILOT1013.json');arms=pilot['passing_arms'];assert arms
 release=read(R/'RESERVATION_RELEASE1013.json');resolution=read(R/'RESERVATION_RESOLUTION1013.json');assert not resolution['pilot_collisions']
 ids,hs,metadata,filtered=inventory("_ladder");ids.update(release['all_reserved_or_used_ids']);hs.update(resolution['comparison_hashes']);ids.update(b['book']for b in read(R/'SOURCES1013.json')['chosen'])
 chosen=[];rejected=[];listing=(G/'books/fi_catalog.html').read_bytes();fi=sorted(set(map(int,re.findall(rb'/ebooks/(\d+)',listing))));random.Random(1013030000).shuffle(fi)
 for A,candidates in [(27,list(range(56003,56200))),(30,fi)]:
  for bid in candidates:
   if bid in ids:continue
   assert (datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()<5400,'90-minute source deadline'
   try:
    url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt';p=G/f'books/pg{bid}.txt'
    if not p.exists():p.write_bytes(urllib.request.urlopen(url,timeout=20).read())
    raw=p.read_text(encoding='utf-8-sig');start=re.search(r'\*\*\* START OF .*?\*\*\*',raw);end=re.search(r'\*\*\* END OF .*?\*\*\*',raw);lang=re.search(r'^Language:\s*(.*)',raw,re.M);assert start and end and lang and lang[1].strip()==('English'if A==27 else'Finnish')
    body=unicodedata.normalize('NFC',raw[start.end():end.start()].lower());text=''.join(c for c in body if c in ALPH[A]);assert len(text)>100000
    h=hashlib.sha256(text.encode()).hexdigest();collapsed=hashlib.sha256(' '.join(re.sub('[^'+ALPH[A][:-1]+']+',' ',body).split()).encode()).hexdigest();assert not{sha(p),h,collapsed}&hs
    (G/f'books/A{A}_{bid}.txt').write_text(text);chosen.append(dict(A=A,book=bid,url=url,raw_sha256=sha(p),normalized_sha256=h,collapsed_sha256=collapsed));ids.add(bid);hs.update([sha(p),h,collapsed]);print('ladder source',A,bid,flush=True)
   except Exception as e:rejected.append(dict(A=A,book=bid,reason=str(e)))
   if sum(b['A']==A for b in chosen)==4:break
  assert sum(b['A']==A for b in chosen)==4
 write(R/'LADDER_SOURCES1013.json',dict(chosen=chosen,rejected=rejected,metadata_manifests=len(metadata),source_release_sha256=sha(R/'RESERVATION_RELEASE1013.json'),source_resolution_sha256=sha(R/'RESERVATION_RESOLUTION1013.json')))
 write(R/'LADDER_FREEZE1013.json',dict(arms=arms,shapes=SHAPES,characters=list(map(sum,SHAPES)),plants_per_alphabet=4,reuse='same8fresh plants paired across arms/rungs, no across-rung independence claim',keyword='all A4 pairs, numeric order, free83-card naming',cap_native_seconds=300,limit=1,selection='first complete emitted physical witness',positive_rule='>=98%correct and every residual in leading-reset-symbol class with both complete legal keys re-encrypting all ciphertext; unique-text models require exact',cell_rule='at least3of4positives and every required negative exhaustiveEMPTY; negative caps fail;0xwrong cribs are N/A because no crib is supplied',negatives_per_alphabet_rung=dict(wrong_cribs=4,structural_nulls=2),futility='Frozen decisive-failure stop: after2failed positives, or any failed required negative, the cell cannot pass3/4-plus-all-negatives. Remaining prespecified calls are NOT_RUN_FUTILITY, never EMPTY. Four plant inputs are generated regardless. This is a verdict-complete early stop, not full-grid coverage.',deadline_utc=(START+datetime.timedelta(minutes=150)).isoformat(),time_stop='Do not start a call unless its300s cap plus60s overhead fits the150-minute stage3 deadline; remaining cells NOT_RUN_TIME_LIMIT.',seed_source='1013031000+100alphabet_index+plant',seed_key='1013032000+100alphabet_index+plant',seed_wrong='1013033000+100alphabet_index+plant',seed_null='1013039000+100alphabet_index+10rung+null',seed_search='1013034000+1000arm+100alphabet_index+10rung+plant'))
 clock('stage3_prepared')

def build_nulls():
 s=(ROOT/'scripts/n1x995_nulls.py').read_text().replace('from n1x995_common import *','from lg1013_common import *\nfrom lg1013_sourceplant import validate_framing\nimport collections\nOFF=[sum(L[:i])for i in range(9)]').replace('null995.dylib','null1013.dylib')
 p=ROOT/'scripts/lg1013_nulls.py';p.write_text('import sys;sys.dont_write_bytecode=True\n'+s)
 subprocess.run(['clang++','-O3','-std=c++17','-shared','-fPIC',str(ROOT/'scripts/lfn981_null_kernel.cpp'),str(ROOT/'scripts/lfn981_null_detect.cpp'),'-o',str(G/'null1013.dylib')],check=True)
 return load_module(p,'nulls1013')

def generate():
 clock('stage3_generate_begin');assert(R/'LADDER_FREEZE_PUBLISHED1013.json').exists();nulls=build_nulls();source=load_module(ROOT/'scripts/lg1013_sourceplant.py','ladder_source');books=read(R/'LADDER_SOURCES1013.json')['chosen'];jobs=[]
 for j,A in enumerate([27,30]):
  for i,b in enumerate(x for x in books if x['A']==A):
   src=source.packet(f'A{A}',b['book'],1013031000+100*j+i);assert source.provenance(src)==1027;rng=random.Random(1013032000+100*j+i);q=list(range(83));rng.shuffle(q);w=[rng.randrange(A),rng.randrange(A),0,0];ct=PHYSICAL.encrypt('M61_A4',w,q,src['plaintext'],A)
   wrong=source.packet(f'A{A}',b['book'],1013033000+100*j+i);write(G/f'answers/ladder_A{A}_p{i}.json',dict(text=src['plaintext'],q=q,keyword=w,source=src))
   for rung,shape in enumerate(SHAPES):
    cr=[p[:n]for p,n in zip(src['plaintext'],shape)];wr=[p[:n]for p,n in zip(wrong['plaintext'],shape)]
    assert rung==2 or cr!=wr
    # At0x no distinct wrong crib exists; retain fourN/A records explicitly.
    for kind,cipher,crib in [('plant',ct,cr),('wrong',ct,wr)]:
     packet=default(cipher,crib,A,cap=300,limit=1);path=G/f'inputs/ladder_A{A}_r{rung}_p{i}_{kind}.json';write(path,packet);jobs.append(dict(A=A,rung=rung,plant=i,kind=kind,path=str(path),sha256=sha(path)))
    if i<2:
     null,cert=nulls.null904(ct,1013039000+100*j+10*rung+i,src['pairs']);assert null is not None and cert['label']=='NULL_CERTIFIED';path=G/f'inputs/ladder_A{A}_r{rung}_p{i}_null.json';write(path,default(null,cr,A,cap=300,limit=1));write(G/f'inputs/ladder_A{A}_r{rung}_p{i}_null_cert.json',cert);jobs.append(dict(A=A,rung=rung,plant=i,kind='null',path=str(path),sha256=sha(path)))
 write(R/'LADDER_INPUT_SEAL1013.json',dict(jobs=jobs,answers_excluded_from_solver=True,four_plants_per_alphabet=True,source_checks=36,copied_blocks=18,zero_crib_wrong_control='identical to the positive packet; it cannot count as an independent wrong-crib negative and four wrong-crib records are N/A, not independent negative calls, because the frozen0xsolver receives no crib. Structural nulls still must exhaust empty.'))
 clock('stage3_inputs_sealed')

def physical_grade(p,hs,answer):
 if not hs:return dict(pass_owner=False,correct=0,total=1027,certificate=False)
 w=hs[0];t=verify(w,p);assert t is not None;correct=sum(a==b for x,y in zip(t,answer['text'])for a,b in zip(x,y));dif=[(b,k)for b,(x,y)in enumerate(zip(t,answer['text']))for k,(u,v)in enumerate(zip(x,y))if u!=v]
 legal=PHYSICAL.encrypt('M61_A4',answer['keyword'],answer['q'],answer['text'],p['a'])==p['ct'];cert=legal and all(k==0 for b,k in dif)
 return dict(pass_owner=correct>=1007 and cert,correct=correct,total=1027,differences=dif,certificate=cert,exact=not dif,independent_reencryption=True)

def run():
 clock('stage3_ladder_begin');freeze=read(R/'LADDER_FREEZE1013.json');jobs=read(R/'LADDER_INPUT_SEAL1013.json')['jobs'];cells=[];sums=[]
 for rung in range(3):
  for A in [27,30]:
   for arm in freeze['arms']:
    cell=dict(rung=rung,A=A,arm=arm,calls=[],status='RUNNING');celljobs=[x for x in jobs if x['A']==A and x['rung']==rung];ordered=[x for kind in ['plant','wrong','null']for x in celljobs if x['kind']==kind];failed_positives=0;futile=False;timed=False
    for job in ordered:
     name=f'ladder_A{A}_r{rung}_a{arm}_p{job["plant"]}_{job["kind"]}'
     if rung==2 and job['kind']=='wrong':
      cell['calls'].append(dict(name=name,kind='wrong',plant=job['plant'],status='NOT_APPLICABLE_NO_CRIB',negative_pass=None));continue
     if futile or timed:
      cell['calls'].append(dict(name=name,kind=job['kind'],plant=job['plant'],status='NOT_RUN_FUTILITY'if futile else'NOT_RUN_TIME_LIMIT'));continue
     elapsed=(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()
     if elapsed+360>9000:timed=True;cell['calls'].append(dict(name=name,kind=job['kind'],plant=job['plant'],status='NOT_RUN_TIME_LIMIT'));continue
     p=read(job['path']);p['seed']=1013034000+1000*arm+100*(A==30)+10*rung+job['plant'];hs,s=solve(name,p,arm);sums.append(s)
     # Seal each completed cell stream before opening its evaluator answer.
     seal(f'ladder_seal_{name}.json',[s]);verdict=dict(name=name,kind=job['kind'],plant=job['plant'],status=s['status'],keys=s['keys'],nodes=s['nodes'],evaluations=s.get('evaluations'),seconds=s['wall_seconds'])
     if job['kind']=='plant':
      ans=read(G/f'answers/ladder_A{A}_p{job["plant"]}.json');verdict.update(physical_grade(p,hs,ans));failed_positives+=not verdict['pass_owner'];futile=failed_positives>=2
     else:
      verdict['negative_pass']=s['status']=='EMPTY'and s['keys']==0;futile=not verdict['negative_pass']
     cell['calls'].append(verdict);write(G/'ladder_progress.json',cells+[cell])
    positives=[r for r in cell['calls']if r['kind']=='plant'];neg=[r for r in cell['calls']if r['kind']!='plant'];passes=sum(r.get('pass_owner',False)for r in positives)
    cell['positive_passes']=passes;cell['status']='TIME_LIMIT'if timed else'FAIL_DECISIVE'if futile else'PASS'if passes>=3 and all(r.get('negative_pass',False)for r in neg if r['status']!='NOT_APPLICABLE_NO_CRIB')else'FAIL';cells.append(cell);write(G/'ladder_progress.json',cells)
 seal('LADDER_OUTPUT_SEAL1013.json',sums)
 shortest={str(A):min((r['rung']for r in cells if r['A']==A and r['status']=='PASS'),default=None)for A in [27,30]}
 write(R/'LADDER1013.json',dict(cells=cells,shortest_passing_rung_index=shortest,rungs=['1x151','0.5x74','0x0'],calls=len(sums),key_calls=sum(s['keys']>0 for s in sums),capped_calls=sum(s['status']=='UNKNOWN'for s in sums),futility_untested=sum(r['status']=='NOT_RUN_FUTILITY'for c in cells for r in c['calls']),time_untested=sum(r['status']=='NOT_RUN_TIME_LIMIT'for c in cells for r in c['calls'])))
 clock('stage3_ladder_complete',shortest=shortest,calls=len(sums))
if __name__=='__main__':{'prepare':prepare,'generate':generate,'run':run}[sys.argv[1]]()
