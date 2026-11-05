from rp1048_pilot import *
import ctypes as C
def null_context():
 ns=dict(globals(),LENGTHS=L,OFF=[sum(L[:i])for i in range(9)])
 ns['lcp']=lambda x,y:next((i for i,(u,v)in enumerate(zip(x,y))if u!=v),min(len(x),len(y)))
 definitions(ROOT/'scripts/efrt959_nulls.py',{'Hit','pattern','equivalent','independent_blocks','masks','certificate','arr','generate','library','native_blocks'},ns)
 return ns
def freeze():
 clock('stage3_freeze_start');assert read(R/'CONTROLS1048.json')['status']=='PASS'
 subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/cl1035_null_kernel.cpp'),str(ROOT/'scripts/cl1035_null_detect.cpp'),'-o',str(G/'null_947.dylib')],check=True)
 subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/rp1048_simulate.cpp'),'-o',str(G/'simulate')],check=True)
 # Pin historical root sets through their authenticated manifest without using their contents.
 manifest=read(locate(ROOT/'results/cl_short_1035_20261104/generated/GENERATED_FILES1035.json'))
 rootpins=[p for p in manifest if re.search(r'/outputs/census_16_\d+_-1\.jsonl$',p['path'])or p['path'].endswith('TRUE_ROOTS_TARGET_FULL1035.json')]
 write(R/'ROOTSET_PINS1048.json',dict(historical_manifest=pin(locate(ROOT/'results/cl_short_1035_20261104/generated/GENERATED_FILES1035.json')),files=rootpins,contents_not_read=True))
 rows=read(R/'PILOT_RANKS1048.json');write(R/'EYE_FREEZE1048.json',dict(status='FROZEN_BEFORE_EYE_READ',stat_spec=pin(R/'STAT_SPEC1048.json'),scorer=pin(ROOT/'scripts/rp1048_stage3.py'),predictions=pin(R/'PREDICTIONS1048.json'),pilot=pin(R/'PILOT_RANKS1048.json'),chosen_k=rows['verdicts'],simulator=pin(G/'simulate'),simulation_source=pin(ROOT/'scripts/rp1048_simulate.cpp'),fit_samples=500,fit_roots='20best per alphabet per model;pilot true roots additionally simulated as calibration controls',fit_percentile='(0.5+count(simscore<observed)+0.5*count(equal))/(501)',fit_caveat='500draws cannot establish99.9percent tail exclusion;top20doesnotcoverfullrootdomain.LEADING_MISFIT unavailable atthisMCresolution;otherwiseFIT_UNCLEAR.',source_seeds='1048300000+1000*A+i,retry+100000',null_seeds=[1048900000+i for i in range(4)],null_library=pin(G/'null_947.dylib'),eye_access='builder authenticates public parent once solely to generate4nulls;Eye S and ranking evaluated once only after all4null statistics/scores sealed. No key,naming,plaintext orlanguage search.'))
 clock('stage3_frozen')
def nulls():
 clock('stage3_nulls_start');assert(R/'EYE_FREEZE1048.json').exists()
 raw=(ROOT/'data/derived/messages.json').read_bytes();assert hashlib.sha256(raw).hexdigest()=='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
 source=json.loads(raw)['messages']
 if isinstance(source,list):source={next(str(z[k])for k in ['name','id','key']if k in z):z for z in source}
 ct=[source[name]['values'][1:]for name in ['east1','west1','east2','west2','east3','west3','east4','west4','east5']]
 serial=(json.dumps(dict(ciphertext=ct),indent=2,sort_keys=True)+'\n').encode();assert hashlib.sha256(serial).hexdigest()=='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'
 (G/'inputs/eye_parent.json').write_bytes(serial)
 ctx=null_context();hits=ctx['independent_blocks'](ct);assert ctx['native_blocks'](ct,'947')==hits
 certs=[];out=[]
 for i in range(4):
  child,cert=ctx['generate'](ct,1048900000+i,'947',hits);assert cert['label']=='NULL_CERTIFIED';certs.append(cert);p=G/f'inputs/eye_null{i}.json';write(p,dict(ct=child));st=stats(child)
  rr=rank_packet('null'+str(i),st);out.append(dict(name='null'+str(i),statistic=st,rankings=rr,input=pin(p)))
 write(G/'NULL_CERTIFICATES1048.json',certs);write(R/'NULL_SEAL1048.json',dict(status='FOUR_NULLS_SCORED_BEFORE_EYE_STATISTIC',nulls=out,certificates=pin(G/'NULL_CERTIFICATES1048.json'),certified=4,eye_statistic_evaluations=0,parent_input_reads=1))
 clock('stage3_nulls_sealed')
