print('782_COHORT_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from base782 import *
import reduce782 as V
def keys(jobs,folder):
 folder.mkdir(parents=True,exist_ok=True);job=folder/'jobs.json';out=folder/'keys.jsonl';job.write_text(canon(jobs))
 if not out.exists():
  tag='keys_'+folder.parent.name+'_'+folder.name;p=subprocess.Popen([str(G/'watch782'),tag,'0',str(D/'keyexec782.py'),str(job),str(out),str(folder/'pins.json')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT);p.stdin.close();log=p.stdout.read().decode();rc=p.wait();(folder/'launch.log').write_text(log);assert rc==0,log
 kk={r['trial']:r for r in rows(out)};assert len(kk)==len(jobs);return kk
def run(stage,n=4096,irnull=1536,knull=1024,rep=1024):
 n,irnull,knull,rep=map(int,[n,irnull,knull,rep]);clock(stage+'_before');st=state();assert st['controls_done'];native();folder=G/stage;folder.mkdir(exist_ok=True);assert not(folder/'rows.jsonl').exists()
 base=782100000 if stage=='pilot'else 782200000;reserve=max(128,n//8);candidates=list(range(n+reserve))
 jobs=[dict(trial=base+i,index=i,A=len(S.book_for(i)['alphabet']),language=S.book_for(i)['language'],low=stage=='main'and i<rep+reserve)for i in candidates];kk=keys(jobs,folder/'keys')
 start=time.monotonic();counts=collections.Counter();times=collections.Counter();dropped=[];admitted=[];nextindex=[0,1];attempts=[]
 with(folder/'rows.jsonl').open('x')as rf,(folder/'packets.jsonl').open('x')as pf,(folder/'sources.jsonl').open('x')as sf,(folder/'drops.jsonl').open('x')as df:
  for ordinal in range(n):
   arms=[a for a in PRIMARY if st['built'].get(a)=='BUILT']+(['K0_W1','R63_W2']if stage=='pilot'else[])+([]if stage=='pilot'or ordinal>=rep else REPORT)
   while True:
    i=nextindex[ordinal%2];nextindex[ordinal%2]+=2;assert i in candidates,'candidate reserve';t=base+i;attempts.append(i);ss={};bad=[];nv=[]
    for a in arms:
     tag=text_tag(a)
     if tag in ss:continue
     t0=time.monotonic()
     try:s=source782(t,i,a)
     except ValueError as e:nv.append(dict(arm=a,message=str(e)));continue
     times['source']+=time.monotonic()-t0;ss[tag]=s
     bb=global_no24(s['pt'])
     if bb:bad.append(dict(arm=a,text_tag=tag,source_hash=s['source_hash'],runs=bb))
    if bad or nv:
     drop=dict(trial=t,index=i,ordinal=ordinal,language='en'if i%2==0 else'fi',global_failures=bad,no_value=nv,dropped_from_all_cells=True,source_hashes={tag:s['source_hash']for tag,s in ss.items()});df.write(canon(drop)+'\n');dropped.append(drop);continue
    break
   for s in ss.values():sf.write(canon(s)+'\n')
   admitted.append(dict(trial=t,index=i,ordinal=ordinal,language=S.book_for(i)['language'],source_tags=list(ss)))
   for a in arms:
    s=ss[text_tag(a)];t0=time.monotonic();q=packet782(s,kk[t]['keys'][SPECS[a][0]],a,stage);q['ordinal']=ordinal;times['codec']+=time.monotonic()-t0
    t0=time.monotonic();r=V.measured(q);r['ordinal']=ordinal;times['counter']+=time.monotonic()-t0;assert r['doubles']==0,'NO_DOUBLE';pf.write(canon(q)+'\n');rf.write(canon(r)+'\n');counts[a]+=1
    nn=irnull if a=='IRREG_SB3L'else knull
    if a in PRIMARY[1:]and ordinal<nn:
     t0=time.monotonic();qn=null782(q);qn['ordinal']=ordinal;times['null_channel']+=time.monotonic()-t0;t0=time.monotonic();rn=V.measured(qn);rn['ordinal']=ordinal;times['null_counter']+=time.monotonic()-t0;assert rn['doubles']==0,'NO_DOUBLE';pf.write(canon(qn)+'\n');rf.write(canon(rn)+'\n');counts[rn['id']]+=1
   if(ordinal+1)%32==0:
    for f in [rf,pf,sf,df]:f.flush()
    clock(stage+'_progress',accepted=ordinal+1,attempted=len(attempts),counts=dict(counts),seconds=time.monotonic()-start)
 save('ADMITTED.json',admitted,folder);save('TIMING.json',dict(counts=dict(counts),seconds=time.monotonic()-start,components=dict(times),dropped=len(dropped),no_value_dropped=sum(bool(d['no_value'])for d in dropped),accepted=n,attempted=len(attempts),n=n,irnull=irnull,knull=knull,rep=rep),folder);checkpoint(stage,counts=dict(counts),dropped=len(dropped))
def load(stage):return list(rows(G/stage/'rows.jsonl'))
def write_tables(name,z,label):
 full=G/(name+'_FULL.json');full.write_text(canon(z)+'\n');zz=copy.deepcopy(z)
 # Partition by cell/language, keep every numeric value. Bulk histograms are manifest-bound.
 parts=[]
 for k,g in zz['groups'].items():
  h=g.pop('whole_histograms');g['whole_histograms_bulk']=dict(path=str(full.relative_to(ROOT)),sha256=sha(full),hash=digest(h));fn=name+'_'+k.replace('/','_')+'.json';(D/fn).write_text(canon(g)+'\n');parts.append(fn)
 meta={k:v for k,v in zz.items()if k!='groups'};meta['group_parts']=parts;(D/(name+'.json')).write_text(canon(meta)+'\n');(D/(name+'.md')).write_text(V.renderer(z,label))
def pilot_finish():
 clock('stage3_pilot_reduce_before');rr=load('pilot');tim=read(G/'pilot/TIMING.json');z=V.tables(rr,'pilot',tim['counts'],{r['trial']for r in read(G/'pilot/ADMITTED.json')});write_tables('PILOT_TABLES',z,'PILOT_DESCRIPTIVE')
 av,bv=V.join(rr,'K0_W1','R63_W2');inst=dict(K0_W1_RUN5_over_R63_W2=paired([r['RUN5']for r in av],[r['RUN5']for r in bv]),R63_W2_bin1_over_K0_W1=paired([r['gates']['bin1']for r in bv],[r['gates']['bin1']for r in av]));inst['passed']=all(v['p_R']<.01 for v in inst.values());save('INSTRUMENT.json',inst);s=state();s['instrument']=inst['passed'];seal(s)
 speed=sum(tim['counts'].values())/tim['seconds'];remaining=(START+datetime.timedelta(seconds=12900)-datetime.datetime.now(datetime.timezone.utc)).total_seconds();n=4096;rep=1024;shrinks=[]
 def blocks():return len([a for a in PRIMARY if s['built'].get(a)=='BUILT'])*n+(1536*n//4096 if s['built'].get('IRREG_SB3L')=='BUILT'else 0)+sum(s['built'].get(a)=='BUILT'for a in DIALS)*n//4+2*rep
 if blocks()/speed>remaining-1800:rep=512;shrinks.append('report512')
 if blocks()/speed>remaining-1800:n=3072;shrinks.append('primaries3072/nulls_proportion')
 save('MAIN_ALLOCATION.json',dict(n=n,irnull=1536*n//4096,knull=n//4,rep=rep,shrinks=shrinks,pilot_blocks=sum(tim['counts'].values()),blocks_per_second=speed,forecast_seconds=blocks()/speed,remaining_before_delivery=remaining,stage4_nominal=6900,unspent_stage_minutes_available=True));checkpoint('stage3_pilot',instrument=inst['passed'])
def main():
 a=read(D/'MAIN_ALLOCATION.json');run('main',a['n'],a['irnull'],a['knull'],a['rep'])
def finish():
 clock('stage4_reduce_before');rr=load('main');tim=read(G/'main/TIMING.json');ad=read(G/'main/ADMITTED.json');z=V.tables(rr,'main',tim['counts'],{r['trial']for r in ad});drops=list(rows(G/'main/drops.jsonl'));s=state();bycell={}
 for a in PRIMARY:
  if s['built'].get(a)!='BUILT':continue
  tag=text_tag(a);bad=[d for d in drops if any(v['text_tag']==tag for v in d['global_failures'])];bycell[a]=dict(no24=len(bad),attempted=len(ad)+len(drops),rate=len(bad)/(len(ad)+len(drops)))
 s['complete']=len(ad)>=3072;s['source_failed_K0']=any(bycell.get(a,{}).get('rate',0)>.02 for a in DIALS);s['dropped_trials']['main']=len(drops);s['no_value_rate_failed']=sum(bool(d['no_value'])for d in drops)/(len(ad)+len(drops))>.01;seal(s);labels=V.finalizer(z['decision']);write_tables('MAIN_TABLES',z,labels)
 save('FINAL_LABELS.json',dict(pooled=labels,language={lang:V.finalizer(V.decision(z,lang))for lang in ['en','fi']},score_changes='owner lead review only; not applied'));save('COHORT_COUNTS.json',dict(actual=tim['counts'],admitted=len(ad),dropped=len(drops),attempted=len(ad)+len(drops),no_value_drops=sum(bool(d['no_value'])for d in drops),primary_no24=bycell,removed_edges=s['removed_edges'],built=s['built'],all_dropped_together=True));checkpoint('stage4',labels=labels)
