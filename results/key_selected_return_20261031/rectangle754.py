from predict754 import *
from reduce754 import tables,validate
import numpy as np
from scipy.stats import spearmanr
METRICS=['E8','S2','bin1_4','bin5_8','bin9_16','bin17_32','bin33_64','J']
def decompose(a):
 a=np.asarray(a,float);assert np.isfinite(a).all();mu=float(a.mean());r=a.mean(1);c=a.mean(0);t=float(np.mean((a-mu)**2));s=float(np.mean((r-mu)**2));k=float(np.mean((c-mu)**2));it=float(np.mean((a-r[:,None]-c[None,:]+mu)**2));assert abs(t-s-k-it)<1e-9
 kc=max(0.,k-it/a.shape[0]);sc=max(0.,s-it/a.shape[1]);ic=max(0.,t-kc-sc)
 return {'mean':mu,'total':t,'raw':dict(source=s,key=k,interaction=it),'raw_shares':{f:v/t if t else None for f,v in [('source',s),('key',k),('interaction',it)]},'corrected':dict(source=sc,key=kc,interaction=ic),'corrected_shares':{f:v/t if t else None for f,v in [('source',sc),('key',kc),('interaction',ic)]},'corrected_key_SD':math.sqrt(kc)}
def fisher_mean(v):return float(np.tanh(np.mean(np.arctanh(np.clip(v,-.999999999,.999999999)))))
def summary(rows,preds,reps=2000,seed=754090000):
 by={(r['language'],r['source_index'],r['key_index']):r for r in rows};rng=np.random.default_rng(seed);out={'languages':{},'predictor_correlations':{},'bootstrap':{'seed':seed,'reps':reps,'unit':'crossed whole keys and whole sources, independent within language'}};boots={};corrboots={p:[] for p in ['P_A','P_E']};pointcorr={p:[] for p in corrboots};sds=[];sdboot=[];allindices={}
 for lang in ['en','fi']:
  out['languages'][lang]={};boots[lang]={};ixs=rng.integers(0,8,(reps,8));ixk=rng.integers(0,64,(reps,64));allindices[lang]={'source':ixs.tolist(),'key':ixk.tolist()};mat={}
  for f in METRICS:
   a=np.array([[by[lang,i,j][f] for j in range(64)] for i in range(8)],float);assert np.isfinite(a).all(),'undefined rectangle requires complete-case rectangle, not imputation';mat[f]=a;d=decompose(a);bs=[decompose(a[ixs[b]][:,ixk[b]]) for b in range(reps)];boots[lang][f]=bs
   for typ in ['raw_shares','corrected_shares']:
    d[typ+'_95']={k:np.quantile([v[typ][k] for v in bs],[.025,.975]).tolist() for k in ['source','key','interaction']}
   d['corrected_key_SD95']=np.quantile([v['corrected_key_SD'] for v in bs],[.025,.975]).tolist();out['languages'][lang][f]=d
  sds.append(out['languages'][lang]['E8']['corrected']['key']);sdboot.append(np.array([v['corrected']['key'] for v in boots[lang]['E8']]))
  for p in ['P_A','P_E']:
   pv=np.array([preds[lang][j][p] for j in range(64)]);c=float(spearmanr(pv,mat['E8'].mean(0)).statistic);pointcorr[p].append(c)
   cb=[float(spearmanr(pv[ixk[b]],mat['E8'][ixs[b]][:,ixk[b]].mean(0)).statistic) for b in range(reps)];corrboots[p].append(np.array(cb));out['languages'][lang][p]={'Spearman':c,'interval95':np.quantile(cb,[.025,.975]).tolist()}
 for p in pointcorr:
  pooled=fisher_mean(pointcorr[p]);boot=np.tanh(np.mean(np.arctanh(np.clip(np.array(corrboots[p]),-.999999999,.999999999)),axis=0));out['predictor_correlations'][p]={'pooled_Spearman':pooled,'pooled95':np.quantile(boot,[.025,.975]).tolist(),'by_language':dict(zip(['en','fi'],pointcorr[p]))}
 sd=math.sqrt(sum(sds)/2);bs=np.sqrt(np.mean(sdboot,axis=0));out['pooled_corrected_key_SD']={'value':sd,'interval95':np.quantile(bs,[.025,.975]).tolist()};chosen=max(['P_A','P_E'],key=lambda p:out['predictor_correlations'][p]['pooled_Spearman']);out['chosen']=chosen;out['projected_shift_at_1_64']={'kind':'projection','formula':'2.52 * Spearman * corrected key SD','value':2.52*out['predictor_correlations'][chosen]['pooled_Spearman']*sd};out['E8_NOT_KEYED']=out['pooled_corrected_key_SD']['interval95'][1]<.03;out['PREDICTOR_WEAK']=out['predictor_correlations'][chosen]['pooled_Spearman']<.30
 return out,{'indices':allindices,'components':boots}

