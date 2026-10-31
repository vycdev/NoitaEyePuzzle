from campaign754 import *
from scipy.optimize import brentq
from scipy.special import log_ndtr
from scipy.stats import norm,spearmanr

def gauss_price(mu,sd,rho,target):
 scale=sd*rho
 if scale<=0:return {'kind':'extrapolation','bits':None,'reason':'nonpositive predictor scale'}
 def gain(x):return scale*math.exp(-x*x/2-.5*math.log(2*math.pi)-float(log_ndtr(-x)))
 if target>=mu:return {'kind':'extrapolation','bits':0.}
 x=brentq(lambda x:gain(x)-(mu-target),-10,1000)
 return {'kind':'extrapolation','bits':-float(log_ndtr(-x))/math.log(2),'selection_z':x,'target':target,'assumptions':'Gaussian key effect, Spearman used as Pearson proxy, conditional mean after lower-tail selection; not measured; unsupported in far tails and with weak predictor'}

def anatomy(pred):
 qs=readrows(G/'rectangle_keys.jsonl');rows=[]
 for q in qs:
  k=q['key'];lang=q['language'];pi=np.array(Law.FREQ[lang]['pi']);U=np.array(k['actions']);read=np.array(k['read']);Z=1-float(pi@pi);sizes=[];over=[];weights=[]
  for a in range(len(pi)):
   inv=np.argsort(U[a])
   for b in range(len(pi)):
    if a==b:continue
    delta=inv[U[b]];moved=delta!=np.arange(83);weight=pi[a]*pi[b]/Z;sizes.append(int(moved.sum()));over.append(float(pi@moved[read]));weights.append(weight)
  a=pred.analytic(k,lang);f={'trial':q['trial'],'language':lang,'P_A':a['P_A'],'P_E':pred.empirical(k,lang)['P_E'],'weighted_moved_size':float(np.dot(sizes,weights)),'weighted_reader_moved_overlap':float(np.dot(over,weights)),'predicted_total':predict_total(k,lang)['total'],'fixed_shuffle_sites':sum(i==v for i,v in enumerate(k['S'])),'shuffle_read_bank_overlap':sum(x in set(k['read']) for x in (k['S'][r] for r in k['read'])),'reader_stationary_mass':float(sum(pi)**2)};rows.append(f)
 features=['weighted_moved_size','weighted_reader_moved_overlap','predicted_total','fixed_shuffle_sites','shuffle_read_bank_overlap'];corr={}
 for f in features:
  vals=[];by={}
  for l in ['en','fi']:
   v=[r for r in rows if r['language']==l];c=float(spearmanr([r[f] for r in v],[r['P_A'] for r in v]).statistic) if len({r[f] for r in v})>1 else None;by[l]=c
   if c is not None:vals.append(c)
  corr[f]={'by_language':by,'pooled':float(np.tanh(np.mean(np.arctanh(np.clip(vals,-.999999999,.999999999))))) if vals else None}
 best=max(features,key=lambda f:abs(corr[f]['pooled']) if corr[f]['pooled'] is not None else -1);comparisons={}
 for l in ['en','fi']:
  v=sorted([r for r in rows if r['language']==l],key=lambda r:r['P_A']);comparisons[l]={'selected_rank1_of64':v[:1],'remaining_mean':{f:statistics.mean(r[f] for r in v[1:]) for f in features},'meaning':'posthoc bottom observed rank; not frozen1/64 population threshold and not K0_LATE'}
 save('ANATOMY.json',{'role':'LATE_DESCRIPTIVE','exposed_posthoc':True,'fork_law':'pi_a pi_b conditional a!=b, Delta=Ua^-1Ub','reader_overlap':'pi mass of readers inside Delta moved set, weighted over fork pairs','best_single_feature':best,'correlations_with_PA':corr,'rank_contrasts':comparisons});save('generated/anatomy_rows.json',rows)
 return best

