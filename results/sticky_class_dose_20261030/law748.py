from common748 import *
import subprocess,ctypes
import numpy as np
def prediction(k,pi):
 assert k['kind']=='K0' and k['d']==0
 read=np.asarray(k['read']);u=np.asarray(k['actions']);A=len(read);n=len(k['deck']);inv=np.argsort(u,axis=1)
 assert not any(k['read'][a] in [k['actions'][a][p] for p in k['read']] for a in range(A))
 rho=np.zeros(n);np.add.at(rho,read,pi);eta=np.zeros(n);np.add.at(eta,inv[np.arange(A),read],pi)
 mat=np.zeros((n,n));np.add.at(mat,(np.broadcast_to(np.arange(n),(A,n)),inv),np.broadcast_to(pi[:,None],(A,n)))
 assert np.allclose(mat.sum(axis=1),1,rtol=0,atol=2e-15)
 v=eta.copy();out=[]
 for g in range(1,65):
  if g>=2:out.append(float(v@rho))
  v=v@mat
 return out
def node(mode,src,dst=None):
 cmd=['node','--single-threaded','--v8-pool-size=1',str(P/'machine748.cjs'),mode,str(src)]
 if dst:cmd.append(str(dst))
 subprocess.run(cmd,env=env(),check=True,stdout=subprocess.DEVNULL)
