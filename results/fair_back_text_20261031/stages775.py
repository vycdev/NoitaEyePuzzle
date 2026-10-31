from base775 import *
sys.path.append(str(P772))
import reduce775 as V
def keys775(jobs,folder):
 folder.mkdir(parents=True,exist_ok=True);job=folder/'jobs.json';out=folder/'keys.jsonl';job.write_text(canon(jobs))
 if not out.exists():
  tag='keys_'+folder.parent.name+'_'+folder.name
  p=subprocess.Popen([str(G/'watch775'),tag,'0',str(D/'keyexec775.py'),str(job),str(out),str(folder/'pins.json')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT);p.stdin.close();log=p.stdout.read().decode();rc=p.wait();(folder/'launch.log').write_text(log);assert rc==0,log
 kk={r['trial']:r for r in rows(out)};assert len(kk)==len(jobs);return kk
def audit_sources():
 clock('stage2_before');assert(D/'SOURCE_PREDICTIONS.json').exists();native();out={};cache={};trials=[]
 with(G/'source_audit.jsonl').open('w')as fp:
  for arm in ['R63_BX','K0_BX','R63_W1_BX','TWIN41_BX','R63_W2']:
   _,w,d,sh,mode=SPECS[arm];tag=w,d,sh,mode;diags=[];dropped=[]
   for i in range(64):
    t=775020000+i
    if(tag,i)not in cache:
     s=source(t,i,arm);OLD.separate_source(s);bad=global_no24(s['pt']);cache[tag,i]=s,bad;fp.write(canon(s)+'\n')
    s,bad=cache[tag,i];p=plan(w,d,sh,mode)
    with map_context(d,sh):diag=S.diagnostics(s)
    forced=len({p['ids'][OFF[7]+t]for t in range(63,67)})==1
    if d:assert not forced,'one-letter run still forced'
    diags.append(dict(index=i,language=s['language'],book=s['book'],order3=diag['order3_loglik_per_char'],source_hash=s['source_hash'],global_failures=bad,W4_63_66_letters=s['pt'][7][63:67],source_largest_letter_class=max(collections.Counter(sum(s['pt'],[])).values())))
    if bad:dropped.append(dict(index=i,runs=bad))
   out[arm]=dict(status='PASS',n=64,global_filter_rejections=len(dropped),rejections=dropped,wanted=p['wanted'],realized=p['realized'],tie_bins=F.bins_from_ids(p['ids']),plan_histogram=p['class_histogram'],largest_source_class=max(map(len,p['groups'])),forced_W4_63_66=False if d else forced,order3={lang:describe([v['order3']for v in diags if v['language']==lang])for lang in ['en','fi']},largest_same_letter=describe([v['source_largest_letter_class']for v in diags]),source_hashes=digest([v['source_hash']for v in diags]))
   trials+=diags;clock('stage2_cell',cell=arm,status='PASS',n=64)
 save('SOURCE_AUDIT.json',dict(cells=out,failed={},global_filter_is_separate_from_759_hard_check=True,all_imposed_ties_checked=True));save('SOURCE_AUDIT_DETAILS.json',trials,G);checkpoint('stage2');return dict(cells={a:v['status']for a,v in out.items()})
def audit_global_separate(pt):
 # Slice-based observer, independent of global_no24's maximal-run counter.
 return[(i,j,s)for i,j,f in S.TREE for s in range(f+1,min(len(pt[i]),len(pt[j]))-23)if tuple(pt[i][s:s+24])==tuple(pt[j][s:s+24])]
def run_cohort(stage,slot,n,small_n,report_n,null_n,base):
 clock(stage+'_worker_before',slot=slot,n=n);assert state()['controls_done'];assert(D/'CONTROL_CHECKLIST.json').exists();native()
 folder=G/stage/('part'+str(slot));folder.mkdir(parents=True,exist_ok=True);assert not(folder/'rows.jsonl').exists()
 reserve=max(64,n//20);candidates=list(range(slot,n+2*reserve,2));kk=keys775([dict(trial=base+i,index=i,A=len(S.book_for(i)['alphabet']))for i in candidates],folder/'keys')
 counts=collections.Counter();tim=collections.Counter();dropped=[];admitted=[];accepted=0;attempted=0;start=time.monotonic()
 with(folder/'rows.jsonl').open('x')as rf,(folder/'packets.jsonl').open('x')as pf,(folder/'sources.jsonl').open('x')as sf,(folder/'dropped.jsonl').open('x')as df:
  for i in candidates:
   ordinal=2*accepted+slot
   if ordinal>=n:break
   t=base+i;arms=['R63_BX','K0_W1','K0_F1']+(['R63_W2','K0_BX']if ordinal<small_n else[]);report_arms=REPORT if ordinal<report_n else[];ss={};bad=[];attempted+=1
   for arm in arms+report_arms:
    _,w,d,sh,mode=SPECS[arm];tag=w,d,sh,mode
    if tag not in ss:
     begin=time.monotonic();s=source(t,i,arm);tim['source_'+canon(tag)]+=time.monotonic()-begin;ss[tag]=s;bb=global_no24(s['pt'])
     if bb:bad.append(dict(arm=arm,source_hash=s['source_hash'],runs=bb))
   if bad:
    drop=dict(trial=t,index=i,ordinal=ordinal,failures=bad,source_hashes={canon(tag):s['source_hash']for tag,s in ss.items()},dropped_from_all_cells=True);df.write(canon(drop)+'\n');dropped.append(drop);continue
   for s in ss.values():sf.write(canon(s)+'\n')
   admitted.append(dict(trial=t,index=i,ordinal=ordinal,source_tags=[canon(x)for x in ss]));accepted+=1
   for arm in arms:
    _,w,d,sh,mode=SPECS[arm];s=ss[w,d,sh,mode];begin=time.monotonic();q=packet(s,key(arm,kk[t]['keys'],t),arm,stage);q['ordinal']=ordinal;tim['codec']+=time.monotonic()-begin;begin=time.monotonic();r=V.measured(q);r['ordinal']=ordinal;tim['counter']+=time.monotonic()-begin;assert r['doubles']==0,'NO_DOUBLE';pf.write(canon(q)+'\n');rf.write(canon(r)+'\n');counts[arm]+=1
    if arm=='R63_BX'and ordinal<null_n:
     begin=time.monotonic();qnull=null_packet(q);qnull['ordinal']=ordinal;tim['null_channel']+=time.monotonic()-begin;begin=time.monotonic();rnull=V.measured(qnull);rnull['ordinal']=ordinal;tim['null_counter']+=time.monotonic()-begin;assert rnull['doubles']==0,'NO_DOUBLE';pf.write(canon(qnull)+'\n');rf.write(canon(rnull)+'\n');counts[rnull['id']]+=1
   if accepted%32==0:
    rf.flush();pf.flush();sf.flush();df.flush();clock(stage+'_progress',slot=slot,trials=accepted,attempted=attempted,counts=dict(counts),seconds=time.monotonic()-start)
  assert accepted==n//2,(accepted,n)
 save('ADMITTED.json',admitted,folder);save('TIMING.json',dict(stage=stage,slot=slot,n=n,accepted=accepted,attempted=attempted,dropped=len(dropped),counts=dict(counts),seconds=time.monotonic()-start,components=dict(tim),own_cpu_seconds=time.process_time()),folder)
 clock(stage+'_worker_complete',slot=slot,accepted=accepted,dropped=len(dropped),seconds=time.monotonic()-start);return dict(counts=dict(counts),dropped=len(dropped))
def load_rows(stage):return[r for slot in range(2)for r in rows(G/stage/('part'+str(slot))/'rows.jsonl')]
def finish_pilot():
 clock('stage3_reduce_before');rr=load_rows('pilot');expected=dict(R63_BX=256,K0_W1=256,K0_F1=256,R63_BX_NULL=64,R63_W2=256,K0_BX=256);z=V.tables(rr,'pilot',expected);save('PILOT_TABLES.json',z);(D/'PILOT_TABLES.md').write_text(V.renderer(z,'PILOT_DESCRIPTIVE'))
 av,bv=V.join(rr,'K0_W1','R63_W2');inst=dict(K0_W1_RUN5_over_R63_W2=paired([r['RUN5']for r in av],[r['RUN5']for r in bv]),R63_W2_bin1_over_K0_W1=paired([r['gates']['bin1']for r in bv],[r['gates']['bin1']for r in av]));inst['passed']=all(v['p_R']<.01 for v in inst.values());inst['no_other_gate']=True;save('INSTRUMENT.json',inst)
 s=state();s['instrument']=inst['passed'];seal(s);tim=[read(G/'pilot'/('part'+str(k))/'TIMING.json')for k in range(2)];blocks=sum(sum(v['counts'].values())for v in tim);elapsed=max(v['seconds']for v in tim);forecast=45056/(blocks/elapsed)
 save('FORECAST.json',dict(pilot_blocks=blocks,measured_two_worker_seconds=elapsed,blocks_per_second=blocks/elapsed,main_blocks=45056,forecast_seconds=forecast,old772_observed_blocks=20480,old772_observed_minutes=36,doubling_not_used=True,deadline=(START+datetime.timedelta(hours=4)).isoformat()))
 checkpoint('stage3_pilot',instrument=inst['passed']);return dict(instrument=inst['passed'],forecast_seconds=forecast)
def finish_main(n=8192,small_n=4096,report_n=2048):
 clock('stage4_reduce_before');rr=load_rows('main');expected=dict(R63_BX=n,K0_W1=n,K0_F1=n,R63_BX_NULL=n,R63_W2=small_n,K0_BX=small_n)
 admitted=[a for k in range(2)for a in read(G/'main'/('part'+str(k))/'ADMITTED.json')];ts={a['trial']for a in admitted};assert len(ts)==n
 z=V.tables(rr,'main',expected,ts);save('MAIN_TABLES.json',z);s=state();s['complete']=n>=4096;s['source_failed']=False
 dropped=[r for k in range(2)for r in rows(G/'main'/('part'+str(k))/'dropped.jsonl')];attempted=n+len(dropped);s['source_failed']=len(dropped)/attempted>.02
 seal(s);label=V.finalizer(z['decision']);save('FINAL_LABEL.json',dict(label=label,**z['auxiliary']));(D/'MAIN_TABLES.md').write_text(V.renderer(z,label));save('COHORT_COUNTS.json',dict(expected=expected,actual=dict(collections.Counter(r['id']for r in rr)),attempted=attempted,admitted=n,dropped=len(dropped),drop_rate=len(dropped)/attempted,all_cells_dropped_together=True));checkpoint('stage4',label=label);return dict(label=label,auxiliary=z['auxiliary'])
def report_cohort(slot,report_n=2048):
 clock('report_only_before',slot=slot);native();folder=G/'report'/('part'+str(slot));folder.mkdir(parents=True,exist_ok=True);admitted=[a for a in read(G/'main'/('part'+str(slot))/'ADMITTED.json')if a['ordinal']<report_n];assert len(admitted)==report_n//2
 ts={a['trial']:a for a in admitted};ss={(s['trial'],s['source_tag']):s for s in rows(G/'main'/('part'+str(slot))/'sources.jsonl')if s['trial']in ts};kk={r['trial']:r for r in rows(G/'main'/('part'+str(slot))/'keys/keys.jsonl')if r['trial']in ts};counts=collections.Counter()
 with(folder/'rows.jsonl').open('x')as rf,(folder/'packets.jsonl').open('x')as pf:
  for t,a in ts.items():
   for arm in REPORT:
    _,w,d,sh,mode=SPECS[arm];s=ss[t,canon([w,d,sh,mode])];q=packet(s,key(arm,kk[t]['keys'],t),arm,'report');q['ordinal']=a['ordinal'];r=V.measured(q);r['ordinal']=a['ordinal'];assert r['doubles']==0;pf.write(canon(q)+'\n');rf.write(canon(r)+'\n');counts[arm]+=1
 clock('report_only_complete',slot=slot,counts=dict(counts));return dict(counts=dict(counts))
def finish_report():
 rr=load_rows('report');z=V.tables(rr,'report',dict(R63_W1_BX=2048,TWIN41_BX=2048));save('REPORT_TABLES.json',z);(D/'REPORT_TABLES.md').write_text(V.renderer(z,'REPORT_ONLY'));return dict(counts=z['row_counts'])