def saved_strata(pred):
 clock('stage5_saved_strata_before');saved=readrows(OLD/'generated/main/rows.jsonl');by={(r['trial'],r['id']):r for r in saved};values=[];bounds=[0,125,135,140,145,150,175,200,250,1000000]
 for q in map(json.loads,open(OLD/'generated/main/packets.jsonl')):
  if q['control']:continue
  v=predict_total(q['key'],q['language'])['total'];values.append({'trial':q['trial'],'arm':q['id'],'language':q['language'],'value':v,'stratum':next(i for i in range(len(bounds)-1) if bounds[i]<=v<bounds[i+1])})
 out={};vby={(v['trial'],v['arm']):v for v in values}
 for arm in ['K0_LOW','SWAP_CROSS_025','SHUFFLE_LEAK_020']:
  out[arm]={}
  for j in range(len(bounds)-1):
   rs=[by[v['trial'],arm] for v in values if v['arm']==arm and v['stratum']==j]
   if rs:out[arm][str(j)]={'bounds':bounds[j:j+2],'summary':R.group_summary([augment(r) for r in rs])}
 comparisons={}
 for other in ['SWAP_CROSS_025','SHUFFLE_LEAK_020']:
  for j in range(len(bounds)-1):
   ts=[v['trial'] for v in values if v['arm']=='K0_LOW' and v['stratum']==j and vby[v['trial'],other]['stratum']==j];rs=[by[t,a] for t in ts for a in ['K0_LOW',other]]
   if rs:comparisons[other+'/'+str(j)]=compare(rs,'K0_LOW',other)
 save('SAVED_TOTAL_STRATA.json',{'role':'LATE_DESCRIPTIVE','no_new_draws':True,'strata':bounds,'conditioning':'each arm own exact iid predicted total; paired comparison only common source blocks with both arms in same stratum','groups':out,'paired_common_stratum':comparisons,'caveat':'posthoc conditioning need not isolate intervention effect; source main rows were sealed by751'});save('generated/saved_predicted_totals.json',values)
 subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'stage5_inputs754.cjs'),str(G/'book_frequencies.json')],check=True)
 books=json.loads((G/'book_frequencies.json').read_text());transport=collections.defaultdict(list);allvals=[]
 for q in map(json.loads,open(OLD/'generated/accepted_low_keys.jsonl')):
  k=q['key'];U=ints(sum(k['actions'],[]));read=ints(k['read'])
  for b in books:
   if len(b['pi'])!=len(read):continue
   pi=(C.c_double*len(read))(*b['pi']);outc=(C.c_double*12)();Law.law.prediction751(U,read,pi,len(read),12,outc);total=sum(outc[g-1]*sum(n-g for n in L) for g in range(2,13));transport[str(b['book'])].append(total);allvals.append({'trial':q['trial'],'book':b['book'],'total':total})
 save('LOW_BOOK_TRANSPORT.json',{'role':'LATE_DESCRIPTIVE','no_new_draws':True,'books':books,'summaries':{book:{'predicted_total':R.describe(v),'still_below150':event([x<150 for x in v])} for book,v in transport.items()},'interpretation':'751 accepted keys were filtered only under the single language reference table; new book totals are report-only and not new accepted keys'});save('generated/book_transport_values.json',allvals)
 clock('stage5_saved_strata_checkpoint')

