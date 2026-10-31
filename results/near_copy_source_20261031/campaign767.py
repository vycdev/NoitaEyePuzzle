print('767_CAMPAIGN',flush=True)
import faulthandler;faulthandler.enable()
from stages767 import *
from frontier767 import eligible as eligible_rows,ranking as rank_rows
def draw(stage,laws,machines,n,nn,base,include_baseline=True):
 clock(stage+'_before');t0=time.monotonic();folder=G/stage;folder.mkdir(exist_ok=True);assert not(folder/'rows.jsonl').exists(),'no silent cohort append'
 timings=collections.Counter();allrows=[];chars=0;source_count=0
 with Node()as node,(folder/'sources.jsonl').open('w')as sf,(folder/'packets.jsonl').open('w')as pf,(folder/'rows.jsonl').open('w')as rf:
  for index in range(n):
   t=trial(base,index);before=time.monotonic();sources={law:fresh_source(node,law,t,index)for law in(['BASELINE']if include_baseline else[])+list(laws)};timings['source']+=time.monotonic()-before
   for law,s in sources.items():
    assert s.get('status','ok')=='ok',(law,t,s.get('status'));source_check(s)
    if law!='BASELINE':assert independent_plain(s['pt'])['largest']<=5,'final source largest exceeds5'
    sf.write(canon(s)+'\n');source_count+=1
   before=time.monotonic();ks=node.call(dict(mode='keys',A=next(iter(sources.values()))['A'],trial=t));timings['keys']+=time.monotonic()-before
   for law,s in sources.items():
    for machine in machines:
     if law!='BASELINE'and machine not in machines:continue
     if stage in('pilot','main')and law!='BASELINE'and law+'__'+machine not in load(P/'CHOSEN_CELLS.json')['cells']:continue
     before=time.monotonic();q=W.packet(s,ks[machine],law+'__'+machine,stage);timings['codec_and_physical']+=time.monotonic()-before;chars+=1027
     before=time.monotonic();r=measured(q);timings['counter']+=time.monotonic()-before;pf.write(canon(q)+'\n');rf.write(canon(r)+'\n');allrows.append(r)
     if index<nn and law!='BASELINE':
      before=time.monotonic();nq=W.null_packet(q);timings['null']+=time.monotonic()-before
      before=time.monotonic();nr=measured(nq);timings['counter_null']+=time.monotonic()-before;pf.write(canon(nq)+'\n');rf.write(canon(nr)+'\n');allrows.append(nr)
   if index%32==31:clock(stage+'_progress',trials=index+1,elapsed=time.monotonic()-t0)
 save(stage.upper()+'_TIMING.json',dict(seconds=time.monotonic()-t0,components=dict(timings),source_objects=source_count,rows=len(allrows),characters_physically_verified=chars,originals=sum(not r['control']for r in allrows),nulls=sum(r['control']for r in allrows)))
 return allrows
