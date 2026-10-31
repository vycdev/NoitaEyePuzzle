from base778 import *
import reduce778 as V
import independent778 as I
def keys(jobs,folder):
 folder.mkdir(parents=True,exist_ok=True);out=folder/'keys.jsonl';job=folder/'jobs.json';job.write_text(canon(jobs))
 if not out.exists():
  tag='keys_'+folder.parent.name+'_'+folder.name;env=dict(os.environ,CPU778_PATH=str(G/(tag+'.cpu')))
  p=subprocess.Popen([str(G/'watch778'),tag,'0',str(D/'keyexec778.py'),str(job),str(out),str(folder/'pins.json')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,env=env);p.stdin.close();log=p.stdout.read().decode();rc=p.wait();(folder/'launch.log').write_text(log);assert rc==0,log
 kk={r['trial']:r for r in rows(out)};assert len(kk)==len(jobs);return kk
def cohort(stage,slot,n=8192,small=4096,fence=2048,null_n=None):
 clock(stage+'_before',slot=slot);native();assert state()['controls_done'];assert(D/'CONTROL_CHECKLIST.json').exists()
 from pre778 import adapter_source
 null_n=n if null_n is None else null_n
 folder=G/stage/f'part{slot}';folder.mkdir(parents=True,exist_ok=True);assert not(folder/'rows.jsonl').exists()
 base=778100000 if stage=='pilot'else 778200000
 candidates=list(range(slot,n+2*max(128,n//20),2));kk=keys([dict(trial=base+i,index=i,A=len(S.book_for(i)['alphabet']))for i in candidates],folder/'keys')
 accepted=attempted=0;count=collections.Counter();tim=collections.Counter();admitted=[];drops=[];fence_ok=True;start=time.monotonic()
 with(folder/'rows.jsonl').open('x')as rf,(folder/'packets.jsonl').open('x')as pf,(folder/'sources.jsonl').open('x')as sf,(folder/'dropped.jsonl').open('x')as df:
  for i in candidates:
   ordinal=2*accepted+slot
   if ordinal>=n:break
   trial=base+i;arms=PRIMARY[:-1]+(['R63_W2']if stage=='pilot'else ['R63_BX','R63_W2']if ordinal<small else[])
   if fence_ok and ordinal<fence:arms+=['R63_F1_BX']
   sources={};bad=[];attempted+=1
   for arm in arms:
    _,w,d,sh,mode=SPECS[arm];tag=(w,d,sh,mode)
    if tag in sources:continue
    begin=time.monotonic()
    try:s=source(trial,i,arm)
    except(AssertionError,ValueError)as e:
     if arm=='R63_F1_BX':fence_ok=False;save('FENCE_NOT_RUN.json',dict(reason=repr(e),stage=stage,slot=slot,trial=trial,weight=0));continue
     raise
    tim['source_'+canon(tag)]+=time.monotonic()-begin;sources[tag]=s;bb=global_no24(s['pt'])
    if bb:bad.append(dict(arm=arm,source_hash=s['source_hash'],runs=bb))
   if bad:
    row=dict(trial=trial,index=i,ordinal=ordinal,failures=bad,dropped_from_all_cells=True);df.write(canon(row)+'\n');drops.append(row);continue
   for s in sources.values():sf.write(canon(s)+'\n')
   admitted.append(dict(trial=trial,index=i,ordinal=ordinal,source_tags=[canon(t)for t in sources]));accepted+=1
   for arm in (arms if stage=='pilot'else PRIMARY[:-1]):
    _,w,d,sh,mode=SPECS[arm]
    if(w,d,sh,mode)not in sources:continue
    s=sources[w,d,sh,mode];adapter_source(s,arm);begin=time.monotonic();q=packet(s,key(arm,kk[trial]['keys'],trial),arm,stage);q['ordinal']=ordinal;tim['codec']+=time.monotonic()-begin
    begin=time.monotonic();r=V.measured(q);r['ordinal']=ordinal;tim['counter']+=time.monotonic()-begin;assert r['doubles']==0,'NO_DOUBLE'
    pf.write(canon(q)+'\n');rf.write(canon(r)+'\n');count[arm]+=1
    if arm=='R63_W1_BX'and ordinal<null_n:
     begin=time.monotonic();qn=null_packet(q);qn['ordinal']=ordinal;tim['null']+=time.monotonic()-begin;begin=time.monotonic();rn=V.measured(qn);rn['ordinal']=ordinal;tim['null_counter']+=time.monotonic()-begin;assert rn['doubles']==0,'NO_DOUBLE';pf.write(canon(qn)+'\n');rf.write(canon(rn)+'\n');count[rn['id']]+=1
   if accepted%32==0:
    for f in [rf,pf,sf,df]:f.flush()
    clock(stage+'_progress',slot=slot,accepted=accepted,attempted=attempted,counts=dict(count),seconds=time.monotonic()-start)
  assert accepted==n//2,(accepted,n)
 save('ADMITTED.json',admitted,folder);save('TIMING.json',dict(stage=stage,slot=slot,accepted=accepted,attempted=attempted,dropped=len(drops),counts=dict(count),seconds=time.monotonic()-start,components=dict(tim),own_cpu_seconds=time.process_time()),folder)
 checkpoint(stage+f'_part{slot}',counts=dict(count),dropped=len(drops));return dict(counts=dict(count),dropped=len(drops))
def load(stage):return[r for k in range(2)for r in rows(G/stage/f'part{k}'/'rows.jsonl')]
def finish_pilot():
 clock('stage3_reduce_before');rs=load('pilot');expected=dict(R63_W1_BX=256,K0_W1=256,K0_F1=256,R63_W1_BX_NULL=64,R63_W2=256)
 V.validate(rs,'pilot',expected);av,bv=V.join(rs,'K0_W1','R63_W2')
 inst=dict(K0_RUN5_over_R63W2=paired([r['RUN5']for r in av],[r['RUN5']for r in bv]),R63W2_bin1_over_K0=paired([r['gates']['bin1']for r in bv],[r['gates']['bin1']for r in av]))
 inst['passed']=all(p['p_R']<.01 for p in inst.values());inst['zero_doubles']=all(r['doubles']==0 for r in rs);save('INSTRUMENT.json',inst)
 tim=[read(G/'pilot'/f'part{k}'/'TIMING.json')for k in range(2)];blocks=sum(sum(t['counts'].values())for t in tim);elapsed=max(t['seconds']for t in tim);rate=blocks/elapsed
 save('FORECAST.json',dict(pilot_blocks=blocks,two_worker_seconds=elapsed,blocks_per_second=rate,full_main_blocks=43008,forecast_seconds=43008/rate,doubled=False))
 s=state();s['instrument']=inst['passed'];seal(s);z=V.tables(rs,'pilot',expected);save('PILOT_TABLES.json',z);(D/'PILOT_TABLES.md').write_text(V.renderer(z,'PILOT_DESCRIPTIVE'));checkpoint('stage3_pilot',instrument=inst['passed']);return dict(instrument=inst['passed'],rate=rate)
def allocation():
 clock('stage4_allocation_before');rate=read(D/'FORECAST.json')['blocks_per_second'];remaining=14400-(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()-1500-1200
 n,small,fence=8192,4096,2048;steps=[]
 if read(D/'FENCE_SOURCE_AUDIT.json')['status']!='PASS':fence=0;steps.append('R63_F1_BX NOT_RUN: source audit')
 for action in range(5):
  forecast=(4*n+2*small+fence)/rate
  if forecast<=remaining:break
  if action==0:fence=0;steps.append('R63_F1_BX NOT_RUN')
  elif action==1:small=2048;steps.append('R63_BX/R63_W2 to2048')
  elif action==2:n=6144;steps.append('primaries6144')
  elif action==3:n=4096;steps.append('primaries4096')
 assert forecast<=remaining,'time limit cannot fit4096 minimum'
 save('MAIN_ALLOCATION.json',dict(n=n,small=small,fence=fence,forecast_seconds=forecast,remaining_seconds=remaining,rate=rate,shrink=steps));return read(D/'MAIN_ALLOCATION.json')
def main(slot):
 a=read(D/'MAIN_ALLOCATION.json');assert state()['instrument'];return cohort('main',slot,a['n'],a['small'],a['fence'],a['n'])
def reports(slot):
 clock('stage4_report_before',slot=slot);native();a=read(D/'MAIN_ALLOCATION.json');folder=G/'report'/f'part{slot}';folder.mkdir(parents=True,exist_ok=True)
 admitted=[x for x in read(G/'main'/f'part{slot}'/'ADMITTED.json')if x['ordinal']<max(a['small'],a['fence'])];ts={x['trial']:x for x in admitted}
 ss={(s['trial'],s['source_tag']):s for s in rows(G/'main'/f'part{slot}'/'sources.jsonl')if s['trial']in ts};kk={k['trial']:k for k in rows(G/'main'/f'part{slot}'/'keys/keys.jsonl')if k['trial']in ts};count=collections.Counter()
 with(folder/'rows.jsonl').open('x')as rf,(folder/'packets.jsonl').open('x')as pf:
  for t,entry in ts.items():
   for arm in REPORT:
    quota=a['fence']if arm=='R63_F1_BX'else a['small']
    if entry['ordinal']>=quota:continue
    _,w,d,sh,mode=SPECS[arm]
    if(t,canon([w,d,sh,mode]))not in ss:continue
    q=packet(ss[t,canon([w,d,sh,mode])],key(arm,kk[t]['keys'],t),arm,'main');q['ordinal']=entry['ordinal'];r=V.measured(q);r['ordinal']=entry['ordinal'];assert r['doubles']==0,'NO_DOUBLE';pf.write(canon(q)+'\n');rf.write(canon(r)+'\n');count[arm]+=1
 clock('stage4_report_complete',slot=slot,counts=dict(count));return dict(counts=dict(count))
