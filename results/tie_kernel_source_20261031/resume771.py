print('771_RESUME_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from campaign771 import *
from kernel771 import engine,count,summarize
def run():
 clock('main_resume_before');native();folder=G/'main';alloc=load(P/'MAIN_ALLOCATION.json');cells=alloc['primary_cells'];laws=list(dict.fromkeys(c.split('__')[0]for c in cells));n,nn,nb=alloc['n'],alloc['null_n'],alloc['baseline_n'];oldrows=list(stream(folder/'rows.jsonl'));oldpack=list(stream(folder/'packets.jsonl'));oldsrc=list(stream(folder/'sources.jsonl'));have={(r['trial'],r['id'])for r in oldrows};packs={(q['trial'],q['id']):q for q in oldpack};sources={(s['trial'],s['law']):s for s in oldsrc};assert have==set(packs)
 repairs=load(P/'REPAIRS.json');repairs['post_no_value'].append(dict(event='NULL_FINITE_CHANNEL_EXHAUSTION',trial=771711287,detail='Unchanged759 null channel returns-2 after100000 residual-shuffle proposals, emitting no control. Resume preserves every existing object and frozen draw; failed controls are missing, never zero or replaced. Main is INCOMPLETE.'))
 save('REPAIRS.json',repairs);ledger=state()if False else load(P/'CONTROL_LEDGER.json');ledger.update(repairs=repairs,complete=False);seal(ledger);save('NULL_FAILURES.json',dict(status='INCOMPLETE',events=[]));failures=[];allrows=oldrows;start=time.monotonic();lib=engine();kag={};theory={}
 for q in oldpack:
  if q['control']:continue
  a,b=count(q,lib)
  for kk in [q['id'],q['id']+'/'+q['language']]:
   if kk not in kag:kag[kk]=np.zeros_like(a);theory[kk]=np.zeros_like(b)
   kag[kk]+=a;theory[kk]+=b
 save('RESUME_PREFIX.json',dict(status='PASS',rows=len(oldrows),packets=len(oldpack),sources=len(oldsrc),row_hash=digest(oldrows),packet_objects_hash=digest([digest(q)for q in oldpack]),code=sha(P/'resume771.py'),values_unchanged=True))
 with Node()as node,(folder/'sources.jsonl').open('a')as sf,(folder/'packets.jsonl').open('a')as pf,(folder/'rows.jsonl').open('a')as rf:
  for ix in range(max(n,nb)):
   t=trial(771700000,ix);lawlist=(['BASELINE']if ix<nb else[])+(laws if ix<n else[])
   if all((t,law+'__'+m)in have and(ix>=nn or law=='BASELINE'or(t,law+'__'+m+'_NULL')in have)for law in lawlist for m in ['K0','R_6_3']):continue
   srcs={}
   for law in lawlist:
    s=sources.get((t,law))
    if s is None:
     s=guarded_source(node,law,t,ix);assert s.get('status','ok')=='ok';s.update(index=ix,w=2);audit_final(s)if law!='BASELINE'else source_check(s);sf.write(canon(s)+'\n');sources[t,law]=s
    srcs[law]=s
   ks=node.call(dict(mode='keys',A=next(iter(srcs.values()))['A'],trial=t))
   for law,s in srcs.items():
    for m in ['K0','R_6_3']:
     cell=law+'__'+m;q=packs.get((t,cell))
     if q is None:
      q=W.packet(s,ks[m],cell,'main');r=measured(q);assert r['doubles']==0;pf.write(canon(q)+'\n');rf.write(canon(r)+'\n');allrows.append(r);packs[t,cell]=q;have.add((t,cell));a,b=count(q,lib)
      for kk in [cell,cell+'/'+q['language']]:
       if kk not in kag:kag[kk]=np.zeros_like(a);theory[kk]=np.zeros_like(b)
       kag[kk]+=a;theory[kk]+=b
     if ix<nn and law!='BASELINE'and(t,cell+'_NULL')not in have:
      try:nq=W.null_packet(q)
      except AssertionError as e:
       assert e.args==((t,-2),),repr(e);failures.append(dict(trial=t,index=ix,parent_id=cell,parent_hash=q['packet_hash'],status='NO_VALUE',native_code=-2,residual_attempt_cap=100000,meaning='Frozen channel exhausted; no replacement or zero row'));save('NULL_FAILURES.json',dict(status='INCOMPLETE',events=failures));continue
      nr=measured(nq);assert nr['doubles']==0;pf.write(canon(nq)+'\n');rf.write(canon(nr)+'\n');allrows.append(nr);have.add((t,cell+'_NULL'))
   if ix%64==63:clock('main_resume_progress',trials=ix+1,elapsed=time.monotonic()-start)
 counts=dict(collections.Counter(r['id']for r in allrows));save('MAIN_TIMING.json',dict(seconds=time.monotonic()-start,components={},rows=len(allrows),counts=counts,resumed=True,prefix='RESUME_PREFIX.json',all_originals_physical_roundtrip=True,all_sources_independently_checked=True,all_nulls_inverse_transport_checked=True,missing_controls=failures));full={k:summarize(v,theory[k])for k,v in kag.items()};save('kernel_counts.json',full,folder);save('MAIN_KERNEL_COUNTS.json',dict(role='DESCRIPTIVE',full_path=str((folder/'kernel_counts.json').relative_to(ROOT)),full_sha256=sha(folder/'kernel_counts.json'),groups={k:{f:v[f]for f in ['pooled','lag_spreads','label']}for k,v in full.items()}));z=tables(allrows,cells,'main');save('MAIN_TABLES.json',z);v=finalizer(z,cells);save('FINAL_LABEL.json',v);(P/'FINAL_LABEL.txt').write_text(renderer(v));save('MAIN_STATUS.json',dict(status='INCOMPLETE',originals='DONE',primary_n=n,null_n_planned=nn,baseline_n=nb,missing_controls=failures,report_only='NOT_RUN',ended_utc=datetime.datetime.now(datetime.timezone.utc).isoformat()));save('REPORT_ONLY_STATUS.json',dict(status='NOT_RUN',reason='Time consumed by frozen-channel no-value failure and validation; no report-only rows started'));checkpoint(6,status='INCOMPLETE',labels=v,missing_controls=failures)
