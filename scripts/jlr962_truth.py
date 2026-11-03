from jlr962_run import *

def main():
 clock('truth_controls_before');jobs=[]
 for arm in ['K','L','A','KL']:
  for name in ['plant0','plant1']:
   p=supplied(name,arm);t=read(G/'answers'/f'{name}.json');p['truth_control']=dict(key=t['key'],plaintext=t['source']['pt']);jobs.append(('truth_'+arm+'_'+name,p,60))
 rows=[]
 # One solver worker: calibration is using the other permitted slot.
 for job in jobs:
  row=call(*job);charge(row['tag'],row['seconds']);rows.append(row);write(D/'TRUTH_CONTROLS_PROGRESS.json',dict(rows=rows));print(canon(row),flush=True)
 assert all(r['status']=='SAT'for r in rows),'FAILED_CONTROL true key lost or unverified'
 write(D/'TRUTH_CONTROLS.json',dict(passed=True,rows=rows));clock('truth_controls_complete')
if __name__=='__main__':main()