def rank_packet(name,st):
 result=[];h=np.array(st['post_open']['hist'],dtype=float)
 for a in [27,30]:
  for model in ['CL','A4']:
   sc=table(a,model)@h;order=np.lexsort((np.arange(len(sc)),-sc));pr=np.exp(sc-sc.max());pr/=pr.sum();ent=float(-sum(pr[pr>0]*np.log2(pr[pr>0])))
   p=G/f'scores/{name}_{model}_A{a}.npy';op=G/f'scores/{name}_{model}_A{a}_order.npy';np.save(p,sc);np.save(op,order.astype('int32'))
   cuts=[dict(fraction=f,count=math.ceil(f*len(sc)),composite_softmax_mass=float(pr[order[:math.ceil(f*len(sc))]].sum()))for f in [.01,.05,.2]]
   result.append(dict(A=a,model=model,domain=len(sc),entropy_bits=ent,concentration_bits=math.log2(len(sc))-ent,entropy_interpretation='uncalibratedcomposite-softmaxconcentration;notkeyposterior',cuts=cuts,top20=[dict(id=int(x),keyword=keyword(int(x),a,model),score=float(sc[x]))for x in order[:20]],scores=pin(p),complete_order=pin(op)))
 return result
def eyes():
 clock('stage3_eye_statistic_start');assert(R/'NULL_SEAL1048.json').exists();ct=read(G/'inputs/eye_parent.json')['ciphertext'];st=stats(ct);rr=rank_packet('eye',st)
 import gzip,csv
 for row in rr:
  a,model=row['A'],row['model'];order=np.load(row['complete_order']['path']);sc=np.load(row['scores']['path']);path=G/f'ROOTPRIOR1048_{model}_A{a}_top20.csv.gz'
  with gzip.open(path,'wt',newline='')as fo:
   writer=csv.writer(fo);writer.writerow(['rank','root_id','w0','w1','w2','w3','score','top1percent','top5percent','top20percent'])
   for j,ident in enumerate(order[:math.ceil(.2*len(order))]):writer.writerow([j+1,int(ident),*keyword(int(ident),a,model),float(sc[ident]),j<math.ceil(.01*len(order)),j<math.ceil(.05*len(order)),True])
  row['top1_5_20_ranked_export']=pin(path)
 write(R/'ROOTPRIOR1048.json',dict(status='ONE_FROZEN_EYE_STATISTIC_AND_RANKING',statistic=st,rankings=rr,null_comparison=read(R/'NULL_SEAL1048.json')['nulls'],eye_statistic_evaluations=1,key_fits=0,naming_fits=0,text_fits=0))
 clock('stage3_eye_ranking_complete')
