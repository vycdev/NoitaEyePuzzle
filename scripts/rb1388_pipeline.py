"""BANKREBUILD1388 case lifecycle; numerical slots shared by file locks."""
from rb1388_run import *
import rb1388_run as m

def stageleft():
 s=read(R/'STAGE1_BEGIN.json');return s['deadline_awake']-awake()
def expand(tag):
 p=read(G/'inputs'/(tag+'.json'));keys=[read(G/'outputs'/f'fresh_{tag}_pool{j}.json')['key'] for j in range(6)];outputs=[];seconds=0.
 for count in range(1,7):
  pool=G/'inputs'/f'{tag}_union{count}.pool';pool.write_text(' '.join(map(str,[count]+[v for k in keys[:count] for row in k['T'] for v in row]))+'\n')
  bp=G/'banks'/f'{tag}_union{count}_d2_deg.bank';rec=bp.with_suffix('.json');seconds+=timed([G/'banks_tool','build',G/'inputs'/(tag+'.in'),G/f'lm_{p["language"]}.bin',pool,bp,2,1,rec,'-'],f'EXPAND_{tag}_{count}',180);outputs.append(dict(count=count,pool=pin(pool),bank=pin(bp),receipt=pin(rec),row_counts=read(rec)['counts']))
 final=G/'banks'/(tag+'_d2_deg.bank');shutil.copy2(ROOT/outputs[-1]['bank']['path'],final)
 checkpoint('BANK_'+tag,status='SEALED_BEFORE_ANSWERS',bank=pin(final),pool_union_banks=outputs,expansion_worker_seconds=seconds,pools=read(R/('POOLS_'+tag+'.json')),counts=read(ROOT/outputs[-1]['receipt']['path'])['counts']);return final

def universe(n,a):
 rows=[tuple(range(n))]
 for v in itertools.combinations(range(n),3):
  for shift in (1,2):
   r=list(range(n))
   for j,x in enumerate(v):r[x]=v[(j+shift)%3]
   rows.append(tuple(r))
 for u,v,w,z in itertools.combinations(range(n),4):
  for pairs in (((u,v),(w,z)),((u,w),(v,z)),((u,z),(v,w))):
   r=list(range(n))
   for x,y in pairs:r[x],r[y]=r[y],r[x]
   rows.append(tuple(r))
 rs=readers(n,a);holes=set(range(n))-set(rs)
 return [[r for r in (rows if k else rows[:1]) if r.index((rs[k]-1)%n) in holes] for k in range(a)]
def relax(base,letters,tag,full):
 b=bankread(base)
 for k in letters:b[k]=full[k]
 out=G/'banks'/(tag+'.bank');bankwrite(out,b,len(b[0][0]));return out

