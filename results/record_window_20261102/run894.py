from decision894 import *
from source894 import *
from scipy.stats import binom

def verify_freeze():
 f=read(D/'FREEZE.json')
 for name,h in f['pins'].items():assert sha(D/name)==h,('FROZEN_CHANGE',name)

def power(n,fl):
 k=math.ceil(n*fl-1e-12)
 return dict(n=n,floor=fl,threshold=k,true_1_5_floor=float(binom.sf(k-1,n,1.5*fl)),true_half_floor=float(binom.sf(k-1,n,.5*fl)))
def power_ok(p):return p['true_1_5_floor']>=.9 and p['true_half_floor']<=.05

def use_books(untouched):
 if untouched:
  import re
  text=' '.join(re.findall('[A-Z]+', (ROOT/'data/reference_texts/newton_ms28_english_tablet.txt').read_text().upper()))+' '
  b=dict(book='newton_ms28_english_tablet',language='en',alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZ ',text=text)
  F.BOOKS=[b];F.WORDS={}
 else:F.BOOKS=read(BOOKPATH);F.WORDS={}

def makegroups(rows):
 out={}
 for c in sorted({r['cell']for r in rows}):
  rr=[r for r in rows if r['cell']==c];out[c]=summary(rr)
  out[c]['languages']={lang:summary([r for r in rr if r['language']==lang])for lang in sorted({r['language']for r in rr})}
  out[c]['books']=dict(collections.Counter(str(r['book'])for r in rr));out[c]['deep4plus']=[statistics.mean(r['deep4plus'][b]for r in rr)for b in range(5)]
 return out

def run(stage,cells,n,untouched=False,real=False,null=True):
 clock(stage+'_before',n=n,cells=cells,untouched=untouched);tic=time.monotonic();use_books(untouched);base={'pilot':894400000,'selection':894500000,'study':894600000,'untouched':894700000}[stage]
 jobs=[dict(trial=base+i,A=27 if untouched or i%2==0 else 30)for i in range(n)];folder=G/(stage+'_keys');folder.mkdir(exist_ok=True);write(folder/'jobs.json',jobs)
 with(folder/'node.log').open('w')as log:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'keys894.cjs'),str(folder/'jobs.json'),str(folder/'bases.jsonl')],check=True,stdout=log,stderr=subprocess.STDOUT)
 for line in(folder/'bases.jsonl').open():
  z=json.loads(line);KEYS[z['trial']]=z
 rows=[];source_stats=collections.defaultdict(list);prior_elapsed=read(D/'FORECAST.json')['seconds']+read(D/'CONTROLS.json')['seconds']
 for prev in ['PILOT.json','SELECTION.json','CONFIRM_STUDY.json']:
  if(D/prev).exists():prior_elapsed+=read(D/prev).get('seconds',0)
 with(G/(stage+'_packets.jsonl')).open('w')as pf,(G/(stage+'_sources.jsonl')).open('w')as sf,(G/(stage+'_rows.jsonl')).open('w')as rf:
  def emit(s,k,m,st,i,child=False,parent=None):
   p=makepacket(s,k,m,st,i,stage);r=p['row'];r['deep4plus']=[sum(x[4:])for x in depths(s['pt'])]
   if child:r['cell']+='_NULL';r['parent_hash']=parent;r['null_kind']='independent_public_fields'
   assert r['joint_map_late']==bool(r['MAPW']and r['LATE5']);rows.append(r);pf.write(canon(p)+'\n');rf.write(canon(r)+'\n');return p
  for i in range(n):
   assert time.monotonic()-tic+prior_elapsed<3300,'MACHINE_BUDGET_3300S'
   ks={m:key(base+i,27 if untouched or i%2==0 else 30,m)for m in MACHINES}
   for st in sorted(cells):
    active=cells[st]
    s=source(st,seed(stage,st,i),i);ns=textnull(s,seed(stage,'null',st,i))if null else None
    source_stats[st].append(dict(index=i,attempts=s['attempts'],null_attempts=ns.get('null_attempts',1)if ns else 0,depth4plus=[sum(x[4:])for x in depths(s['pt'])],forecast=forecast(s['pt'])))
    sf.write(canon(dict(source=s,null=ns))+'\n')
    for m in active:
     p=emit(s,ks[m],m,st,i)
     if null:emit(ns,ks[m],m,st,i,True,p['row']['packet_hash'])
   if real:
    s=real_source('REAL',seed(stage,'REAL',i),i)
    for m in MACHINES:emit(s,ks[m],m,'REAL',i)
   if i%128==127:pf.flush();rf.flush();sf.flush();clock(stage+'_progress',n=i+1,seconds=time.monotonic()-tic,packets=len(rows))
 groups=makegroups(rows);comparisons={}
 for st,ms in cells.items():
  for m in ms:
   c=st+'__'+m;a=[r for r in rows if r['cell']==c];b=[r for r in rows if r['cell']==c+'_NULL'];comparisons[c]=cell_decision(a,b,m)if null else None
 out=dict(stage=stage,n=n,groups=groups,comparisons=comparisons,seconds=time.monotonic()-tic,prior_machine_seconds=prior_elapsed,source={st:dict(accepted=len(v),attempts=sum(r['attempts']for r in v),null_attempts=sum(r['null_attempts']for r in v),deep4plus=[statistics.mean(r['depth4plus'][b]for r in v)for b in range(5)],forecast={m:dict(S2=statistics.median(sum(r['forecast'][m][:4])for r in v),bins=[statistics.median(r['forecast'][m][b]for r in v)for b in range(5)])for m in MACHINES})for st,v in source_stats.items()})
 filename={'study':'CONFIRM_STUDY','untouched':'CONFIRM_UNTOUCHED'}.get(stage,stage.upper());write(D/(filename+'.json'),out);checkpoint(stage+'_complete',n=n,seconds=out['seconds'],packets=len(rows));return out