def fit():
 clock('stage3_fit_start');ctx=source_context();pilot=read(R/'PILOT_RANKS1048.json');eye=read(R/'ROOTPRIOR1048.json');allrows=[];samplepins=[]
 for a in [27,30]:
  books=[b['book']for b in read(R/'RESERVATIONS1048.json')['selected']if b['A']==a and b['role']=='pilot'];packets=[];retrycounts=[]
  for i in range(500):
   for retry in range(50):
    try:src=ctx['packet']('A'+str(a),books[i%len(books)],1048300000+1000*a+i+100000*retry);break
    except AssertionError as e:
     if str(e).find('CONDITIONED_PREFIX_ABSENT')<0:raise
   else:raise RuntimeError('FIT_SOURCE_CONSTRUCTION_EXHAUSTED')
   packets.append(src['plaintext']);retrycounts.append(retry)
  sourcepath=G/f'inputs/fit_A{a}_source.json';write(sourcepath,dict(books=books,seeds='1048300000+1000*A+i+100000*retry',retries=retrycounts,plaintexts=packets));samplepins.append(pin(sourcepath))
  for model in ['CL','A4']:
   best=next(r for r in eye['rankings']if r['A']==a and r['model']==model);ids=[r['id']for r in best['top20']]
   plants=[r for r in pilot['rows']if r['A']==a and r['model']==model];ids=list(dict.fromkeys(ids+[r['true_id']for r in plants]))
   ip=G/f'inputs/fit_{model}_A{a}.in';op=G/f'outputs/fit_{model}_A{a}.bin';hp=G/f'outputs/fit_{model}_A{a}_first_hist.txt'
   ip.write_text(' '.join(map(str,[len(ids),500,*ids,*(z for pt in packets for body in pt for z in body)]))+'\n')
   subprocess.run([str(G/'simulate'),str(a),model,str(G/f'tables/{model}_A{a}.dest'),str(G/f'tables/{model}_A{a}.logs'),str(ip),str(op),str(hp)],check=True,timeout=300)
   scores=np.fromfile(op,dtype='float64').reshape(len(ids),500);theory=table(a,model)
   # Independent physical replay for first simulation at each selected root.
   for j,line in enumerate(hp.read_text().splitlines()):
    vals=list(map(int,line.split()));ident=vals[0];reference=stats(encrypt(packets[0],keyword(ident,a,model),list(range(83)),a,model))['post_open']['hist'];assert vals[1:]==reference
    assert abs(float(theory[ident]@np.array(reference))-scores[j,0])<1e-8
   def percentile(samples,obs):return float((.5+sum(samples<obs)+.5*sum(abs(samples-obs)<=1e-10))/501)
   er=[];pr=[];eh=np.array(eye['statistic']['post_open']['hist'])
   for j,ident in enumerate(ids):
    if ident in [r['id']for r in best['top20']]:
     observed=float(theory[ident]@eh);percent=percentile(scores[j],observed);er.append(dict(id=ident,score=observed,percentile=percent,central98=.01<=percent<=.99,min_sim=float(scores[j].min()),max_sim=float(scores[j].max())))
    for plant in plants:
     if plant['true_id']==ident:
      observed=float(np.load(G/f'scores/{plant["name"]}.npy')[ident]);percent=percentile(scores[j],observed);pr.append(dict(name=plant['name'],id=ident,percentile=percent,central98=.01<=percent<=.99))
   allrows.append(dict(A=a,model=model,eye=er,pilots=pr,simulations_per_root=500,unique_roots=len(ids),scores=pin(op),first_simulation_physical_replays=len(ids)))
   write(R/'FIT1048.json',dict(status='IN_PROGRESS',rows=allrows))
 label='LEADING_FITS'if any(z['central98']for r in allrows for z in r['eye'])else'FIT_UNCLEAR'
 write(R/'FIT1048.json',dict(status='COMPLETE',label=label,rows=allrows,sources=samplepins,interpretation='Conditional scalar composite-score fit only;notplaintext,recovery,familyselectionoruniversalexclusion. Selectionof20bestrootsismultiplicity,notindependentevidence.',misfit_not_identifiable='500MCsamplesandonlytop20rootscannotcertify99.9percentall-rootexclusion.'))
 clock('stage3_fit_complete')
def overlap():
 clock('stage3_overlap_start');order=np.load(G/'scores/eye_CL_A27_order.npy');n=len(order);rank=np.empty(n,dtype=int);rank[order]=np.arange(n)
 manifest=read(locate(ROOT/'results/cl_short_1035_20261104/generated/GENERATED_FILES1035.json'));expected={r['path']:r for r in manifest};rows=[];before=0
 # Read only authenticated exact named root-census outputs; no text/menu/guess fitting.
 for j in range(949):
  old=f'/Users/vycdev/code/NoitaEyePuzzle-lane2/results/cl_short_1035_20261104/generated/outputs/census_16_{j}_-1.jsonl';p=locate(old);assert sha(p)==expected[old]['sha256'];rr=[json.loads(s)for s in p.read_text().splitlines()];rootrow=next(r for r in rr if 'survivor_ids'in r);roots=rootrow['survivor_ids']
  if not roots:continue
  before+=len(roots);rows.append(dict(entry=j,before=len(roots),cuts=[dict(fraction=f,roots=int(sum(rank[np.array(roots)]<math.ceil(f*n))))for f in [.01,.05,.2]]))
 assert len(rows)==218
 summary=[dict(fraction=f,entries_kept=sum(r['cuts'][k]['roots']>0 for r in rows),entries=218,total_roots_before=before,total_roots_after=sum(r['cuts'][k]['roots']for r in rows))for k,f in enumerate([.01,.05,.2])]
 # Historical plant root sets are exposed only after score seal and grading.
 p=locate(ROOT/'results/cl_short_1035_20261104/generated/TRUE_ROOTS_TARGET_FULL1035.json');assert sha(p)==expected[str(ROOT/'results/cl_short_1035_20261104/generated/TRUE_ROOTS_TARGET_FULL1035.json')]['sha256'];z=read(p)
 write(G/'overlap_entries.json',rows);write(R/'OVERLAP1048.json',dict(status='COMPLETE',summary=summary,entries=pin(G/'overlap_entries.json'),historical_plant_root_sets=pin(p),plant_sets_schema=str(type(z)),plant_fraction_status='seePILOT_ROOT_FRACTIONS1048'))
 write(G/'plant_root_sets_schema.txt',repr(z)[:800])
 clock('stage3_overlap_complete')
if __name__=='__main__':globals()[sys.argv[1]]()
