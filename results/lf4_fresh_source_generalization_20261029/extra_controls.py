import json,random,copy,time,subprocess,os
from pathlib import Path
import run,pipeline,counts,detector_audit,block_null
O=Path(__file__).resolve().parent;G=O/'generated'
def fixture(bits,trial):
 r=random.Random(trial);L=run.LENGTHS;a=[]
 for k in range(L[0]):
  v=r.randrange(83)
  while a and v==a[-1]:v=r.randrange(83)
  a.append(v)
 b=a[:24]
 for k in range(24,L[1]):
  match=k<len(a) and bits(k)
  if match:v=a[k]
  else:
   v=(a[k]+3)%83 if k<len(a) else 3
   while v==b[-1] or (k<len(a) and (v==a[k] or (k+1<len(a) and v==a[k+1]))):v=(v+1)%83
  assert v!=b[-1];b.append(v)
 S=[a,b]
 for index,n in enumerate(L[2:]):
  z=[]
  while len(z)<n:
   v=r.randrange(83)
   if (not z and v==a[0]) or (z and v==z[-1]):continue
   z.append(v)
  S.append(z)
 return S
def group(S1,S2,trial):return {'trial':trial,'language':'en','family':'contiguous','book':1400,'arms':{'LF4':{'S':S1},'K0':{'S':S2}}}
def main():
 run.clock('extended_barrier_start');r={}
 exact=fixture(lambda k:28<=k<32 or 36<=k<49,341000010);broken=copy.deepcopy(exact);broken[1][40]=(broken[1][40]+2)%83
 assert counts.check(exact)['templates']==1 and counts.check(broken)['templates']==0
 zero=fixture(lambda k:False,341000011);inf=fixture(lambda k:k in (25,29),341000012)
 assert counts.check(zero)['E8'] is None and counts.check(inf)['marginals155'][3]=='+inf'
 clipped=fixture(lambda k:80<=k<98,341000013);assert run.fullrun(clipped)>=1 and counts.check(clipped)['run13']==0
 # Instrument plant moves a return from early to late; retains full body lengths.
 early=fixture(lambda k:k in (25,29),341000014);late=fixture(lambda k:k in (29,40),341000014);assert counts.check(late)['E8'][0]*counts.check(early)['E8'][1]<counts.check(early)['E8'][0]*counts.check(late)['E8'][1]
 gs=[group(exact,broken,341000010),group(zero,inf,341000011),group(clipped,clipped,341000013),group(late,early,341000014)];p=G/'extended_fixtures.jsonl';pipeline.create(gs,p,False);expected=[(g['trial'],a,False) for g in gs for a in run.ARMS];rows=pipeline.validate(p,expected);sel=lambda t,a:next(v for v in rows if v['trial']==t and v['arm']==a)
 assert sel(341000010,'LF4')['metrics']['returns']['templates']==1 and sel(341000010,'K0')['metrics']['returns']['templates']==0
 assert sel(341000011,'LF4')['metrics']['returns']['E8'] is None and sel(341000011,'K0')['metrics']['returns']['marginals155'][3]=='+inf'
 assert run.fullrun(sel(341000013,'LF4')['S'])>=1
 assert pipeline.signs([sel(341000014,a) for a in run.ARMS])['decreases']==1
 # Full original packet is replayed from seed; altered history/update and wrong seed must differ.
 env={**os.environ,'NOITA_DATA_ROOT':str(run.R),'UV_THREADPOOL_SIZE':'1'}
 x=json.loads(subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(O/'factory.cjs'),'contiguous','341000000','0'],check=True,capture_output=True,env=env).stdout);k=x['key8'];pt=x['pt'];good=[run.gather(k,s,'LF4')[0] for s in pt];wronghistory=[run.gather(k,s,'K0')[0] for s in pt];altered=copy.deepcopy(k);altered['actions'][0]=list(reversed(altered['actions'][0]));wrongupdate=[run.gather(altered,s,'LF4')[0] for s in pt];assert good!=wronghistory and good!=wrongupdate
 original=run.packet('contiguous',341000000,'en',0);assert original['arms']['LF4']['S']==good and original!=run.packet('contiguous',341000002,'en',0)
 r.update({'full_nine_body_disk_fixtures':{'exact_and_broken_mask':True,'zero_return':True,'infinite_ratio':True,'late_shift':True,'clipped_full_suffix_run':True},'reader_history_and_action_changes_rejected_by_seed_replay':True,'wrong_full_seed_rejected':True})
 (O/'EXTRA_CONTROLS.json').write_text(json.dumps(r,indent=2)+'\n');run.clock('extended_barrier_checkpoint');print(json.dumps(r),flush=True)
if __name__=='__main__':main()