if __name__=='__main__':
 stage=sys.argv[1];verify_freeze();fc=read(D/'FORECAST.json');kept=fc['kept']or list(fc['best_per_law'].values());cells={st:MACHINES for st in kept}
 if stage=='pilot':
  out=run(stage,cells,128)
  powers={};nn=2048
  for c,v in out['comparisons'].items():
   p=power(2048,v['joint_floor']);need=2048
   while not power_ok(power(need,v['joint_floor'])):need+=256
   nn=max(nn,need);powers[c]=dict(at2048=p,required_n=need,at_required=power(need,v['joint_floor']),untouched1024=power(1024,v['joint_floor']))
  write(D/'POWER.json',dict(cells=powers,confirmation_n=nn,rule='exact binomial survival at ceil(n*floor), power>=.9 at1.5floor; false reach<=.05 at.5floor',seconds=0))
  out['forecast_comparison']={c:dict(measured_S2=g['median']['S2'],measured_bins=g['bins'],forecast=fc['settings'][c.rsplit('__',1)[0]]['machines'][c.rsplit('__',1)[1]])for c,g in out['groups'].items()if not c.endswith('_NULL')}
  out['eligible']=[c for c,v in out['comparisons'].items()if v['joint']>0 or fc['settings'][c.rsplit('__',1)[0]]['kept']];out['confirmation_timing_forecast_seconds']=sum(out['seconds']/128*nn for _ in [1]);write(D/'PILOT.json',out);checkpoint('stage3_complete',confirmation_n=nn)
 elif stage=='selection':
  eligible=read(D/'PILOT.json')['eligible'];cells={st:[m for m in MACHINES if st+'__'+m in eligible]for st in kept};cells={st:ms for st,ms in cells.items()if ms};out=run(stage,cells,512);chosen={}
  for law in sorted({BYID[st]['law']for st in cells}):
   for m in MACHINES:
    ss=[st for st in cells if BYID[st]['law']==law and m in cells[st]]
    if ss:chosen[law+'__'+m]=min(ss,key=lambda st:(-out['groups'][st+'__'+m]['events']['joint_map_late'],-out['groups'][st+'__'+m]['events']['LATE5'],st))
  out['selected']=chosen;write(D/'SELECTION.json',out);checkpoint('selection_choices_complete',selected=chosen)
 elif stage in ['study','untouched']:
  cells={}
  for c,st in read(D/'SELECTION.json')['selected'].items():cells.setdefault(st,[]).append(c.rsplit('__',1)[1])
  run(stage,cells,read(D/'POWER.json')['confirmation_n']if stage=='study'else 1024,untouched=stage=='untouched',real=stage=='study')