def preseal():
 # Actual rectangle reducer, bootstrap and full-row adapter are rehearsed before packet1.
 from reduce754 import fixture_rows,finalizer,renderer
 a=np.arange(8)[:,None]+np.arange(64)[None,:]*2.;d=decompose(a);assert d['raw']['interaction']==0 and d['corrected']['key']==float(np.var(np.arange(64)*2.))
 a=np.full((8,64),.1);assert decompose(a)['total']<1e-30
 rs=fixture_rows();validate(rs);b=R.bootstrap(rs,seed=754090100,reps=2000);empty=G/'preseal_empty';empty.mkdir(exist_ok=True);(empty/'rows.jsonl').write_text(''.join(canon(r)+'\n' for r in rs));assert canon(b)==canon(R.bootstrap(readrows(empty/'rows.jsonl'),seed=754090100,reps=2000));z=tables(rs);assert canon(z)==canon(tables(readrows(empty/'rows.jsonl')))
 save('PRE_STAGE2_REDUCER_CONTROLS.json',{'status':'DONE','rectangle_additive_fixture':d,'whole_block_resamples':2000,'serialized_rows':len(rs),'bootstrap_hash':digest(b),'table_hash':digest(z),'empty_rebuild':True})
 fixture=[];pv={l:[{'P_A':.2+j*.001,'P_E':.3+j*.001} for j in range(64)] for l in ['en','fi']}
 for l in ['en','fi']:
  for i in range(8):
   for j in range(64):
    r={'language':l,'source_index':i,'key_index':j}
    for f in METRICS:r[f]=.2+i*.001+j*.002
    fixture.append(r)
 z1,b1=summary(fixture,pv);z2,b2=summary(json.loads(canon(fixture)),json.loads(canon(pv)));assert canon(z1)==canon(z2) and canon(b1)==canon(b2)
 save('PRE_STAGE2_RECTANGLE_REHEARSAL.json',{'status':'DONE','source_key_resamples':2000,'metrics':METRICS,'canonical_summary':digest(z1),'canonical_resamples':digest(b1),'serialized_rebuild':True})
 c=json.loads((D/'CONTROL_CHECKLIST.json').read_text())
 for name in ['rectangle_reducer','whole_key_source_bootstrap2000','whole_block_bootstrap2000','power_finalizer']:c['entries'][name]['receipt']='PRE_STAGE2_RECTANGLE_REHEARSAL.json; PRE_STAGE2_REDUCER_CONTROLS.json; CONSUMER_CONTROLS.json'
 for name in ['P_A','P_E','PRED_S2','predicted_bin1_4','predicted_bin5_8']:c['entries'][name]['receipt']='PREDICTOR_CONTROLS.json; CONSUMER_CONTROLS.json'
 save('CONTROL_CHECKLIST.json',c);pins={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in D.iterdir() if p.suffix in ['.py','.cjs','.cpp','.md']};save('PRE_STAGE2_SEAL.json',{'utc':clock('before_first_stage2_packet')['utc'],'pins':pins,'checklist_hash':digest(c)})