def both(pred):
 clock('stage5_both_before');chosen=state()['chosen'];keys=[]
 for q in map(json.loads,open(OLD/'generated/accepted_low_keys.jsonl')):
  keys.append((pred.value(q['key'],q['language'],chosen),q))
 selected=sorted(keys,key=lambda x:(x[0],x[1]['trial']))[:128];server=Server();rows=[];hashes=[];chars=0;path=G/'both_packets.jsonl'
 try:
  with path.open('w') as fp:
   t=754900000;used=set()
   for ix,(value,oldq) in enumerate(selected):
    lang=oldq['language']
    while ('en' if t%9<3 else 'fi')!=lang or t in used:t+=1
    used.add(t);s=server.call({'mode':'sources','trials':[t]})[0]['source'];k=copy.deepcopy(oldq['key']);k['id']='K0_LOW_BOTH';legal(k);assert predict_total(k,lang)['total']<150
    q=dict(trial=t,id='K0_LOW_BOTH',language=lang,control=False,source_hash=digest(s['pt']),key_hash=digest(k),pt=s['pt'],key=k,book=s['book'],stage='both',historical_key_trial=oldq['trial'],PRED_E8=value)
    q['S']=[codec(k,p) for p in q['pt']];chars+=Run.physical_parent(q);r,H=score(q);q['H']=H;r['role_seal']=digest([t,q['id'],q['key_hash'],q['source_hash']]);r['book']=s['book'];r['PRED_E8']=value;rows.append(r);fp.write(canon(q)+'\n');hashes.append({'trial':t,'historical_key_trial':oldq['trial'],'object_hash':digest(q)});t+=1
    if ix<16:assert graph(H)==graph(H,True)
 finally:server.close()
 validate(rows);(G/'both_rows.jsonl').write_text(''.join(canon(r)+'\n' for r in rows));save('BOTH_TABLES.json',tables(rows));save('BOTH_BOOTSTRAP.json',R.bootstrap(rows,seed=754090300,reps=2000));save('BOTH_VALIDATION.json',{'status':'DONE','role':'LATE_DESCRIPTIVE','keys':128,'selected_from':1024,'selection':'global bottom eighth by frozen chosen predictor, ties historical trial','languages':dict(collections.Counter(r['language'] for r in rows)),'physical_characters':chars,'BFS_packets':16,'earlier_rows_reused':False,'warning':'keys passed751 filter only; predictor rank choice is descriptive, not a fresh1/64 threshold law'});save('generated/both_hashes.json',hashes);clock('stage5_both_checkpoint')

def main():
 clock('stage5_before');pred=Predictors();z=json.loads((D/'RECTANGLE.json').read_text());mu=statistics.mean(z['languages'][l]['E8']['mean'] for l in ['en','fi']);sd=z['pooled_corrected_key_SD']['value'];rho=z['predictor_correlations'][z['chosen']]['pooled_Spearman'];price={str(t):gauss_price(mu,sd,rho,t) for t in [.30,.227]}
 save('PRICE.json',{'role':'LATE_DESCRIPTIVE','baseline_mean':mu,'key_SD':sd,'rho_proxy':rho,'projected_shift_at1_64':z['projected_shift_at_1_64'],'Gaussian':price,'depths':{'0bits':'rectangle observed; crossed keys and sources','6bits':'NOT_RUN:Stage2 PREDICTOR_WEAK stop','9bits':'NOT_RUN:Stage2 stop, no frozen threshold'},'direct_joint_rate':{'K0':'NOT_RUN: independent main skipped by frozen stop; rectangle cells are not independent blocks','K0_LATE':'NOT_RUN'},'weak_predictor_warning':'Extrapolation has no validated tail predictive power, not a measured rarity price, not Eye key bits'})
 save('STAGE3_4_NOT_RUN.json',{'status':'NOT_RUN','reason':'frozen Stage2 PREDICTOR_WEAK:chosen pooled Spearman<.30','thresholds':'NOT_RUN','pilot':'NOT_RUN','power':'NOT_RUN','main':'NOT_RUN','arms':{a:'NOT_RUN' for a in ['K0','K0_LOW','K0_LATE','R_6_3','K0_LATE_NULL','K0_NULL','K0_LATE_DEEP']},'no_zero_substitution':True})
 best=anatomy(pred);both(pred);saved_strata(pred);ledger(complete=True,instrument='NOT_RUN_BY_FROZEN_STAGE2_STOP',powered='NOT_RUN_BY_FROZEN_STAGE2_STOP',stage5_done=True)
 label=finalizer({},state());save('FINAL_LABEL.json',{'label':label,'state_hash':digest(state()),'no_scoreboard_change':'PREDICTOR_WEAK supplies no key-law conclusion','feature':best});clock('stage5_checkpoint');print(canon({'label':label,'best_feature':best,'Gaussian_extrapolation':price}),flush=True)
if __name__=='__main__':main()