def run():
 start=clock('stage1_before');node('freq',P/'FREQUENCIES.json');freq=load(P/'FREQUENCIES.json');js=[]
 for lang,A in [('en',27),('fi',30)]:
  for i in range(4096):js.append(dict(trial=748400000+(0 if lang=='en' else 10000)+i,A=A,arms=['K0']))
 save('law_jobs.json',js,G);node('keys',G/'law_jobs.json',G/'law_keys.jsonl');clock('stage1_keys_checkpoint')
 opp=np.array([sum(max(0,n-g) for n in L) for g in range(2,65)]);values={'en':[],'fi':[]};samples=[];allpred=[]
 for q in stream(G/'law_keys.jsonl'):
  lang='en' if q['A']==27 else 'fi';pi=np.asarray(freq[lang]['pi']);p=prediction(q['key'],pi);total=float(np.asarray(p[:11])@opp[:11]);values[lang].append(total)
  row=dict(trial=q['trial'],language=lang,p=p,total=total,key_hash=q['key_hash']);allpred.append(row)
  if sum(x['language']==lang for x in samples)<32:samples.append(dict(**q,language=lang,p=p,total=total))
 with (G/'law_predictions.jsonl').open('w') as f:
  for r in allpred:f.write(canonical(r)+'\n')
 save('IID_EXPECTED_BEFORE_SIMULATION.json',dict(status='SEALED_EXPECTED',windows_per_key=65536,error_method='Bernstein union bound over64keys*63gaps, alpha=.01; fixed-key iid streams length65 with independent reset windows; PRNG simulation',keys=[{k:q[k] for k in ('trial','id','A','language','key_hash','p','total')} for q in samples]))
 clock('stage1_expected_sealed')
 subprocess.run(['clang++','-O2','-std=c++17','-dynamiclib',str(P/'iid748.cpp'),'-o',str(G/'iid748.dylib')],env=env(),check=True)
 lib=ctypes.CDLL(str(G/'iid748.dylib'));lib.iid748.argtypes=[ctypes.POINTER(ctypes.c_int),ctypes.POINTER(ctypes.c_int),ctypes.POINTER(ctypes.c_double),ctypes.c_int,ctypes.c_int,ctypes.c_uint64,ctypes.POINTER(ctypes.c_longlong)]
 audits=[];alpha=.01;log=math.log(2*64*63/alpha);m=65536
 for q in samples:
  pi=np.asarray(freq[q['language']]['pi']);inv=np.argsort(q['key']['actions'],axis=1).astype(np.int32);read=I.ints(q['key']['read']);ar=I.ints(inv.ravel().tolist());probs=(ctypes.c_double*len(pi))(*pi);out=(ctypes.c_longlong*64)();lib.iid748(read,ar,probs,q['A'],m,748040000+q['trial'],out)
  observed=np.array(list(out)[1:])/m;p=np.asarray(q['p']);err=np.sqrt(2*p*(1-p)*log/m)+2*log/(3*m);ok=bool(np.all(np.abs(observed-p)<=err));assert list(out)[0]==0 and ok,(q['trial'],float(np.max(abs(observed-p)-err)))
  audits.append(dict(trial=q['trial'],language=q['language'],pass_all_gaps=ok,max_absolute_error=float(np.max(abs(observed-p))),max_bound=float(max(err)),no_double_count=int(out[0]),observed=observed.tolist(),bound=err.tolist()))
 save('IID_SIMULATION.json',dict(status='PASS',keys=64,windows_each=m,characters=64*m*65,alpha_familywise=alpha,all_expected_written_first=True,rows=audits))
 clock('stage1_iid_checkpoint')
 saved=load(P/'SAVED_GAPS.json');res={}
 for lang,x in values.items():
  k=sum(t<150 for t in x);ci=I.cp(k,len(x));res[lang]=dict(n=len(x),fraction_below150=event(k,len(x)),bits=-math.log2(k/len(x)) if k else 'INF_POINT_ESTIMATE',bits95=[-math.log2(ci[1]),-math.log2(ci[0]) if ci[0] else 'INF'],predicted_total=dict(**dist(x),mean=statistics.mean(x)))
 pmean=np.mean([r['p'] for r in allpred],axis=0);res['pooled']=dict(n=len(allpred),predicted_gap_means=(pmean*opp).tolist(),predicted_total=float(pmean[:11]@opp[:11]),saved_prose_gap_means=saved['all4096_short_means']['K0'],prose_minus_iid=[x-y for x,y in zip(saved['all4096_short_means']['K0'],pmean*opp)],source_limit='Saved prose is not iid. Pooled iid mixes equal EN/FI key counts and one pinned frequency table/language; not a model fit.')
 save('KEY_LAW_LEVEL.json',dict(status='PASS',law='K0 from unchanged740 factory, fresh748 trial namespace;4096 keys per language',ceiling=150,strict_below=True,conditional_only=True,no_key_recovered=True,assumption_failures=[],results=res))
 # All positive-dose expectations precede natural blocks; same64 balanced keys.
 js=[dict(trial=748450000+i,A=27 if i%2==0 else 30,arms=['K0',*CELLS]) for i in range(64)];save('dose_prediction_jobs.json',js,G);node('keys',G/'dose_prediction_jobs.json',G/'dose_prediction_keys.jsonl');by=collections.defaultdict(list)
 for q in stream(G/'dose_prediction_keys.jsonl'):
  lang='en' if q['A']==27 else 'fi';p=prediction(q['key'],np.array(freq[lang]['pi']));by[q['id'],lang].append(float(np.array(p[:11])@opp[:11]))
 predictions={a:{lang:dict(**dist(by[a,lang]),mean=statistics.mean(by[a,lang])) for lang in ('en','fi')} for a in ['K0',*CELLS]}
 save('PREDICTIONS.json',dict(before_stage2=True,level=predictions,direction=dict(SHUFFLE_LEAK='total falls toward chance at intermediate doses; near1 may introduce odd/even alternation',READER_SPREAD='total U shaped with minimum near balanced probability mass across F/N; E8 may fall if stickiness carries early returns',SWAP_CROSS='total falls as cross class transport rises; E8/S2/J co-movement is measured rather than assumed'),no_price_kill='No J/S2 kill; floors and map prices are outcomes'))
 subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'certify748.cjs'),str(G/'legality_full.json')],env=env(),check=True)
 full=load(G/'legality_full.json');save('LEGALITY.json',{k:v for k,v in full.items() if k!='rows'}|dict(rows_pin=pin(G/'legality_full.json'),signature_summary={a:dict(reachable=dist([r['signature']['reachable_sites'] for r in full['rows'] if r['id']==a]),flip_keys=sum(r['signature']['universal_flip_coloring'] for r in full['rows'] if r['id']==a)) for a in ['K0','R_6_3',*CELLS]}));assert not full['shapes_dropped']
 clock('stage1_checkpoint');assert time.monotonic()-start<3300
if __name__=='__main__':run()
