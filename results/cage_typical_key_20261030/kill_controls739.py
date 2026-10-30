from controls739 import *

def run():
 clock('stage2_actual_kills_before');base=primitive('CANDIDATE',ARMS[0],c=256,n=256);arm=[r for r in base if r['id']==ARMS[0]];K=[copy.deepcopy(r) for r in arm];cases=[]
 for case in ('NONE','NO_DOUBLE_KILL','GAP_KILL','MAP_KILL','BAND_KILL','FLOOR_KILL'):
  ps=[copy.deepcopy(r) for r in arm]
  for i,p in enumerate(ps):
   if case=='NO_DOUBLE_KILL':p['doubles']=int(i==0)
   if case=='GAP_KILL':p['gap_counts']=[20 if g%2==0 else 0 for g in range(2,13)]
   if case=='MAP_KILL':
    j=p['J']-11;m=p['M'];p['primitive_components']=[2]*(j-1)+[j+m-2*(j-1)]
   if case=='BAND_KILL':p['lag_counts']=[0]*64;p['lag_counts'][8]=36;p['lag_counts'][9]=8
   if case=='FLOOR_KILL' and i>=49:p['primitive_floors']['passages']=17
  v=[adapt(p) for p in ps];[coherent(r) for r in v];z=kill_arm(v,K);assert z['kill']==(None if case=='NONE' else case),(case,z);cases.append(dict(case=case,observed=z))
 save('ACTUAL_KILL_CONTROLS.json',dict(status='PASS',cases=cases,actual_consumer='analysis739.kill_arm shared by run739.pilot',faulty_consumer_receipt='CONTROLS.json'))
 c=load(D/'CONTROL_CHECKLIST.json');c['actual_kills']='ACTUAL_KILL_CONTROLS.json';c['exhaustive_boundaries']='EXHAUSTIVE_BOUNDARIES.json';save('CONTROL_CHECKLIST.json',c);seal('PRE_BLOCK_SEAL.json');clock('stage2_actual_kills_checkpoint')
if __name__=='__main__':run()
