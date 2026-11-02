from common884 import *
from machine884 import basekey,schedule,maps,decode
from concurrent.futures import ThreadPoolExecutor
PH=relocated('physical_b884',ROOT/'results/arc_solver_ladder_20261102/physical867.py')
import common884 as cm
sys.modules['common880']=cm
SOURCE=relocated('gibbs_b884',ROOT/'results/solver_learning_20261102/source880.py')
BOOKS=read(SOURCE.BOOKFILE)
def plant(ident,trial,index,kind):
 if kind=='GIBBS':s=SOURCE.draw(trial,index);pt=s['pt'];book=s['book'];lang=s['language'];info={k:v for k,v in s.items()if k!='pt'}
 elif kind=='PLAIN':
  lang='en'if index%2==0 else'fi';bs=[b for b in BOOKS if b['language']==lang];b=bs[(index//2)%len(bs)];book=b['book'];text=b['text'].lower().translate(str.maketrans({'ä':'a','å':'a','ö':'o'}));rng=random.Random(trial+884923);cut=rng.randrange(len(text)-1027);flat=['abcdefghijklmnopqrstuvwxyz '.index(c)for c in text[cut:cut+1027]];pt=[flat[o:o+n]for o,n in zip(OFF,L)];info=dict(cut=cut,literal=True)
 else:raise ValueError(kind)
 k=schedule('REF',basekey(884900000000+trial),trial+884915);PH.legal(k);ct=[PH.encrypt(k,b)for b in pt];assert decode(ct,k)==pt
 order=list(range(83));random.Random(884777000+trial).shuffle(order)
 ans=dict(id=ident,trial=trial,index=index,kind=kind,language=lang,book=book,pt=pt,key=k,cipher=ct,unknown_order=order,source=info)
 write(G/'b_plants'/(ident+'.json'),ans);return ans
def packet(a,Lunknown,ident=None,actionkey=None):
 k=a['key'];unknown=a['unknown_order'][:Lunknown];D0=[-1 if c in unknown else c for c in k['D']];rows=(actionkey or k)['swaps']
 p=dict(id=ident or a['id']+'_L'+str(Lunknown),plant_id=a['id'],N=k['N'],A=k['A'],read=k['read'],partial_D=D0,swaps=rows,cipher=a['cipher'],unknown_labels=unknown,L=Lunknown,kind=a['kind'],language=a['language'],book=a['book'],expected_lengths=list(map(len,a['cipher'])),ordered_bank_hash=digest(k['read']),actions_hash=digest(rows),null=False)
 write(G/'b_inputs'/(p['id']+'.json'),p);return p
def validate(p):
 assert list(map(len,p['cipher']))==p['expected_lengths'],'truncated body'
 assert len(p['unknown_labels'])==p['L'],'wrong unknown set size'
 known=[v for v in p['partial_D']if v>=0]
 assert not set(known)&set(p['unknown_labels']),'supplied label leaked into unknown set'
 assert len(known)==p['N']-p['L']and len(known)==len(set(known)),'wrong supplied labels'
 assert digest(p['read'])==p['ordered_bank_hash'],'swapped origin'
 assert digest(p['swaps'])==p['actions_hash'],'wrong action table hash'
 key=dict(N=p['N'],A=p['A'],D=list(range(p['N'])),read=p['read'],X=sorted(p['read'])[:min(14,p['A'])],Y=[x for x in range(p['N'])if x not in p['read']][:min(13,p['N']-p['A'])],swaps=p['swaps'])
 PH.legal(key)
def solve(p,cap=300,enumerate_all=False):
 validate(p);assert elapsed()+cap<14400,'global time limit prevents case'
 n=p['N'];a=p['A'];key=dict(N=n,swaps=p['swaps']);T=sum(maps(key),[])
 path=G/'b_outputs'/p['id'];path.parent.mkdir(exist_ok=True)
 txt=[f'{n} {a} {len(p["cipher"])} {cap} {int(enumerate_all)}',' '.join(map(str,p['read'])),' '.join(map(str,p['partial_D'])),' '.join(map(str,T))]
 txt += [str(len(b))+' '+' '.join(map(str,b))for b in p['cipher']]
 path.with_suffix('.txt').write_text('\n'.join(txt)+'\n');tic=time.monotonic();rc=subprocess.run([str(G/'LU'),str(path.with_suffix('.txt')),str(path.with_suffix('.json'))],capture_output=True,text=True,timeout=cap+20)
 if rc.returncode:raise RuntimeError((p['id'],rc.returncode,rc.stderr))
 z=read(path.with_suffix('.json'));z['launch_seconds']=time.monotonic()-tic;return z
def recovered(p,z):
 return dict(N=p['N'],A=p['A'],D=z['D'],read=p['read'],X=sorted(p['read'])[:min(14,p['A'])],Y=[x for x in range(p['N'])if x not in p['read']][:min(13,p['N']-p['A'])],swaps=p['swaps'])
def grade(p,z,a):
 validate(p);assert not z.get('decoder_reads_encoder_state',False),'decoder reading encoder state';assert not z.get('skip_reencryption',False),'witness graded without reencryption'
 complete=z['status']=='SAT';pt=z['plaintext'];correct=sum(x==y for b,c in zip(pt,a['pt'])for x,y in zip(b,c));reencrypt=False
 if complete:
  k=recovered(p,z);PH.legal(k);assert decode(p['cipher'],k)==pt,'independent decoder mismatch'
  assert sorted(k['D'])==list(range(p['N']))
  for i,v in enumerate(p['partial_D']):assert v<0 or k['D'][i]==v,'supplied label changed'
  reencrypt=[PH.encrypt(k,b)for b in pt]==p['cipher'];assert reencrypt,'false witness under wrong actions'
 row={f:z[f]for f in ('status','nodes','seconds','deepest','decision_depth','witnesses','cuts','path_passes','conflicts','branches')}
 cap=float((G/'b_outputs'/(p['id']+'.txt')).read_text().splitlines()[0].split()[3]);within=z['seconds']<=cap
 row.update(id=p['id'],plant_id=p['plant_id'],L=p['L'],kind=p['kind'],language=p['language'],book=p['book'],correct=correct,total=sum(map(len,p['cipher'])),reencrypt=reencrypt,complete=complete,cap_seconds=cap,within_budget=within,pass_case=complete and reencrypt and correct>=.98*sum(map(len,p['cipher'])) and within,prefix_lengths=list(map(len,pt)),input_pin=pin(G/'b_inputs'/(p['id']+'.json')),output_pin=pin(G/'b_outputs'/(p['id']+'.json')))
 return row
def decide(unlocks,controls=True,complete=True):
 if not controls:return'FAILED_CONTROL'
 if not complete:return'INCOMPLETE'
 if all(v==83 for v in unlocks.values()):return'LABELS_OPEN'
 if all(v>=32 for v in unlocks.values()):return'LABELS_PARTIAL'
 return'LABELS_WALL'
def finalize(cases,unlocks=None,complete=True):
 rows=[];error=None
 try:
  for p,z,a in cases:rows.append(grade(p,z,a))
 except(AssertionError,ValueError,KeyError)as e:error=str(e)
 if unlocks is None:unlocks={k:0 for k in ('GIBBS','PLAIN')}
 return dict(rows=rows,error=error,unlocks=unlocks,label=decide(unlocks,controls=error is None,complete=complete))
def run_case(job):
 p,a,cap=job;z=solve(p,cap);write(G/'b_outputs'/(p['id']+'.sealed.json'),dict(output=pin(G/'b_outputs'/(p['id']+'.json')),before_grade=True));return p,z,a
def curve():
 assert read(D/'B_CONTROLS.json')['passed']and read(D/'B_TINY.json')['passed']
 clock('b_curve_before',stage_limit_s=4200);tic=time.monotonic();plants={kind:[plant('curve_'+kind+str(j),884500000+(0 if kind=='GIBBS'else 100)+j,j,kind)for j in range(4)]for kind in ('GIBBS','PLAIN')}
 unlocks=dict(GIBBS=0,PLAIN=0);stopped=set();rows=[];complete=True
 for ell in (4,8,16,32,48,64,83):
  jobs=[]
  for kind in ('GIBBS','PLAIN'):
   if kind not in stopped:
    for a in plants[kind]:jobs.append((packet(a,ell),a,300))
  if not jobs:break
  if time.monotonic()-tic+300*math.ceil(len(jobs)/2)>4200:complete=False;break
  clock('b_curve_level_before',L=ell,cases=len(jobs))
  with ThreadPoolExecutor(max_workers=2)as pool:items=list(pool.map(run_case,jobs))
  for p,z,a in items:rows.append(grade(p,z,a))
  for kind in ('GIBBS','PLAIN'):
   if kind in stopped:continue
   rr=[r for r in rows if r['kind']==kind and r['L']==ell];n=sum(r['pass_case']for r in rr)
   if n>=3:unlocks[kind]=ell
   else:stopped.add(kind)
  write(D/'B_CURVE.json',dict(rows=rows,unlocks=unlocks,stopped=sorted(stopped),complete=complete));checkpoint('b_curve_L'+str(ell)+'_complete',unlocks=unlocks,seconds=time.monotonic()-tic)
 z=dict(rows=rows,unlocks=unlocks,complete=complete,label=decide(unlocks,complete=complete),first_fail={k:min((r['L']for r in rows if r['kind']==k and r['L']>unlocks[k]),default=None)for k in unlocks})
 write(D/'B_CURVE.json',z);checkpoint('b_curve_complete',unlocks=unlocks,label=z['label'],seconds=time.monotonic()-tic)
def wrong_tables():
 clock('b_wrong_before',stage_limit_s=1800);tic=time.monotonic();jobs=[];meta={}
 for j in range(4):
  a=plant('wrong'+str(j),884600000+j,j,'GIBBS'if j<2 else'PLAIN')
  for w in range(16):
   arm='CONJ'if w<8 else'SEED';seed=884610000+100*j+w;k=schedule(arm,a['key'],seed);companion_hash=digest(k['swaps'])
   if arm=='SEED':
    true_parameter=k['parameter'];k=schedule('SEED',a['key'],seed,true_parameter^1)
   else:
    true_parameter=k['parameter'];base=copy.deepcopy(true_parameter);base[0][0],base[1][0]=base[1][0],base[0][0];k=schedule('CONJ',a['key'],seed,base)
   assert k['swaps']!=a['key']['swaps']and digest(k['swaps'])!=companion_hash;p=packet(a,83,'wrong'+str(j)+'_'+str(w),k);p['null']=True;write(G/'b_inputs'/(p['id']+'.json'),p)
   meta[p['id']]=dict(arm=arm,sampler_seed=seed,wrong_parameter=k['parameter'],companion_parameter=true_parameter,companion_hash=companion_hash,wrong_table_hash=digest(k['swaps']),true_table_hash=digest(a['key']['swaps']),truth_sampler='REF; candidate companions are not planted keys')
   jobs.append((p,a,30))
 rows=[]
 with ThreadPoolExecutor(max_workers=2)as pool:
  for p,z,a in pool.map(run_case,jobs):
   r=grade(p,z,a);r.update(meta[p['id']]);rows.append(r);write(D/'B_WRONG_TABLES.json',dict(rows=rows,complete=False));print('WRONG',len(rows),r['status'],r['nodes'],r['seconds'],flush=True)
 import numpy as np
 times=[r['seconds']for r in rows];nodes=[r['nodes']for r in rows];med=float(np.median(times));p90=float(np.quantile(times,.9));censored=sum(r['status']=='UNKNOWN'for r in rows)
 z=dict(rows=rows,complete=True,refuted=sum(r['status']=='UNSAT'for r in rows),censored=censored,sat=sum(r['status']=='SAT'for r in rows),n=len(rows),median_seconds=med,p90_seconds=p90,median_nodes=float(np.median(nodes)),p90_nodes=float(np.quantile(nodes,.9)),loop_estimates={str(n):dict(sequential_seconds=med*n,sequential_days=med*n/86400,two_workers_days=med*n/172800,censoring='capped cost only; total refutation cost is at least this if any cap survives',about_week_or_less=med*n/172800<=7)for n in (2**32,2**14)})
 write(D/'B_WRONG_TABLES.json',z);checkpoint('b_wrong_complete',refuted=z['refuted'],censored=censored,seconds=time.monotonic()-tic)
if __name__=='__main__':
 if sys.argv[1]=='curve':curve()
 elif sys.argv[1]=='wrong':wrong_tables()
