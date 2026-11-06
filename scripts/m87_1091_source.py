from m87_1091_models import *
import urllib.request, unicodedata, ctypes
import numpy as np
defs(ROOT/'scripts/ct1085_sources.py',{'fetch'},globals())
def sources(slot,label):
 path=R/f'{label}_SOURCE1091.json'
 if path.exists():return read(path)['books']
 res=read(R/'RESERVATIONS1091.json');inv=read(G/'freshness_1091_inventory.json');old=set(inv['hashes']);selected=[];rejected=[]
 for bid in res['reserved_ids'][slot*40:slot*40+40]:
  assert bid not in inv['ids']
  try:
   b=fetch(bid);assert not {b['raw']['sha256'],b['normalized']['sha256'],b['collapsed_sha256'],b['normalized_newline_sha256']}&old,'Source hash already used'
   selected.append(b);print('SOURCE',label,bid,b['title'].replace('\n',' '),flush=True)
   if len(selected)==4:break
  except Exception as e:rejected.append(dict(book=bid,error=repr(e)));print('SOURCE_SKIP',bid,str(e),flush=True)
  write(path,dict(slot=slot,before_any_cohort_plant=True,books=selected,used_ids=[b['book'] for b in selected],rejected=rejected))
 write(path,dict(slot=slot,before_any_cohort_plant=True,books=selected,used_ids=[b['book'] for b in selected],rejected=rejected))
 assert len(selected)==4,'40source candidates exhausted'
 res['used_ids']=sorted(set(res['used_ids'])|{b['book'] for b in selected});write(R/'RESERVATIONS1091.json',res)
 checkpoint(label+' four disjoint public prose books before plants')
 return selected
# Pin-only pure functions, rebound to this task's directories. No old module side effects.
defs(ROOT/'scripts/rt1065_screen.py',{'independent_detect','frozen_detect','closure','merged','getmaps','commutation'},globals())
def build_detectors():
 for src,out in [('rt1065_native.cpp','independent.dylib'),('m61_core751.cpp','frozen751.dylib')]:
  subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts'/src),'-o',str(G/out)],check=True)
def base_source(seed,corpus):
 ns=dict(globals());tree=ast.parse((ROOT/'scripts/rt1065_controls.py').read_text())
 nodes=[z for z in tree.body if isinstance(z,ast.FunctionDef) and z.name in ['opening','lcp','plaintext'] or isinstance(z,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='COPIES' for t in z.targets)]
 exec(compile(ast.Module(body=nodes,type_ignores=[]),'pinned1065source1091','exec'),ns)
 return ns['plaintext'](seed,corpus),ns['COPIES']
def source_join(seed,corpus):
 (pt,prov),copies=base_source(seed,corpus);rng=random.Random(seed+5000);joins=[]
 pt[1][28:32]=pt[0][28:32];pt[1][36:49]=pt[0][36:49]
 for start in [24,32]:
  ref=pt[0][start:start+4]
  for attempt in range(100000):
   off=rng.randrange(len(corpus)-4);part=[ABC.index(c) for c in corpus[off:off+4]]
   if all(a!=b for a,b in zip(ref,part)) and (start!=24 or part[0]!=pt[2][24]):
    pt[1][start:start+4]=part;joins.append(dict(start=start,offset=off,attempts=attempt+1));break
  else:raise RuntimeError('100000 pointwise-different source-window cap')
 assert all(lcp(pt[i],pt[j])==k for i,j,k in TREE)
 assert [a==b for a,b in zip(pt[0][:49],pt[1][:49])]==MASK
 return pt,dict(base_windows=prov,bridges=joins,copies=copies),copies

def structural(ct):
 f=collections.Counter(sum(ct,[]));n=sum(map(len,ct))
 return dict(lengths=list(map(len,ct))==L,forks=sum(lcp(ct[i],ct[j])==k for i,j,k in TREE),mask49=[a==b for a,b in zip(ct[0][:49],ct[1][:49])]==MASK,doubles=sum(a==b for r in ct for a,b in zip(r,r[1:])),labels=len(f),pearson=sum((f[i]-n/83)**2/(n/83) for i in range(83)),max_count=max(f.values()))
