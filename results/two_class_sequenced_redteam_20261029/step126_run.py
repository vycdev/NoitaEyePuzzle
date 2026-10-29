import os,sys,json,hashlib,time,datetime,math,statistics,collections,importlib.util
from pathlib import Path
os.environ.update({k:'1' for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE']});sys.dont_write_bytecode=True
P=Path(__file__).resolve().parent; ROOT=P.parents[1]; REF=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/two_class_deck_20261029'); OLD=ROOT/'results/two_class_redteam_20261029'; L1=Path('/Users/vycdev/code/NoitaEyePuzzle')
sys.path.insert(0,str(P));import step126_base as B
from scipy.stats import beta

def sha(p):
 p=Path(p).resolve(); b=p.read_bytes();return {'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def save(n,v): (P/n).write_text(json.dumps(v,indent=2,allow_nan=False)+'\n')
def verify(pins):
 for x in pins:
  if sha(x['path'])!=x:raise ValueError('pin drift '+x['path'])
def freeze():
 old=json.loads((OLD/'PROTOCOL.json').read_text()); ref=json.loads((REF/'PROTOCOL.json').read_text()); prov=json.loads((REF/'PROVENANCE.json').read_text()); man=json.loads((REF/'GENERATED_MANIFEST.json').read_text())
 assert sha(REF/'PROTOCOL.json')['sha256']==old['reference_protocol_sha256']; assert (REF/'PROTOCOL.sha256').read_text().split()[0]==old['reference_protocol_sha256']
 paths=[OLD/x for x in ['PROTOCOL.json','ALLOWLIST.json','REPLAY.json','SAVED_SCORE_AUDIT.json','DEPENDENCY_AUDIT.json','REPRODUCE.md','step113_rebuild.cjs','step113_independent.py','step113_run.py','step113_saved_receipts.py','step113_validate_returns.py']]+[REF/x for x in ['PROTOCOL.json','PROTOCOL.sha256','PROVENANCE.json','GENERATED_MANIFEST.json','REPRODUCE.md','PILOT.json','CONFIRM.json','VALIDATION.json','worker.cjs','common.py','independent.py','onset.py']]+[P/x for x in ['step126_run.py','step126_base.py','step126_rebuild.cjs','step126_independent.py']]
 for n in ['confirm_packets.jsonl','pilot_packets.jsonl','confirm_scores.jsonl','pilot_scores.jsonl']:
  pin=next(x for x in man['files'] if Path(x['path']).name==n); actual=sha(REF/'generated'/n);assert actual['sha256']==pin['sha256'] and actual['bytes']==pin['bytes'];paths.append(REF/'generated'/n)
 for x in json.loads((OLD/'DEPENDENCY_AUDIT.json').read_text()):
  path=ROOT/x['path'];assert sha(path)['sha256']==x['expected'];paths.append(path)
 for x in ref['source']['books']:
  path=L1/x['path'];h=sha(path);assert h['sha256']==x['sha256'] and h['bytes']==x['bytes'];paths.append(path)
 b=next(x for x in prov['inputs'] if x['path'].endswith('/scripts/b_decomposition_20261029.cjs'));assert sha(b['path'])['sha256']==b['sha256'];paths.append(Path(b['path']))
 for n,h in old['code_sha256'].items(): assert sha(OLD/n)['sha256']==h
 pins=[sha(x) for x in sorted(set(paths))]; out={'task':'step126 fixed one-cell sequenced redteam synthetic only','frozen_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'start_utc':'2026-10-29T14:12:45Z','cap_seconds':10800,'delivery_reserve_seconds':1200,'namespace':126000000,'development_seeds':[],'pilot_base':126020000,'confirmation_base':126200000,'permutation_seeds':[126090000,126090001],'allocation':'balanced ascending trial; 32 EN/32 FI pilot, 128 EN/128 FI confirmation, source paired, trial mod 9 assigns all nine books; no replacement','model':'unchanged 109 m16 L3 c=.015673386; U[p]=S[T[p]], keyed 41/42, whole-letter rejection, universal no-double, no state repair','shared':'109 RNG, Q.source, K.makeKey reader and uniform control, structure detector, card scorer and independent scatter/scalar; 113 rewritten key and pull encoder','precheck':'manifest-first 16 TC confirm and 8 uniform pilot, full replay and all saved score fields before any fresh packet; <=1e-9 scalar; exact integer/structure/UNKNOWN','pilot':'64 paired; 9999 fixed sign permutations each b,C6 p<.01; all six TC structure items >=7; mechanics all pass','confirmation':'256 paired; seal before aggregate; card v2 scalar rank 7/250, all structure >=26, S2 66 contained; corners >=13 and triples >=5. Rounded b>=110.904 C6>=32.5091324 S2<=66 E8<=.227; exact values sensitivity only','validation':'first 32 TC in manifest seed order, scatter/scalars/independent return counters; first 8 seed replay, pin recheck','pins':pins}
 save('PROTOCOL.json',out);digest=sha(P/'PROTOCOL.json')['sha256'];(P/'PROTOCOL.sha256').write_text(digest+'  PROTOCOL.json\n');save('ALLOWLIST.json',{'pins':pins,'no_eye_arrays':True});return out,digest

def precheck(protocol,digest):
 B.clock('before saved replay');B.replay(); diffs=[];err=0;count=0
 for stage,level,n in [('confirm',3,16),('pilot',0,8)]:
  scores={(s['trial'],s['m'],s['level']):s for s in B.rows(REF/'generated'/f'{stage}_scores.jsonl')}
  qs=[q for q in B.rows(REF/'generated'/f'{stage}_packets.jsonl') if q['m']==16 and q['level']==level][:n]
  for q in qs:
   v=scores[q['trial'],16,level]; a=B.I.measure(q,B.OPEN); c,_=B.C.score(q)
   for k in ('flatness','b','bc','T_b','T_bc','EW_b','C6','S2','E8'):
    if a[k] is None or v[k] is None:
     if a[k]!=v[k]:diffs.append([q['trial'],k,'null mismatch'])
    else:
     e=abs(a[k]-v[k]);err=max(err,e)
     if e>1e-9:diffs.append([q['trial'],k,e])
   for k in ('passages','extras','max_offsets','closures','closure_status','noncommuting','triangle_agreements','triangle_failures','hits','joint'):
    if c[k]!=v[k]:diffs.append([q['trial'],k,c[k],v[k]])
   count+=1
 verify(protocol['pins']); assert count==24 and not diffs and err<=1e-9,(count,diffs,err)
 save('PRECHECK_PASS.json',{'status':'PASS','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'protocol_sha256':digest,'input_and_code_hashes':protocol['pins'],'saved_TC':16,'saved_uniform':8,'max_scalar_error':err,'differences':diffs,'checks':'regenerated full key, transcript, ciphertext, source, detector and trace; 36 opening relations; pull and independent scatter; guards/doubles; six scalars, b/C6/S2/E8 and all saved structure scores/statuses'})
 B.clock('precheck passed before fresh draws')

def main():
 B.clock('before freeze');protocol,digest=freeze();B.clock('frozen before replay');precheck(protocol,digest)
 t=time.monotonic();B.clock('before pilot');p=B.collect(B.gen('pilot',B.jobs(126020000,64),126000000),'pilot');tc=[x for x in p if x['level']==3];ct=[x for x in p if x['level']==0];assert len(tc)==len(ct)==64 and all(a['trial']==b['trial'] for a,b in zip(tc,ct));pv={k:B.permutation([a[k]-b[k] for a,b in zip(tc,ct)],126090000+i) for i,k in enumerate(['b','C6'])};hits={k:sum(x['hits'][k] is True for x in tc) for k in B.C.THRESHOLDS};passed=all(v<.01 for v in pv.values()) and all(v>=7 for v in hits.values());duration=time.monotonic()-t;forecast=duration*5+120;save('PILOT.json',{'n_per_arm':64,'paired_permutation_p':pv,'structure':hits,'mechanical':128,'seconds':duration,'forecast_seconds_confirmation_and_validation':forecast,'PASS':passed});B.clock('pilot checkpoint')
 if not passed:save('STATUS.json',{'status':'PILOT FAILURE'});return
 remaining=B.END-time.time()-1200
 if forecast>remaining:save('STATUS.json',{'status':'INCOMPLETE','reason':'forecast exceeds remaining research budget'});return
 B.clock('before confirmation');path=B.gen('confirm',B.jobs(126200000,256),126000000);v=B.collect(path,'confirm');save('SEAL.json',{'packet':sha(path),'scores':sha(P/'generated/confirm_scores.jsonl'),'sealed_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()});B.clock('confirmation sealed before aggregation')
 tc=[x for x in v if x['level']==3];ctrl=[x for x in v if x['level']==0];packets=[q for q in B.rows(path) if q['level']==3];out={'TC':B.summarize(tc),'control':B.summarize(ctrl),'language':{k:B.summarize([x for x in tc if x['language']==k]) for k in ['en','fi']},'leave_one_book_out':{str(k):B.summarize([x for x in tc if x['book']!=k]) for k in sorted(set(x['book'] for x in tc))},'book_counts':dict(collections.Counter(str(q['book']['id']) for q in packets))}
 def dist(xs):
  x=sorted(xs);n=len(x);return {'min':x[0],'median':statistics.median(x),'central95':[x[math.ceil(.025*n)-1],x[math.ceil(.975*n)-1]],'max':x[-1]}
 cross=[];sh=[];fav=[]
 for q in packets:
  k=q['key'];F=set(k['regionF']);cross.append(sum((x in F)!=(y in F) for ps in k['pairs'] for x,y in ps)/sum(map(len,k['pairs'])));sh.append(len(k['shuffleCross']));f=set(k['favorites']);vals=[v for i,s in enumerate(q['S']) for v in s[B.OPEN[i]:]];fav.append(sum(x in f for x in vals)/len(vals))
 z=sh.count(0);out['key_prior']={'accepted_letter_cross_fraction':dist(cross),'favourite_output_mass':dist(fav),'common_shuffle_zero':z,'common_shuffle_zero_ci':[beta.ppf(.025,z,257-z) if z else 0,beta.ppf(.975,z+1,256-z) if z<256 else 1],'common_shuffle_cross_count':dist(sh)}
 x=out['TC']; compat=x['card']['pass'] and x['S2']['central95'][0]<=66<=x['S2']['central95'][1];out['compatibility_replicated']=compat;out['corner_lead_replicated']=compat and x['corner']>=13 and x['triple']>=5;out['v3_E8_containment']=x['E8']['central95'][0]<=.227<=x['E8']['central95'][1];save('CONFIRM.json',out);B.clock('after confirmation aggregation')
 spec=importlib.util.spec_from_file_location('onset',REF/'onset.py');onset=importlib.util.module_from_spec(spec);spec.loader.exec_module(onset);sample=sorted(packets,key=lambda q:q['trial'])[:32];err=0
 for q in sample:
  B.mechanical(q);a=B.I.measure(q,B.OPEN);sc,_=B.C.score(q);r=onset.recount(q['S']);assert a['S2']==r['S2']==q['values']['S2'];err=max(err,abs(a['E8']-r['E8']))
  for k in ('flatness','b','bc','T_b','T_bc','EW_b'):err=max(err,abs(a[k]-sc[k]))
  err=max(err,abs(a['b']-q['values']['b']),abs(a['C6']-q['values']['C6']))
 replayed=list(B.rows(B.gen('seed_replay',[{k:q[k] for k in ('m','level','c','trial')} for q in sample[:8]],126000000)));assert all(a==b for a,b in zip(sample,replayed));assert len(replayed)==8 and err<=1e-9;verify(protocol['pins']);save('VALIDATION.json',{'physical_decodes':32,'return_counter_agreements':32,'full_packet_seed_replays':8,'max_scalar_error':err,'all_pins_unchanged':True,'mechanical_packets':len(v)+len(p),'guards':0,'doubles':0});B.clock('validation checkpoint');save('STATUS.json',{'status':'COMPLETE'})
if __name__=='__main__':
 try:main()
 except Exception as e:
  save('STATUS.json',{'status':'INCOMPLETE','error':repr(e),'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()});raise
