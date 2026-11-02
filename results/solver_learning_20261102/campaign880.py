import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from study880 import *
from verdict880 import *
ARMS=['P','PI','PIN'];LADDER=[4,8,12,16,20,27]
def curve():
 clock('unlock_before');assert read(D/'PILOT_DECISION.json')['passed'];tic=time.monotonic()
 write(D/'CURVE_FREEZE.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),arms=ARMS,ladder=LADDER,cap_s=90,trials=[880600000+i for i in range(4)],unknown_seed='880777000+trial; seeded shuffle before any solver',stop='each arm first k below3/4; P only4/8',solver_pins=[filepin(D/(a+'.cpp')) for a in ARMS],protocol=filepin(D/'PROTOCOL.md')))
 plants=[make('curve'+str(i),880600000+i,i) for i in range(4)];write(D/'CURVE_INPUTS.json',dict(inputs=[filepin(G/'inputs'/(p['id']+'.json')) for p in plants],unknown_orders=[p['unknown_order'] for p in plants]))
 rows=[];unlocks={a:0 for a in ARMS};drops=[];incomplete=False
 for arm in ARMS:
  for k in (LADDER[:2] if arm=='P' else LADDER):
   elapsed=time.monotonic()-tic;left=14400-(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()
   if k in (20,16) and (elapsed+360>4200 or left<360):
    drops.append(dict(arm=arm,k=k,reason='measured stage/overall forecast; k20 first in omitted priority',elapsed_s=elapsed,left_s=left));continue
   if elapsed+360>4200 or left<360:
    incomplete=True;break
   items=[]
   for p in plants:
    clock('unlock_case_before',arm=arm,k=k,plant=p['id']);i=solve(p,arm,k,90);items.append(i);checkpoint('unlock_case',tag=i['tag'],status=i['z']['status'])
   rr=seal_grade(items,f'curve_{arm}_k{k}');rows+=rr;passed=sum(r['pass'] for r in rr)
   if passed>=3:unlocks[arm]=k
   write(D/'CURVE.json',dict(rows=rows,unlocks=unlocks,drops=drops,incomplete=incomplete));print('UNLOCK',arm,k,passed,unlocks[arm],flush=True)
   if passed<3:break
  if incomplete:break
 write(D/'CURVE.json',dict(rows=rows,unlocks=unlocks,drops=drops,incomplete=incomplete))
 # Detector equalities and excluded-book prefix language remain preferences.
 companion=[]
 for arm in ('PI','PIN'):
  if unlocks[arm]<12:continue
  from language880 import detector,model_for
  ks=[unlocks[arm]]
  if unlocks[arm]<27:ks.append(LADDER[LADDER.index(unlocks[arm])+1])
  for k in ks:
   items=[]
   for p in plants:
    if time.monotonic()-tic+90>4200:incomplete=True;break
    opts=dict(eq=detector(p['cipher'])['eq'],hard=False,model=model_for(p));items.append(solve(p,arm,k,90,tag=f'companion_{p["id"]}_{arm}_k{k}',extra=opts))
   if items:companion+=seal_grade(items,f'companion_{arm}_k{k}')
 write(D/'COMPANION.json',dict(rows=companion,trigger='arm UNLOCK>=12',report_only=True,incomplete=incomplete));checkpoint('unlock_complete',unlocks=unlocks,incomplete=incomplete)
def make_null(parent,kind):
 from language880 import detector
 p=copy.deepcopy(parent);p['id']+='_null'+kind;p['null']=kind;t=copy.deepcopy(read(G/'answers'/(parent['id']+'.json')));pt=t['source']['pt'];r=random.Random(p['solver_seed']+880009)
 if kind=='A':
  edges=[e for e in detector(parent['cipher'])['eq'] if pt[e[0]][e[1]]==pt[e[2]][e[3]] and e[3]>=4];assert edges
  b,s,c,u=sorted(edges)[-1];pt[c][u]=(pt[c][u]+1)%27;p['broken_equality']=[b,s,c,u]
 else:
  for b in pt:r.shuffle(b)
 p['cipher']=[PH.encrypt(t['key'],b) for b in pt];write(G/'inputs'/(p['id']+'.json'),p);write(G/'answers'/(p['id']+'.json'),t);return p
def rung():
 clock('rung_before');c=read(D/'CURVE.json');assert not c['incomplete'];arm=max(('PI','PIN'),key=lambda a:c['unlocks'][a]);tic=time.monotonic()
 write(D/'RUNG_FREEZE.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),arm=arm,k=27,cap_s=600,language=False,equalities=False,second=True,pilot_trials=[880700000+i for i in range(2)],fresh_trials=[880710000+i for i in range(4)],solver=filepin(D/(arm+'.cpp')),tie_break='PI before PIN',protocol=filepin(D/'PROTOCOL.md')))
 plants=[make('rungpilot'+str(i),880700000+i,i) for i in range(2)];items=[]
 for p in plants:
  clock('rung_pilot_case_before',arm=arm,plant=p['id']);i=solve(p,arm,27,600,extra=dict(second=True));items.append(i);checkpoint('rung_pilot_case',tag=i['tag'],status=i['z']['status'])
 rows=seal_grade(items,'rung_pilots');out=dict(arm=arm,pilots=sum(r['pass'] for r in rows),fresh=0,rows=rows,fresh_started=False,incomplete=False)
 write(D/'RUNG.json',out)
 if out['pilots']==2:
  # The45min stage may not fit six further worst-case600s cases. Overall time
  # limit and stage cap prevail; any unrun cases are explicitly time-censored.
  fresh=[make('rungfresh'+str(i),880710000+i,i) for i in range(4)];fresh+=[make_null(fresh[0],kind) for kind in ('A','B')];items=[]
  for p in fresh:
   if time.monotonic()-tic+600>2700:out['incomplete']=True;out['external_blocker']='45-minute rung stage cap';break
   clock('rung_fresh_case_before',plant=p['id']);items.append(solve(p,arm,27,600,extra=dict(second=True)));checkpoint('rung_fresh_case',tag=items[-1]['tag'])
  rr=seal_grade(items,'rung_fresh');out.update(fresh_started=True,fresh=sum(r['pass'] for r in rr),rows=rows+rr)
 write(D/'RUNG.json',out);checkpoint('rung_complete',pilots=out['pilots'],fresh=out['fresh'],incomplete=out['incomplete'])
if __name__=='__main__':globals()[sys.argv[1]]()