def repair(tag,p,bp,source,root):
 if root['status']!='UNSAT':return bp,dict(status='NOT_NEEDED',root_status=root['status'],repair_set=[])
 full=universe(p['n'],p['a']);sweep=[]
 for start in range(0,p['a'],2):
  cc=[]
  for k in range(start,min(start+2,p['a'])):
   t=f'{tag}_REPAIR_K{k:02}';b=relax(bp,[k],t,full);ip=serialize(p,t,60,b);cc.append(dict(tag=t,input=ip,cap=60,letter=k))
  if stageleft()<max(c['cap'] for c in cc)+20:break
  for x in calls(cc):
   o=compact_native(x['op']);sweep.append(dict(letter=x['c']['letter'],status=o['status'],count=x['count'],frontier_peak=o.get('frontier_peak'),nodes=o.get('nodes'),failures=o.get('failures'),root_fixed=o.get('root_fixed',0),best_search_fixed=o.get('best_search_fixed',0),seconds=o['elapsed_seconds'],first_certificate_seconds=None if not x['count'] else next(census(x))[3]))
 def priority(r):return (0,r['first_certificate_seconds'],r['letter']) if r['count'] else (1,r['frontier_peak'] if r['frontier_peak'] is not None else 10**20,r['letter'])
 candidates=[r for r in sweep if r['status']!='UNSAT'];least=sorted(sweep,key=lambda r:(-r.get('root_fixed',0),-r.get('best_search_fixed',0),-r.get('nodes',0),-r.get('failures',0),r['letter']))[:3]
 chosen=sorted(r['letter'] for r in (sorted(candidates,key=priority)[:3] if candidates else least));pairrows=[]
 if not candidates and len(chosen)>=2:
  began=awake()
  for i,pair in enumerate(itertools.combinations(chosen,2)):
   remain=min(900-(awake()-began),stageleft()-20)
   if remain<1:break
   t=f'{tag}_PAIR_{pair[0]:02}_{pair[1]:02}';b=relax(bp,pair,t,full);cap=min(300,remain);ip=serialize(p,t,cap,b);x=calls([dict(tag=t,input=ip,cap=cap)])[0];o=compact_native(x['op']);pairrows.append(dict(letters=pair,status=o['status'],count=x['count'],seconds=o['elapsed_seconds'],first_certificate_seconds=None if not x['count'] else next(census(x))[3],frontier_peak=o.get('frontier_peak',0),root_fixed=o.get('root_fixed',0),best_search_fixed=o.get('best_search_fixed',0),nodes=o.get('nodes',0),bank=pin(b)))
  survivors=[r for r in pairrows if r['status']!='UNSAT']
  # Pair extension stays pairwise: retain one input-selected tested pair.
  if survivors:
   best=min(survivors,key=lambda r:(0,r['first_certificate_seconds'],r['letters']) if r['count'] else (1,r['frontier_peak'],r['letters']))
   chosen=list(best['letters'])
  elif pairrows:
   best=min(pairrows,key=lambda r:(-r['root_fixed'],-r['best_search_fixed'],-r['nodes'],r['letters']));chosen=list(best['letters'])
  else:chosen=[]
 out=relax(bp,chosen,tag+'_REPAIRED',full);row=dict(status='REPAIRED' if candidates else 'PAIRWISE_RELAXATION_CAPPED',root_status=root['status'],single_sweep=sweep,single_candidates=len(candidates),least_unsat_ranking='root_fixed descending, best_search_fixed descending, nodes descending, failures descending, letter ascending',repair_set=chosen,pairwise=pairrows,pairwise_budget_seconds=900,pairwise_status='CAPPED' if not candidates else 'NOT_NEEDED',bank=pin(out),input_only=True)
 checkpoint('REPAIR_'+tag,**row);return out,row

def case(tag):
 os.environ['RB1388_CASE']='1';beg=clock('CASE_BEGIN_'+tag);p=read(G/'inputs'/(tag+'.json'));bp=G/'banks'/(tag+'_d2_deg.bank');source=serialize(p,tag+'_SOURCE',1200,bp)
 t=tag+'_ROOT';ip=serialize(p,t,60,bp);x=calls([dict(tag=t,input=ip,cap=60,args=['--probe','-1','-'])])[0];root=compact_native(x['op']);bp,rr=repair(tag,p,bp,source,root)
 if rr['status']=='NOT_NEEDED':checkpoint('REPAIR_'+tag,**rr)
 budget=min(1200,max(10,stageleft()-1240));pb=probe_bank(tag+'_PROBE',source,bp,budget);bp=ROOT/pb['bank']['path'];dom=ROOT/pb['domains']['path'];t='DECODE_'+tag
 if stageleft()<(10 if pb['status']=='UNSAT' else 1220):checkpoint('CASE_'+tag,status='INCOMPLETE_TIME_LIMIT',blocker='Stage1 190-minute cap leaves less than frozen1200-second decode',repair=rr,probing=pb);return
 ip=serialize(p,t,1200,bp);x=calls([dict(tag=t,input=ip,cap=1200,args=['--freq-order','--domains',dom])])[0]
 checkpoint('CASE_'+tag,status='SEALED',wall_seconds=clock('CASE_END_'+tag)-beg,repair=rr,probing=pb,decode=read(R/('SEAL_'+t+'.json')),final_bank=pin(bp),decoder_seconds=1200,all_outputs_sealed_before_answers=True)

