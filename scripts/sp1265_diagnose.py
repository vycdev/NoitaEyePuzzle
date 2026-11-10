"""Two foreground numerical workers; only step1259's already graded inputs."""
from sp1265_campaign import queried,accuracy
from sp1265_solver import *
import ctypes

def batch(cases):
 pending=list(cases);live=[];rows=[];lib=ctypes.CDLL('/usr/lib/libproc.dylib')
 try:
  while pending or live:
   while pending and len(live)<2:
    tag,p=pending.pop(0);clock('launch_'+tag);assert (DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()>p['cap']+900
    ip=G/'inputs'/(tag+'.json');op=G/'outputs'/(tag+'.json');assert not op.exists();write(ip,p);log=op.with_suffix('.log');fd=log.open('w');tick=time.monotonic();env=os.environ.copy();env['TC1245_CASE_STARTED_MONO']=str(tick)
    child=subprocess.Popen([PY,'-B','scripts/sp1265_solver.py','superset',str(ip),str(op)],stdout=fd,stderr=subprocess.STDOUT,env=env)
    live.append(dict(tag=tag,p=p,ip=ip,op=op,log=log,fd=fd,tick=tick,child=child,peak=0));event('CHILDREN1265',dict(event='launch',tag=tag,pid=child.pid,cap=p['cap']))
   for d in live[:]:
    ch=d['child'];elapsed=time.monotonic()-d['tick'];rc=ch.poll();why=None
    if rc is None:
     buf=ctypes.create_string_buffer(96);got=lib.proc_pidinfo(ch.pid,4,0,buf,96)
     if got==96:
      rss=(ctypes.c_uint64*2).from_buffer(buf)[1];d['peak']=max(d['peak'],rss)
      if rss>6*1024**3:why='OWN_RSS_6_GIB'
     # A child can exit between poll and proc_pidinfo; missing exit RSS is
     # not a solver failure. The wall cap remains enforced independently.
     if elapsed>=d['p']['cap']:why='STRICT_INCLUSIVE_TIME_CAP'
     if why:ch.kill();rc=ch.wait()
    if rc is None:continue
    ch.wait();d['fd'].close();elapsed=time.monotonic()-d['tick'];op=d['op']
    if why:
     if op.exists():op.rename(op.with_suffix('.late_uncredited.json'))
     write(op,dict(status='CAPPED',reason=why,keys=[],seconds=elapsed))
    assert (rc==0 or why) and op.exists(),(d['tag'],rc,d['log'].read_text()[-3000:])
    out=read(op);r=dict(tag=d['tag'],status=out['status'],keys=len(out['keys']),seconds=elapsed,input=pin(d['ip']),output=pin(op),log=pin(d['log']),peak_rss_bytes=d['peak'])
    event('CHILDREN1265',dict(event='reap',tag=d['tag'],pid=ch.pid,returncode=rc,reason=why,seconds=elapsed,peak_rss_bytes=d['peak']));rows.append(r);live.remove(d);print('DONE',d['tag'],out['status'],round(elapsed,3),flush=True);dump('RUNNING1265',dict(rows=rows,remaining=len(pending)+len(live)))
   if live:time.sleep(.25)
 finally:
  for d in live:
   ch=d['child']
   if ch.poll() is None:ch.kill()
   ch.wait();d['fd'].close()
 return {r['tag']:r for r in rows}

def score(p,a,r):
 op=ROOT/r['output']['path'];out=read(op);probs=np.load(str(op)+'.marginals.npy');acc=accuracy(probs,a,queried(p,a));rd=read(str(op)+'.round.json');selected={x['letter']:x['pool'] for x in rd['letters']};support_correct=sum(len(set(selected[j])&{i for i,v in enumerate(a['T'][j]) if i!=v}) for j in selected)
 for key in out['keys']:model.verify(p,key)
 return dict(**r,certified=bool(out['keys']),accuracy=acc,support_selected=support_correct,support_total=sum(sum(i!=v for i,v in enumerate(a['T'][j])) for j in selected),round_stage=out.get('rounding',{}).get('stage'),best_loss=(out.get('soft') or {}).get('best_surrogate_loss'),soft_iterations=(out.get('soft') or {}).get('iterations'),soft_seconds=(out.get('soft') or {}).get('seconds'))

def main():
 clock('stage1_begin');cases=[];recalls=[];pins=[]
 for origin,width in [('wf1261',6),('wd1259',6),('wd1259',8)]:
  for i,lang in enumerate(('EN','FI')):
   tag=f'width{width}_plant{i}_{lang}';src=ROOT/f'generated/{origin}';ip=src/'inputs'/(tag+'.json');ap=src/'answers'/(tag+'.json');op=src/'outputs'/(tag+'.json');p=read(ip);a=read(ap);z=np.load(str(op)+'.marginals.npy');rs=model.banks();by=[]
   order={j:sorted(range(83),key=lambda r:(-float(1-z[j,r,r]),r))for j in range(1,27)}
   for m in (0,2,4,8):
    per=[]
    for j in range(1,27):
     true={r for r,v in enumerate(a['T'][j])if r!=v};hit=len(true&set(order[j][:width+m]));per.append(dict(letter=j,hits=hit,total=width,recall=hit/width))
    by.append(dict(m=m,hits=sum(v['hits']for v in per),total=26*width,recall=sum(v['hits']for v in per)/(26*width),per_letter=per))
   recalls.append(dict(origin=origin,support=width,language=lang,rows=by));pins.append(dict(input=pin(ip),answer=pin(ap),marginals=pin(Path(str(op)+'.marginals.npy')),rounding=pin(Path(str(op)+'.round.json'))))
   for m in (2,4,8):
    pools={}
    for j in range(1,27):
     true={r for r,v in enumerate(a['T'][j])if r!=v};wrong=[r for r in order[j]if r not in true][:m];pools[str(j)]=sorted(true|set(wrong))
    pp=dict(p,cap=300,candidate_supports=pools,diagnostic_marginals=str(op)+'.marginals.npy',diagnostic_rounding=str(op)+'.round.json')
    cases.append((f'diag_{origin}_s{width}_{lang}_m{m}',pp))
 dump('DIAGNOSTIC_FREEZE1265',dict(utc=utc(),already_graded_inputs=True,before_calls=True,pins=pins,cap=300,workers=2,mode='Pinned exact certifier plus outside-superset identity units; frozen soft marginals guide retractable moved-value assumptions. No fit or new text.',recall_ranking='descending1-diagonal, stable row tie break',code=[pin(ROOT/f'scripts/sp1265_{v}.py')for v in ('solver','sat','diagnose')]))
 dump('SUPPORT_RECALL1265',dict(utc=utc(),rows=recalls))
 # Child mode is explicitly superset, not fitted solve.
 rows=batch(cases);scores=[]
 for tag,p in cases:
  r=rows[tag];out=read(ROOT/r['output']['path']);scores.append(dict(**r,certified=bool(out['keys']),reason=out['reason']))
 good=[]
 for m in (2,4,8):
  recall_ok=all(next(v for v in row['rows']if v['m']==m)['recall']>=.95 for row in recalls)
  exact_ok=all(r['certified'] and r['seconds']<=300 for r in scores if r['tag'].endswith('_m'+str(m)))
  if recall_ok and exact_ok:good.append(m)
 decision='soft_ranked_supersets'if good else'exact_s_support_EM'
 dump('DIAGNOSIS1265',dict(utc=utc(),recalls=recalls,rows=scores,passing_m=good,decision=decision,strict_rule='A single m must satisfy >=95% aggregate support recall per case and exact certificates on all six graded cases within300s.',elapsed=clock('stage1_complete')))
 checkpoint('Stage1 recall and supplied-superset exact diagnosis complete')
if __name__=='__main__':main()
