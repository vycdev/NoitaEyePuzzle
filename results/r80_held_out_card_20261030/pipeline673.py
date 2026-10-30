"""Frozen step 673 stage driver. Only synthetic packets before numeric seal."""
import collections,datetime,hashlib,json,math,os,pathlib,subprocess,sys,time
from counters673 import score
from recount673 import recount
from physical673 import verify
from slow673 import slow_detect,slow_floors
from report673 import write,placement
from reconstruct673 import rebuild,render,placement2
from runner673 import D,G,DEADLINE,RESERVE,clock,run

def read(p):
 with p.open() as f:
  for line in f:yield json.loads(line)
def save(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def pin(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return {'path':str(p.relative_to(D)),'bytes':p.stat().st_size,'sha256':h.hexdigest()}
def eq(a,b):
 if isinstance(a,(int,float)) and isinstance(b,(int,float)):return math.isclose(a,b,rel_tol=2e-10,abs_tol=2e-9)
 return a==b
def env():
 e=os.environ.copy();e.update(PYTHONDONTWRITEBYTECODE='1',EDIT_NAMESPACE='673000000',NOITA_DATA_ROOT=str(G/'public'),TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',VECLIB_MAXIMUM_THREADS='1',NUMEXPR_NUM_THREADS='1',UV_THREADPOOL_SIZE='1');return e

def select(jobs):
 blocks=[jobs[i] for i in range(0,len(jobs),2)];out=[]
 for lang in ('en','fi'):
  cand=[q for q in blocks if q['language']==lang];chosen=[];seen=set()
  for q in cand:
   if q['book'] not in seen:chosen.append(q['trial']);seen.add(q['book'])
  for q in cand:
   if len(chosen)>=8:break
   if q['trial'] not in chosen:chosen.append(q['trial'])
  assert len(chosen)==8;out+=chosen
 return out

def freeze():
 clock('freeze_before');assert json.loads((D/'FINAL_CONTROLS.json').read_text())['status']=='PASS';assert json.loads((D/'PREP_CONTROLS.json').read_text())['status']=='PASS';assert json.loads((D/'TABLE_INSTRUMENT.json').read_text())['status']=='PASS'
 jobs={s:json.loads((G/(s+'_proposed_jobs.json')).read_text()) for s in ('pilot','main')};selection={s:{'slow_blocks':select(v),'replay_blocks':[v[i]['trial'] for i in range(0,16,2)]} for s,v in jobs.items()}
 assert all(len(set(q['slow_blocks']))==16 and len(set(q['replay_blocks']))==8 for q in selection.values());save(D/'AUDIT_SELECTION.json',selection)
 protocol={'stage':'frozen before pilot','start_utc':'2026-10-30T11:07:33Z','cap_seconds':10800,'reserve_seconds':1200,'pilot_blocks':64,'main_blocks':4096,'arms':['R_8_0','K0'],'source_edit_namespace':673000000,'rail_order_namespace':673000000,'trial_domains':{'preparation':673000000,'pilot':673100000,'main':673200000},'seed_law':'construction611 internal seed unchanged','source_and_canonical_discovery':'shared authenticated 644 factories and dual detector','H':'exact 644 ordering and producer marginal definition','j5_floors':[18,13,69,119,25],'C5':'J5 plus S2 45..95, actual early <=6/144 and late >=8/144; conflict/UNKNOWN veto','depth':'own-arm corners, nearest-rank central 95%, equality inside, missing outside, null references omitted, INF retained; upper mid-tail vs leave-one-out counts; fewer than two references undefined','bootstrap':'2000 paired block draws per actual language/book stratum; fixed books','main_rule':'all 4096 blocks, no pruning, report-only ranks, no weights or verdict','forecast_gate':'twice complete forecast plus 1200 <=5400 and remaining cap; no pilot-advantage gate','selection':'fixed by jobs, availability/book before scores; 16 distinct 8/language covering all books, replay 8 distinct 4/language'}
 save(D/'PROTOCOL_673.json',protocol)
 files=[p for p in D.iterdir() if p.suffix in ('.py','.cjs')]+[D/'PROTOCOL_673.json',D/'AUDIT_SELECTION.json',D/'FINAL_CONTROLS.json',D/'PREP_CONTROLS.json',D/'TABLE_INSTRUMENT.json',D/'TABLE_EXPECTED.json',D/'DEPTH_CONTROLS.json',D/'TABLE_CONTROLS.json',G/'pilot_proposed_jobs.json',G/'main_proposed_jobs.json']
 files+=sorted((D/'reused611').rglob('*'));files=[p for p in files if p.is_file() and '__pycache__' not in str(p)]
 save(D/'FREEZE_673.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'files':[pin(p) for p in sorted(files)]});clock('freeze_checkpoint')
def checkfreeze():
 for x in json.loads((D/'FREEZE_673.json').read_text())['files']:assert pin(D/x['path'])==x,x['path']

def execute(stage):
 checkfreeze();clock(stage+'_before');jobs=json.loads((G/(stage+'_proposed_jobs.json')).read_text());g=G/stage
 gen=run(stage,jobs,True);assert gen['status']=='PASS';t=time.monotonic();rows=[];identities=[]
 with (g/'rows.jsonl').open('w') as f:
  for p in read(g/'packets.jsonl'):
   r=score(p);audit=recount(p['S'],p['H']);diff=[k for k in audit if not eq(r[k],audit[k])]
   if diff:identities.append({'trial':p['trial'],'id':p['id'],'fields':diff});continue
   rows.append(r);f.write(json.dumps(r,sort_keys=True,allow_nan=False)+'\n')
 score_seconds=time.monotonic()-t;save(D/(stage.upper()+'_DISCREPANCIES.json'),identities);assert not identities and len(rows)==len(jobs)
 clock(stage+'_scored');t=time.monotonic();subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'share673.cjs'),str(g/'packets.jsonl'),str(g/'sharing.json')],env=env(),cwd=D.parents[1],check=True,timeout=max(1,DEADLINE-RESERVE-time.time()));share_seconds=time.monotonic()-t
 shares=json.loads((g/'sharing.json').read_text())['records'];assert len(shares)*2==len(jobs)
 for i,x in enumerate(shares):
  q=jobs[2*i];assert x['trial']==q['trial'] and x['language']==q['language'] and x['book']['id']==q['book']
 clock(stage+'_sharing_checkpoint');by={(r['trial'],r['id']):r for r in rows};selection=json.loads((D/'AUDIT_SELECTION.json').read_text())[stage];slowset=set(selection['slow_blocks']);replayset=set(selection['replay_blocks']);kept=[];chars=0;physical=collections.Counter();slow=[];tphys=tslow=0
 for p in read(g/'packets.jsonl'):
  r=by[p['trial'],p['id']]
  if r['group_corner'] or p['trial'] in slowset:
   t=time.monotonic();chars+=verify(p);tphys+=time.monotonic()-t;physical[p['id']]+=1
  if p['trial'] in slowset:
   t=time.monotonic();H=slow_detect(p['S']);assert H==p['H'];z=slow_floors(p['S'],H)
   for k,v in z.items():assert eq(r[k],v),(p['trial'],p['id'],k,r[k],v)
   h=recount(p['S'],H)
   for k,v in h.items():assert eq(r[k],v),(p['trial'],p['id'],k)
   tslow+=time.monotonic()-t;slow.append({'trial':p['trial'],'id':p['id']})
  if p['trial'] in replayset:kept.append(p)
 assert len(slow)==32 and len({x['trial'] for x in slow})==16 and len(kept)==16
 clock(stage+'_physical_slow_checkpoint');rjobs=[q for q in jobs if q['trial'] in replayset];t=time.monotonic();rr=run(stage+'_replay',rjobs,True);replayed=list(read(G/(stage+'_replay')/'packets.jsonl'));assert replayed==kept
 for p in replayed:
  r=score(p);assert r==by[p['trial'],p['id']]
  for k,v in recount(p['S'],p['H']).items():assert eq(r[k],v)
 replay_seconds=time.monotonic()-t;clock(stage+'_replay_checkpoint')
 t=time.monotonic();table=g/'report';z=write(rows,table);summary_seconds=time.monotonic()-t
 t=time.monotonic();indices=json.loads((table/'bootstrap_indices.json').read_text());zz=rebuild(rows,indices);assert zz==z and render(zz)==(table/'TABLES.md').read_text();probe={f:0 for f in __import__('depth673').H};p=placement(probe,rows);assert p==placement2(probe,rows);rebuild_seconds=time.monotonic()-t
 clock(stage+'_report_checkpoint');receipt={'stage':stage,'attempted_blocks':len(jobs)//2,'completed_blocks':len(rows)//2,'packets':len(rows),'source_base_key_shared_blocks':len(shares),'physical_characters':chars,'physical_packets':dict(physical),'slow_packets':slow,'replay_blocks':selection['replay_blocks'],'replay_packets':len(replayed),'row_discrepancies':identities,'json_markdown_depth_rebuild':'PASS','components_seconds':{'generation':gen['seconds'],'both_measurements':score_seconds,'source_key_audit':share_seconds,'physical':tphys,'slow':tslow,'seed_replay':replay_seconds,'summary':summary_seconds,'reconstruction_depth':rebuild_seconds},'pins':[pin(g/x) for x in ('jobs.json','packets.jsonl','rows.jsonl','sharing.json')]+[pin(table/x) for x in ('SUMMARY.json','TABLES.md','bootstrap_indices.json')]}
 save(D/(stage.upper()+'_CHECKPOINT.json'),receipt);return rows,receipt

def forecast(receipt):
 c=receipt['components_seconds'];n=receipt['packets'];blocks=n//2;table=json.loads((D/'TABLE_INSTRUMENT.json').read_text())['seconds'];
 # Charge up to every main packet as a corner; include full-sized table/reference costs twice.
 physical_per=c['physical']/sum(receipt['physical_packets'].values()) if sum(receipt['physical_packets'].values()) else 0
 depth_test=json.loads((D/'DEPTH_CONTROLS.json').read_text())['elapsed_seconds'];parts={'generation':c['generation']*8192/n,'both_measurements':c['both_measurements']*8192/n,'source_key_audit':c['source_key_audit']*4096/blocks,'physical_worst_case':physical_per*8192,'slow_32_packets':c['slow'],'replay_16_packets':c['seed_replay'],'full_file_summary':max(table,c['summary']),'independent_reconstruction':max(table,c['reconstruction_depth']),'six_maximum_4096_corner_depths_twice':12*depth_test,'setup_and_io':60};total=sum(parts.values());remaining=DEADLINE-time.time();ok=2*total+RESERVE<=5400 and 2*total+RESERVE<=remaining
 out={'components_seconds':parts,'complete_forecast_seconds':total,'doubled_plus_delivery_seconds':2*total+RESERVE,'remaining_seconds':remaining,'fits':ok,'conservative_reference':'each of six scopes charged 4096 references in both consumers','not_a_power_or_advantage_gate':True};save(D/'RUNTIME_673.json',out);clock('forecast_checkpoint');return out

def seal(rows):
 clock('numeric_seal_before');g=G/'main';paths=[g/'rows.jsonl',g/'report/SUMMARY.json',g/'report/TABLES.md',g/'report/bootstrap_indices.json',D/'MAIN_CHECKPOINT.json'];save(D/'NUMERICAL_SEAL_673.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'files':[pin(p) for p in paths],'target_read':False});clock('numeric_seal_checkpoint')
def place(rows):
 for p in json.loads((D/'NUMERICAL_SEAL_673.json').read_text())['files']:assert pin(D/p['path'])==p
 # Sole read of the 644 scalar-vector file; no Eye arrays.
 target=json.loads((D.parent/'r63_held_out_card_20261030/PUBLISHED_H_ONCE.json').read_text());p=placement(target,rows);assert p==placement2(target,rows);save(D/'PUBLISHED_PLACEMENT_673.json',{'placement':p,'target_placed_after_seal':True,'interpretation':'report-only empirical compatibility ranks conditional on fixed books; not family probabilities or gate credit'});clock('placement_checkpoint')
if __name__=='__main__':
 op=sys.argv[1]
 if op=='freeze':freeze()
 elif op=='pilot':
  rows,receipt=execute('pilot');v=forecast(receipt);assert v['fits'],'runtime gate fails before main'
 elif op=='main':
  assert json.loads((D/'RUNTIME_673.json').read_text())['fits'];rows,receipt=execute('main');seal(rows);place(rows)