def stage1():
 assert read(R/'STAGE0.json')['status']=='PASS'
 if not (R/'STAGE1_BEGIN.json').exists():
  # The first pool phase was launched while this lifecycle adapter was written.
  row=next(json.loads(v) for v in (R/'CLOCK.jsonl').read_text().splitlines() if json.loads(v).get('stage')=='POOL_BEGIN_EN_b');start=read(R/'START.json')['start_awake']+row['awake_seconds'];checkpoint('STAGE1_BEGIN',stage_start_awake=start,deadline_awake=start+11400,cap_seconds=11400)
 jobs=[];launched=[]
 try:
  for tag in TAGS:
   # Projection uses frozen restart durations and measured overlap. Extra repair
   # is allowed only inside the same deadline, never by extending a case cap.
   lower=3000+10+1200
   if tag!='EN_b' and stageleft()<lower:
    checkpoint('DROP_'+tag,status='NOT_LAUNCHED_TIME_LIMIT',projected_finish_seconds=lower,remaining_stage_seconds=stageleft(),drop_order='FI_b then EN_c; required-case order retained');break
   checkpoint('PROJECTION_'+tag,remaining_stage_seconds=stageleft(),projected_minimum_seconds=lower,already_running_decodes=[j['tag'] for j in jobs if j['p'].poll() is None],worker_ceiling=2)
   if tag=='EN_b' and not (R/'POOLS_EN_b.json').exists():
    # Parent of the already-running initial pools owns and reaps those children.
    while not (R/'POOLS_EN_b.json').exists():monitor();time.sleep(2)
   elif not (R/('POOLS_'+tag+'.json')).exists():
    try:pools(tag)
    except TimeoutError:
     checkpoint('DROP_'+tag,status='BUILDER_CAPPED_STAGE1_TIME_LIMIT',remaining_stage_seconds=stageleft());break
   if stageleft()<30:break
   expand(tag);launched.append(tag)
   fd=(G/'tmp'/('CASE_'+tag+'.log')).open('w');args=[PY,'-B',__file__,'case',tag];p=subprocess.Popen(args,stdout=fd,stderr=subprocess.STDOUT,start_new_session=True,cwd=ROOT);event('CONTROLLERS',event='launch',tag=tag,pid=p.pid,args=args);jobs.append(dict(tag=tag,p=p,fd=fd,start=awake()))
   # Reap finished controllers, but overlap the next input-only builder.
   for j in jobs:
    if j['p'].poll() is not None and not j.get('reaped'):
     j['p'].wait();j['fd'].close();j['reaped']=True;event('CONTROLLERS',event='reap',tag=j['tag'],pid=j['p'].pid,returncode=j['p'].returncode);assert j['p'].returncode==0,(j['tag'],(G/'tmp'/('CASE_'+j['tag']+'.log')).read_text()[-3000:])
  while any(j['p'].poll() is None for j in jobs):
   monitor()
   if stageleft()<2:
    for j in jobs:
     if j['p'].poll() is None:os.killpg(j['p'].pid,signal.SIGKILL)
    break
   time.sleep(2)
 finally:
  for j in jobs:
   if j['p'].poll() is None:os.killpg(j['p'].pid,signal.SIGKILL)
   j['p'].wait()
   if not j.get('reaped'):j['fd'].close();event('CONTROLLERS',event='reap',tag=j['tag'],pid=j['p'].pid,returncode=j['p'].returncode)
 checkpoint('STAGE1',status='OUTPUTS_SEALED',launched=launched,cases=[read(R/('CASE_'+t+'.json')) if (R/('CASE_'+t+'.json')).exists() else dict(tag=t,status='NOT_RUN_TIME_LIMIT') for t in TAGS],remaining_stage_seconds=stageleft())

if __name__=='__main__':
 command=sys.argv[1]
 if command=='stage1':stage1()
 elif command=='case':case(sys.argv[2])
