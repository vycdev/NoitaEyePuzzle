print('776_CAMPAIGN_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from reference776 import *
from reduce776 import *
from fastlow776 import FastServer as Server
pro=load(P/'PROTOCOL.json')

def keyfile(m,n,base):
 p=G/'main'/m/'keys.jsonl';p.parent.mkdir(parents=True,exist_ok=True);job=p.parent/'key_jobs.json'
 if p.exists():assert sum(1 for _ in rows(p))==n;return p
 clock('main_keys_before',machine=m,n=n)
 if m=='K0_LOW':
  with p.open('x')as f,Server()as server:
   for i in range(n):
    lang='en'if i//2%2==0 else'fi';bi=(0 if lang=='en'else 3)+(i//4%(3 if lang=='en'else 6));t=base+(-base)%9+i*9+bi;k=server.key(t,27 if lang=='en'else 30,lang);f.write(canon(dict(index=i,trial=t,language=lang,book_index=bi,key=k))+'\n')
    if i%64==0:f.flush();clock('main_keys_progress',machine=m,keys=i+1)
 else:
  save(job.name,dict(n=n,base=base+(-base)%9,machine=m),p.parent);child(['node','--single-threaded','--v8-pool-size=1',str(P/'keys776.cjs'),'keys',str(job),str(p)],'main_keys_'+m)
 assert sum(1 for _ in rows(p))==n;clock('main_keys_checkpoint',machine=m,n=n);return p

def validate_hit(n,a,b,mask):
 ca=n.encode(a);cb=n.encode(b)
 if n.kind<=1:assert ca==n.reference759(a)and cb==n.reference759(b)
 assert ca==inverse(n,a)and cb==inverse(n,b);hit,_,_=scan(ca,cb,mask);assert hit

def run_cell(m,nkeys,draws,base,bb,seedbase):
 clock('census_machine_before',machine=m,keys=nkeys,draws_per_key=draws);start=time.process_time();folder=G/'main'/m;folder.mkdir(parents=True,exist_ok=True);keypath=keyfile(m,nkeys,base);meta=[];counts=[np.zeros((nkeys,len(menu),len(mask['runs'])),np.uint64)for mask,menu in zip(pro['masks'],pro['menus'])];totalhits=0;hitsets=[collections.defaultdict(set),collections.defaultdict(set)]
 with(folder/'hits.jsonl').open('x')as hf,(folder/'objects.jsonl').open('x')as of:
  for ki,q in enumerate(rows(keypath)):
   if m=='TWIN41':q['key']=oddkey(q['key'],q['trial'])
   k=q['key'];n=Native(k);b=bb[q['book_index']];meta.append({x:q[x]for x in ['index','trial','language','book_index']});obj=dict(index=ki,key_hash=digest(k),book=q['book_index'],draws=draws,seed=[])
   for maski,(mask,menu)in enumerate(zip(pro['masks'],pro['menus'])):
    seed=seedbase+ki*2+maski;cap=max(64,draws//2);c,h,hh=n.census(b,mask,menu,seed,draws,cap)
    if h>cap:
     c2,h2,hh=n.census(b,mask,menu,seed,draws,h);assert h2==h and np.array_equal(c,c2)
    assert len(hh)==h and int(c[:,-1].sum())==h;counts[maski][ki]=c;obj['seed'].append(seed);obj['MASK'+str(maski+1)]=digest(c.tolist());totalhits+=h
    for z,si,a,ab in hh:
     assert {t for t in range(mask['end']+1)if a[t]!=ab[t]}==set(menu[si]);validate_hit(n,a,ab,mask);hitsets[maski][ki,si].add(z)
     row=dict(machine=m,index=ki,trial=q['trial'],key_hash=digest(k),mask=maski+1,S_index=si,S=menu[si],seed=seed,draw=z,left=a,right=ab);row['object_hash']=digest(row);hf.write(canon(row)+'\n')
   of.write(canon(obj)+'\n')
   if ki%64==0:clock('census_progress',machine=m,keys=ki+1,exact_hits_validated=totalhits,cpu=time.process_time()-start)
 for maski,c in enumerate(counts):np.save(folder/('MASK'+str(maski+1)+'.npy'),c)
 save('metadata.json',meta,folder);res={};alls=[]
 for maski,c in enumerate(counts):
  maskname='MASK'+str(maski+1);v=selected(c,pro['menus'][maski],draws,meta,776500000+(PRIMARY+REPORT).index(m)*2+maski);res[maskname]=v;test=np.arange(1,nkeys,2)
  # Full per-S table. Prefixes are cumulative exact-prefix hits at each run end, not marginal clock rates.
  rr=[]
  for si,S in enumerate(pro['menus'][maski]):
   x=c[test,si,-1];h=int(x.sum());nt=len(test)*draws;top=int(np.sort(x)[::-1][:max(1,math.ceil(.01*len(test)))].sum());lang=[]
   for l in ['en','fi']:
    ii=[i for i in test if meta[i]['language']==l];lh=int(c[ii,si,-1].sum());lang.append([l,lh,len(ii)*draws,len(ii)])
   rr.append([S,int(c[::2,si,-1].sum()),h,nt,len(test),h/nt,c[test,si].sum(axis=0).astype(int).tolist(),top/h if h else None,lang])
  compact(m+'_'+maskname+'_ALL_S.json',dict(machine=m,mask=maskname,columns=['S','training_hits','heldout_hits','heldout_trials','heldout_keys','heldout_rate','prefix_hits','top1pct_key_share','language_hits_trials_keys'],rows=rr))
 s1,s2=res['MASK1']['best_index'],res['MASK2']['best_index'];idx=res['MASK1']['heldout_indices'];joint=sum(len(hitsets[0].get((i,s1),set())&hitsets[1].get((i,s2),set()))for i in idx);joint_by_key=[len(hitsets[0].get((i,s1),set())&hitsets[1].get((i,s2),set()))for i in idx];nt=len(idx)*draws;product_conditional=float(np.mean(np.array(res['MASK1']['key_hits'])*np.array(res['MASK2']['key_hits']))/draws**2)
 save('SAME_KEY_'+m+'.json',dict(machine=m,paired_draw_hits=joint,trials=nt,rate=joint/nt,exact95=cp(joint,nt),conditional_key_product_estimate=product_conditional,marginal_product=res['MASK1']['rate']*res['MASK2']['rate'],scope='Same physical key and matched draw index; the two pair sources use independent per-mask seeds. Keywise product also uses different draw pairs. A zero paired count is an upper bound, not an estimate of impossibility.'))
 elapsed=time.process_time()-start;save('cell_result.json',res,folder);save('TIMING_'+m+'.json',dict(machine=m,keys=nkeys,draws_per_key=draws,exact_hits_all_S_validated=totalhits,cpu_including_python_and_validation=elapsed,clock=clock('census_machine_checkpoint',machine=m,keys=nkeys,cpu=elapsed,hits=totalhits)))
 return res

def run():
 clock('stage3_before');assert load(P/'PILOT_TABLES.json')['status']=='DONE';bb=books();pilot=load(P/'PILOT_TABLES.json')['machines'];target=1800.;draws={m:max(8,int(target/(4096*pilot[m]['seconds_per_draw_per_key']))//8*8)for m in PRIMARY};draws['K0']=max(draws['K0'],draws['R_6_3']);alloc=dict(primary_keys=4096,primary_target_cpu_seconds=target,primary_draws_per_key=draws,report_keys=512,report_target_cpu_seconds=30,report_order=REPORT,hard_stage3_stop_utc=datetime.datetime.fromtimestamp(STOP-3300,datetime.timezone.utc).isoformat(),stop_reason='Reserve Stage4 30min, Stage5 10min and final validation15min before delivery25min; unspent earlier-stage minutes fund generation and census.')
 save('MAIN_ALLOCATION.json',alloc);power={}
 for m in PRIMARY:
  power[m]={i:dict(expected_hits=pilot[m]['selected'][i]['rate']*2048*draws[m],heldout_trials=2048*draws[m],zero_count_upper=cp(0,2048*draws[m])[1])for i in ['MASK1','MASK2']}
 save('POWER.json',dict(status='DONE_BEFORE_MAIN',machines=power,rule='SIGNATURE_DELAY requires joint lower>=100 and each lower>=3; direct counts continue regardless of power. Pilot projections do not change the label or stop a rare cell.'))
 s=state();s['main']=True;seal(s);summary={}
 for j,m in enumerate(PRIMARY):
  assert time.time()<STOP-3300,'stage3 research reserve';summary[m]=run_cell(m,4096,draws[m],776100000+j*10000000,bb,776200000+j*10000000);save('primary_partial.json',summary,G)
 summary['LR']=likelihood(summary);save('PRIMARY_TABLES.json',clean_summary(summary));save('primary_full.json',summary,G);clock('primary_census_checkpoint',LR=summary['LR'])
 # Report-only arms are never pooled into a primary and never supply a label.
 reps={}
 for j,m in enumerate(REPORT):
  if time.time()>=STOP-3300:reps[m]=dict(status='NOT_RUN',reason='time reserve');continue
  kk=list(rows(G/(m+'_control_keys.jsonl')));begin=time.process_time()
  for q in kk[:16]:
   if m=='TWIN41':q['key']=oddkey(q['key'],q['trial'])
   nn=Native(q['key'])
   for mask,menu in zip(pro['masks'],pro['menus']):nn.census(bb[q['book_index']],mask,menu,776700000+j*1000+q['index'],128)
  cost=(time.process_time()-begin)/(16*128);d=max(8,int(30/(512*cost))//8*8);r=run_cell(m,512,d,806100000+j*10000000,bb,806200000+j*10000000);reps[m]=dict(status='DONE',selected={i:{k:v for k,v in q.items()if k not in ['bootstrap','key_hits','heldout_indices']}for i,q in r.items()});save('REPORT_ONLY_TABLES.json',reps)
 save('STAGE3_CHECKPOINT.json',dict(status='DONE',clock=clock('stage3_checkpoint'),primary={m:{i:dict(hits=summary[m][i]['hits'],keys=summary[m][i]['keys'],rate=summary[m][i]['rate'])for i in ['MASK1','MASK2']}for m in PRIMARY},report_status={m:q['status']for m,q in reps.items()}))
if __name__=='__main__':run()
