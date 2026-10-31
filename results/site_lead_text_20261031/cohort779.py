print('779_COHORT_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from base779 import *
import reduce779 as V
def keys779(jobs,folder):
 folder.mkdir(parents=True,exist_ok=True);job=folder/'jobs.json';out=folder/'keys.jsonl';job.write_text(canon(jobs))
 if not out.exists():
  tag='keys_'+folder.parent.name+'_'+folder.name
  p=subprocess.Popen([str(G/'watch779'),tag,'0',str(D/'keyexec779.py'),str(job),str(out),str(folder/'pins.json')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT);p.stdin.close();log=p.stdout.read().decode();rc=p.wait();(folder/'launch.log').write_text(log);assert rc==0,log
 kk={r['trial']:r for r in rows(out)};assert len(kk)==len(jobs);return kk
def run(stage,n=6144,null_n=3072,report_n=1024):
 n,null_n,report_n=map(int,[n,null_n,report_n]);clock(stage+'_before');assert state()['controls_done'];native()
 folder=G/stage;folder.mkdir(exist_ok=True);assert not(folder/'rows.jsonl').exists();base=779100000 if stage=='pilot'else 779200000
 reserve=max(128,n//8);candidates=list(range(n+reserve));kk=keys779([dict(trial=base+i,index=i,A=len(S.book_for(i)['alphabet']))for i in candidates],folder/'keys')
 start=time.monotonic();counts=collections.Counter();times=collections.Counter();dropped=[];admitted=[];no_value=[];next_index=[0,1];candidates_used=[]
 with(folder/'rows.jsonl').open('x')as rf,(folder/'packets.jsonl').open('x')as pf,(folder/'sources.jsonl').open('x')as sf,(folder/'drops.jsonl').open('x')as df:
  for ordinal in range(n):
   while True:
    langidx=ordinal%2;i=next_index[langidx];next_index[langidx]+=2;assert i in candidates,'candidate reserve exhausted';t=base+i;candidates_used.append(i)
    arms=PRIMARY[:3]+(['K0_W1','R63_W2']if stage=='pilot'else[])+([]if stage=='pilot'or ordinal>=report_n else REPORT)
    ss={};bad=[];nv=[]
    for a in arms:
     tag=text_tag(a)
     if tag in ss:continue
     before=time.monotonic()
     try:s=source779(t,i,a)
     except ValueError as e:nv.append(dict(arm=a,message=str(e)));continue
     times['source']+=time.monotonic()-before;ss[tag]=s
     bb=global_no24(s['pt'])
     if bb:bad.append(dict(arm=a,text_tag=tag,source_hash=s['source_hash'],runs=bb))
    if bad or nv:
     drop=dict(trial=t,index=i,ordinal=ordinal,language='en'if i%2==0 else'fi',global_failures=bad,no_value=nv,dropped_from_all_cells=True,source_hashes={tag:s['source_hash']for tag,s in ss.items()})
     df.write(canon(drop)+'\n');dropped.append(drop)
     if nv:no_value.append(drop)
     continue
    break
   for tag,s in ss.items():sf.write(canon(s)+'\n')
   admitted.append(dict(trial=t,index=i,ordinal=ordinal,language='en'if i%2==0 else'fi',source_tags=list(ss)))
   for a in arms:
    s=ss[text_tag(a)];before=time.monotonic();q=packet779(s,key779(a,kk[t]['keys']),a,stage);q['ordinal']=ordinal;times['codec']+=time.monotonic()-before
    before=time.monotonic();r=V.measured(q);r['ordinal']=ordinal;times['counter']+=time.monotonic()-before;assert r['doubles']==0,'NO_DOUBLE'
    pf.write(canon(q)+'\n');rf.write(canon(r)+'\n');counts[a]+=1
    if a==PRIMARY[0]and ordinal<null_n:
     before=time.monotonic();qn=null779(q);qn['ordinal']=ordinal;times['null_channel']+=time.monotonic()-before
     before=time.monotonic();rn=V.measured(qn);rn['ordinal']=ordinal;times['null_counter']+=time.monotonic()-before;assert rn['doubles']==0,'NO_DOUBLE'
     pf.write(canon(qn)+'\n');rf.write(canon(rn)+'\n');counts[rn['id']]+=1
   if(ordinal+1)%32==0:
    rf.flush();pf.flush();sf.flush();df.flush();clock(stage+'_progress',accepted=ordinal+1,attempted=len(candidates_used),counts=dict(counts),seconds=time.monotonic()-start)
 save('ADMITTED.json',admitted,folder);save('TIMING.json',dict(counts=dict(counts),seconds=time.monotonic()-start,components=dict(times),dropped=len(dropped),no_value_dropped=len(no_value),accepted=n,attempted=len(candidates_used),n=n,null_n=null_n,report_n=report_n,own_cpu=time.process_time()),folder)
 checkpoint(stage,counts=dict(counts),dropped=len(dropped));return dict(counts=counts)
def load(stage):return list(rows(G/stage/'rows.jsonl'))
def write_tables(name,z,label):
 # Cell receipts stay compact; full histogram distributions remain in ignored bulk.
 full=G/(name+'_FULL.json');full.write_text(canon(z)+'\n')
 zz=copy.deepcopy(z)
 for k,g in zz['groups'].items():
  h=g.pop('whole_histograms');g['whole_histogram_distribution']=dict(path=str(full.relative_to(ROOT)),sha256=sha(full),canonical_hash=digest(h),unique=len(h))
 # Canonical JSON avoids pretty-print overhead and keeps compact receipts below1MiB.
 (D/(name+'.json')).write_text(canon(zz)+'\n');(D/(name+'.md')).write_text(V.renderer(z,label))
 return zz
def pilot_finish():
 clock('stage3_pilot_reduce_before');rr=load('pilot');expected={a:256 for a in PRIMARY[:3]+['K0_W1','R63_W2']};expected[PRIMARY[3]]=64
 z=V.tables(rr,'pilot',expected,{r['trial']for r in read(G/'pilot/ADMITTED.json')});write_tables('PILOT_TABLES',z,'PILOT_DESCRIPTIVE')
 av,bv=V.join(rr,'K0_W1','R63_W2');inst=dict(K0_W1_RUN5_over_R63_W2=paired([r['RUN5']for r in av],[r['RUN5']for r in bv]),R63_W2_bin1_over_K0_W1=paired([r['gates']['bin1']for r in bv],[r['gates']['bin1']for r in av]))
 inst['passed']=all(x['p_R']<.01 for x in inst.values());save('INSTRUMENT.json',inst);s=state();s['instrument']=inst['passed'];seal(s)
 t=read(G/'pilot/TIMING.json');speed=sum(t['counts'].values())/t['seconds'];remaining=(START+datetime.timedelta(seconds=14400-1500)-datetime.datetime.now(datetime.timezone.utc)).total_seconds()
 n=6144;rep=1024;shrinks=[]
 # Allow validation20min plus reduction/forecast overhead10min before delivery reserve.
 if(3*n+n//2+5*rep)/speed>remaining-1800:rep=512;shrinks.append('report512')
 if(3*n+n//2+5*rep)/speed>remaining-1800:n=4096;shrinks.append('primary4096/null2048')
 save('MAIN_ALLOCATION.json',dict(n=n,null_n=n//2,report_n=rep,shrinks=shrinks,pilot_blocks=sum(t['counts'].values()),blocks_per_second=speed,pilot_seconds=t['seconds'],forecast_seconds=(3*n+n//2+5*rep)/speed,remaining_before_delivery=remaining,unspent_stage_minutes_available=True,stage4_nominal_cap_seconds=6900))
 checkpoint('stage3_pilot',instrument=inst['passed']);return inst
def main():
 a=read(D/'MAIN_ALLOCATION.json');run('main',a['n'],a['null_n'],a['report_n'])
def finish():
 clock('stage4_reduce_before');rr=load('main');a=read(D/'MAIN_ALLOCATION.json');expected={x:a['n']for x in PRIMARY[:3]};expected[PRIMARY[3]]=a['null_n'];expected.update({x:a['report_n']for x in REPORT})
 admitted=read(G/'main/ADMITTED.json');ts={x['trial']for x in admitted};z=V.tables(rr,'main',expected,ts);drops=list(rows(G/'main/drops.jsonl'));n=len(admitted)
 bycell={}
 for arm in PRIMARY[:3]:
  tag=text_tag(arm);bad=[d for d in drops if any(v['text_tag']==tag for v in d['global_failures'])];bycell[arm]=dict(no24=len(bad),attempted=n+len(drops),rate=len(bad)/(n+len(drops)))
 s=state();s['complete']=a['n']>=4096;s['source_failed']=s['source_failed']or any(v['rate']>.02 for v in bycell.values());s['dropped_trials']['main']=len(drops);s['no_value_rate_failed']=sum(bool(d['no_value'])for d in drops)/(n+len(drops))>.01;seal(s)
 label=V.finalizer(z['decision']);far=V.far_label(rr);write_tables('MAIN_TABLES',z,label);save('FINAL_LABEL.json',dict(label=label,FAR=far,language_qualifications={lang:V.finalizer(dict(groups={k.split('/')[0]:g['events']for k,g in z['groups'].items()if k.endswith('/'+lang)},pairs={k.split('/')[0]:p for k,p in z['comparisons'].items()if k.endswith('/'+lang)}))for lang in ['en','fi']}))
 save('COHORT_COUNTS.json',dict(expected=expected,actual=z['row_counts'],admitted=n,dropped=len(drops),attempted=n+len(drops),pooled_drop_rate=len(drops)/(n+len(drops)),primary_no24=bycell,no_value_drops=sum(bool(d['no_value'])for d in drops),removed_edges=s['removed_edges'],all_dropped_together=True));checkpoint('stage4',label=label,FAR=far['label'])