def stage2():
 clock('stage2_before');preseal();pred=Predictors();keys={l:[] for l in ['en','fi']};sources={l:[] for l in keys};jobs=[]
 for li,lang in enumerate(keys):
  for j in range(64):jobs.append(dict(A=27 if lang=='en' else 30,language=lang,trial=754100000+li*10000+j))
 p,sec=node('keys',jobs,'rectangle_keys')
 for q in readrows(p):keys[q['language']].append(q)
 sj=[]
 for li,lang in enumerate(keys):
  t=754120000+li*1000
  while sum(q['language']==lang for q in sj)<8:
   if ('en' if t%9<3 else 'fi')==lang:sj.append(dict(trial=t,language=lang))
   t+=1
 p,sec=node('sources',sj,'rectangle_sources')
 for q in readrows(p):sources['en' if q['source']['A']==27 else 'fi'].append(q)
 preds={l:[] for l in keys};rows=[];packet=G/'rectangle_packets.jsonl';chars=0;hashes=[]
 with packet.open('w') as fp:
  for lang in keys:
   for j,keyq in enumerate(keys[lang]):
    k=keyq['key'];legal(k);preds[lang].append({'trial':keyq['trial'],**pred.analytic(k,lang),**pred.empirical(k,lang)})
    for i,sq in enumerate(sources[lang]):
     s=sq['source'];q=dict(trial=754140000+(0 if lang=='en' else 10000)+j*8+i,id='K0',language=lang,control=False,pt=s['pt'],key=k,source_hash=digest(s['pt']),key_hash=digest(k),book=s['book'],stage='rectangle',key_index=j,source_index=i)
     q['S']=[codec(k,p) for p in q['pt']];chars+=Run.physical_parent(q);r,H=score(q);q['H']=H
     r.update(key_index=j,source_index=i,book=q['book'],role_seal=digest([q['trial'],q['id'],q['key_hash'],q['source_hash']]))
     for f,(a,b) in zip(METRICS[2:7],[(0,4),(4,8),(8,16),(16,32),(32,64)]):r[f]=sum(r['lag_counts'][a:b])
     rows.append(r);fp.write(canon(q)+'\n');hashes.append({'trial':q['trial'],'object_hash':digest(q)})
    if (j+1)%8==0:print('rectangle',lang,j+1,flush=True)
 (G/'rectangle_rows.jsonl').write_text(''.join(canon(r)+'\n' for r in rows));validate(rows);save('generated/rectangle_predictors.json',preds);z,b=summary(rows,preds);save('RECTANGLE.json',z);save('generated/rectangle_bootstrap.json',b);save('generated/rectangle_hashes.json',hashes)
 save('RECTANGLE_VALIDATION.json',{'status':'DONE','packets':len(rows),'physical_characters':chars,'missing_E8':sum(r['E8'] is None for r in rows),'key_source_crossing':'64x8 perlanguage','object_manifest_hash':digest(hashes)})
 ledger(complete=z['E8_NOT_KEYED'] or z['PREDICTOR_WEAK'],E8_not_keyed=z['E8_NOT_KEYED'],predictor_weak=z['PREDICTOR_WEAK'],chosen=z['chosen'],stage2_done=True)
 save('CHOSEN_PREDICTOR.json',{'chosen':z['chosen'],'frozen_after':'Stage2','predictor_correlations':z['predictor_correlations'],'main_selection_unchanged':True});clock('stage2_checkpoint');print(canon({'chosen':z['chosen'],'correlations':z['predictor_correlations'],'keySD':z['pooled_corrected_key_SD'],'E8_NOT_KEYED':z['E8_NOT_KEYED'],'PREDICTOR_WEAK':z['PREDICTOR_WEAK']}),flush=True)
if __name__=='__main__':stage2()
