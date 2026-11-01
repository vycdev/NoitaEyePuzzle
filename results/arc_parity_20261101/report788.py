print('788_REPORT_COHORT_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from adapter788 import *
from decision788 import *
def run(slot):
 checkpoint('report_before_part'+str(slot));alloc=read(D/'MAIN_ALLOCATION.json');built=read(D/'BUILD_STATUS.json')['built'];folder=G/'report'/f'part{slot}';folder.mkdir(parents=True,exist_ok=True);assert not(folder/'rows.jsonl').exists()
 primsources={};trials=[]
 for l in(G/'main'/f'part{slot}'/'sources.jsonl').open():
  s=json.loads(l)
  if s['source_tag']!=B782.text_tag('IRREG_SB3L'):continue
  if len(trials)>=max(alloc['report_counts'].values(),default=0)//2:break
  trials.append((s['trial'],s['index']));primsources[s['trial']]=s
 jobs=[dict(trial=t,index=i,A=len(T.S.book_for(i)['alphabet']),skip_dials=True)for t,i in trials];j=folder/'source_jobs.json';dest=folder/'mapfree_sources.jsonl';write(j,jobs)
 # The map-free sources finish their unchanged no24 law before key creation.
 with(folder/'sources_launch.log').open('wb')as f:rc=subprocess.run([str(G/'watch788'),'report_sources'+str(slot),'600',str(D/'nodeexec788.py'),str(D/'mapfree788.cjs'),str(j),str(dest)],stdin=subprocess.PIPE,stdout=f,stderr=subprocess.STDOUT).returncode
 assert rc==0,(folder/'sources_launch.log').read_text()[-2000:]
 free={q['trial']:q for q in map(json.loads,dest.open())};sources={}
 for t,i in trials:
  sources[t,'SB3L']=primsources[t]
  for name in ['LF','LP']:
   s=mapfree_source(free[t]['sources'][name],t,i,name);assert T.no24(s['pt'])is None;sources[t,name]=s
 kk=keys(jobs,folder/'keys');counts=Counter();start=time.monotonic();seen=set()
 with(folder/'rows.jsonl').open('x')as rf,(folder/'packets.jsonl').open('x')as pf,(folder/'sources.jsonl').open('x')as sf:
  for cellindex,a in enumerate(REPORT):
   n=alloc['report_counts'][a]
   if not built[a]or not n:continue
   for t,i in trials[:n//2]:
    s=sources[t,kind(a)];k=makekey(a,kk[t]['keys'],t);auditkey(a,k);p=packet(s,k,a,'report');r=measure(p);assert not r['doubles'];rf.write(canonical(r)+'\n');pf.write(canonical(p)+'\n');counts[a]+=1
    if(t,kind(a))not in seen:sf.write(canonical(s)+'\n');seen.add((t,kind(a)))
    if counts[a]%64==0:heartbeat()
   rf.flush();pf.flush();sf.flush();write(D/f'REPORT_CELL_{cellindex}_PART{slot}.json',dict(cell=a,n=counts[a],utc=utc()))
   # Global per-cell order across the two own workers, never another lane.
   while not(D/f'REPORT_CELL_{cellindex}_PART{1-slot}.json').exists():
    assert elapsed()<12600,'report validation/delivery reserve';heartbeat();time.sleep(1)
   print('788_REPORT_CELL',slot,a,counts[a],flush=True)
 ex={a:alloc['report_counts'][a]//2 for a in REPORT if built[a]and alloc['report_counts'][a]>0};validate([json.loads(l)for l in(folder/'rows.jsonl').open()],ex,'report',read(D/'PLAN_EXPECTATIONS.json'))
 write(D/f'REPORT_COUNTS_PART{slot}.json',dict(expected=ex,actual=dict(counts),seconds=time.monotonic()-start,source_no24_before_keys=True));checkpoint('report_part'+str(slot),counts=dict(counts))
if __name__=='__main__':run(int(sys.argv[1]))