def measures(ct,copies=None):
 hits=independent_detect(ct);assert hits==frozen_detect(ct)
 found=[]
 for i,s,j,u,n in copies or []:
  found.append(any(h['i']==i and h['j']==j and h['d']==u-s and min(h['t'],s+n)-max(h['s'],s)>=24 for h in hits))
 mm=merged(hits)
 return dict(**structural(ct),detected=len(hits),non_identity=sum(any(a!=b for a,b in h['arrows']) for h in hits),merged=len(mm['windows']),closures=mm['closures']['total'],noncommuting=commutation(hits)['noncommuting'],copies_found=sum(found),per_copy_found=found),hits
# Detector-power negative disrupts copies; recovery uses the different strict1084 law.
defs(ROOT/'scripts/ct1085_measure.py',{'loose_block_null'},globals())
def facts(ms):
 return dict(lengths=ms['lengths'],forks=ms['forks']==36,mask49=ms['mask49'],no_doubles=ms['doubles']==0,labels=ms['labels']==83,flat=ms['pearson']<=180,copies=ms['copies_found']>=12,non_identity=ms['non_identity']>=18,detected=ms['detected']>=18,merged=ms['merged']>=12,closures=ms['closures']>=7,noncommuting=ms['noncommuting']>=119)

def development():
 clock('stage1_measure_before');build_detectors();books=sources(0,'development');rows=[]
 for mi,name in enumerate(NAMES):
  clock('stage1_before_recipe',recipe=name);m=recipe(name);cases=[]
  for k,b in enumerate(books):
   seed=1091010000+k;pt,prov,copies=source_join(seed,(ROOT/b['normalized']['path']).read_text());sig=list(range(83));random.Random(1091013000+k).shuffle(sig);ct=encode(m,pt,sig);ms,hits=measures(ct,copies);child,nr=loose_block_null(ct,1091016000+100*mi+k);nm,nh=measures(child);checks=facts(ms);checks['power_null_zero']=nm['detected']==0
   artifact=G/f'plants/development_{name}_{k}.json';write(artifact,dict(recipe=m,seed=seed,book=b['book'],plaintext=pt,provenance=prov,copies=copies,naming=sig,ciphertext=ct,hits=hits,null=child,null_hits=nh,null_receipt=nr))
   cases.append(dict(seed=seed,book=b['book'],metrics=ms,null_metrics=nm,checks=checks,pass_=all(checks.values()),artifact=pin(artifact)))
  rows.append(dict(id=name,passes=sum(c['pass_'] for c in cases),transport_passes=sum(c['metrics']['copies_found']>=12 and c['null_metrics']['detected']==0 for c in cases),cases=cases))
  print('DEVELOPMENT',name,rows[-1]['passes'],[(c['metrics']['copies_found'],round(c['metrics']['pearson'],1),c['metrics']['noncommuting'],c['null_metrics']['detected']) for c in cases],flush=True)
  write(R/'SCREEN1091.json',dict(rows=rows))
 kept=[r['id'] for r in rows if r['passes']>=3][:6]
 status='FROZEN_SURVIVORS' if kept else 'MARATHON_NONE_TRANSPORTS' if not any(r['transport_passes']>=3 for r in rows) else 'MARATHON_NO_FULL_FACT_SURVIVORS'
 write(R/'PROPOSALS1091.json',dict(status=status,kept=kept,ranked_by='Exact unary matching (zero hiddenupdatebits) then frozen catalogue order; only simultaneous fullfact passers admitted.',rows=rows,proposal_freeze=pin(R/'CANDIDATES_FREEZE1091.json'),screens_order=['labelling invariant anatomy','copytransportmeasurement','exact hiddenupdatecount'],all_update_bits=0,no_eye_access=True))
 clock('stage1_complete',kept=kept,status=status)
 checkpoint('stage1 copy transport and exact public-update counts; freeze survivors')
if __name__=='__main__':development()