def frontier():
 clock('stage3_before');screen=load(P/'CLOSURE_SCREEN.json')
 if screen['step_stop']:
  save('FRONTIER_STATUS.json',dict(status='NOT_RUN',reason=screen['step_stop']));return
 # Frozen lesson764 margin read from763 W2 rows, before any frontier draw.
 rows=[r for r in stream(ROOT/'results/branch_key_card_20261031/generated/main/rows.jsonl')if r['id']in('K0','R_6_3')and not r['control']]
 margins={}
 for arm in('K0','R_6_3'):
  v=[r for r in rows if r['id']==arm];k=sum(max(r['component_sizes'],default=0)<=5 for r in v);margins[arm]=dict(n=len(v),share_largest_le5=k/len(v),threshold=.10,margin=k/len(v)-.10,passes=k/len(v)>=.10)
 save('FRONTIER_GATE_MARGINS.json',dict(status='PASS',source='763 committed/saved W2 rows',largest_gate=margins))
 laws=screen['surviving_settings'];rs=draw('frontier',laws,['K0','R_6_3'],64,0,767230000);z=tables(rs,[],'frontier');ranked={};chosen=[]
 for machine in('K0','R_6_3'):
  options=[]
  for j,law in enumerate(laws):
   cell=law+'__'+machine;vv=[r for r in rs if r['id']==cell];g=z['groups'][cell+'/all'];d=g['scalar'];options.append(dict(cell=cell,eligible=eligible_rows(vv),score=rank_rows(vv,j)))
  ranked[machine]=sorted(options,key=lambda x:x['score']);best=next((o for o in ranked[machine]if o['eligible']),None)
  if best:chosen.append(best['cell'])
 # Prefer the same source only among cells tied on all three numerical ranks.
 if len(chosen)==2 and chosen[0].split('__')[0]!=chosen[1].split('__')[0]:
  for a in ranked['K0']:
   for b in ranked['R_6_3']:
    if a['eligible']and b['eligible']and a['cell'].split('__')[0]==b['cell'].split('__')[0]and a['score'][:3]==next(x for x in ranked['K0']if x['cell']==chosen[0])['score'][:3]and b['score'][:3]==next(x for x in ranked['R_6_3']if x['cell']==chosen[1])['score'][:3]:chosen=[a['cell'],b['cell']]
 save('FRONTIER_TABLES.json',z);save('FRONTIER_RANK.json',dict(ranked=ranked,chosen=chosen));save('CHOSEN_CELLS.json',dict(cells=chosen))
 s=state();s['step_stop']=None if chosen else'NO_ELIGIBLE_ARM';seal(s);save('STAGE3_FRONTIER_CHECKPOINT.json',dict(clock=clock('stage3_frontier_checkpoint'),chosen=chosen))
 if not chosen:return
 machines=sorted({c.split('__')[-1]for c in chosen});laws=sorted({c.split('__')[0]for c in chosen});rs=draw('pilot',laws,machines,256,64,767240000);z=tables(rs,chosen,'pilot');save('PILOT_TABLES.json',z)
 n=load(P/'POWER.json')['main_n'];nn=load(P/'POWER.json')['null_n'];tim=load(P/'PILOT_TIMING.json')['components'];forecast={k:2*v*(nn/64 if k in('null','counter_null')else n/256)for k,v in tim.items()};save('MAIN_FORECAST.json',dict(components_doubled=forecast,total_doubled_seconds=sum(forecast.values()),originals=n,own_nulls=nn,report_originals=1024,conditional='The same measured serial pipeline, with no speculative speedup.'))
 save('STAGE3_CHECKPOINT.json',dict(status='PASS',clock=clock('stage3_checkpoint'),chosen=chosen))
def main_ready():
 # Read commit metadata only; never765/766 research notes/results.
 r=subprocess.run(['git','-c','pack.threads=1','-c','index.threads=1','-c','maintenance.auto=false','-c','gc.auto=0','log','-20','--format=%H %s','origin/main'],stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,text=True,check=True)
 return any('766'in s for s in r.stdout.splitlines())or datetime.datetime.now(datetime.timezone.utc).hour>=11 and datetime.datetime.now(datetime.timezone.utc).minute>=30
def main():
 clock('stage4_before');s=state()
 if s['step_stop']or not s['powered']:save('MAIN_STATUS.json',dict(status='NOT_RUN',reason=s['step_stop']or'UNPOWERED'));return
 assert main_ready(),'external scheduling fence: wait for766 commit or11:30UTC'
 chosen=load(P/'CHOSEN_CELLS.json')['cells'];machines=sorted({c.split('__')[-1]for c in chosen});laws=sorted({c.split('__')[0]for c in chosen});power=load(P/'POWER.json');n,nn=power['main_n'],power['null_n'];remaining=STOP-time.time();forecast=load(P/'MAIN_FORECAST.json')['total_doubled_seconds'];incomplete=False
 if forecast+1200>remaining:n=2048;nn=n//2;incomplete=True
 s['complete']=not incomplete;seal(s);save('MAIN_ALLOCATION.json',dict(originals=n,nulls=nn,incomplete=incomplete,shrink_rule='time-only; report-only first, primary2048 second'))
 rs=draw('main',laws,machines,n,nn,767250000);z=tables(rs,chosen,'main');save('MAIN_TABLES.json',z);v=finalizer(z,chosen);save('FINAL_LABEL.json',v);(P/'FINAL_LABEL.txt').write_text(renderer(v));save('STAGE4_CHECKPOINT.json',dict(status='PASS',clock=clock('stage4_checkpoint'),label=v))
