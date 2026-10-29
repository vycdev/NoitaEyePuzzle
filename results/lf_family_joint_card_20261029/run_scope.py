"""Descriptive full-suffix run check in addition to the frozen64-lag endpoint."""
from common import *
from collections import Counter,defaultdict
def main():
 clock('5 before full-suffix run scope check');result={}
 for stage in ['development','calibration','main']:
  groups=defaultdict(lambda:dict(packets=0,run13_packets=0,maximum_run=0,histogram=Counter()))
  for q in rows(GEN/(stage+'_packets.jsonl')):
   lengths=[]
   for i in range(9):
    for j in range(i):
     a,b=q['S'][i],q['S'][j];n=min(len(a),len(b));d=next((t for t in range(n) if a[t]!=b[t]),n);cur=0
     for t in range(d+1,n):
      if a[t]==b[t]:cur+=1
      elif cur:lengths.append(cur);cur=0
     if cur:lengths.append(cur)
   g=groups[q['id']];g['packets']+=1;g['run13_packets']+=any(x>=13 for x in lengths);g['maximum_run']=max(g['maximum_run'],max(lengths,default=0));g['histogram'].update(lengths)
  result[stage]={a:{**g,'histogram':dict(sorted(g['histogram'].items()))} for a,g in groups.items()}
 save('FULL_SUFFIX_RUN_AUDIT.json',dict(status='PASS',scope='Descriptive all remaining common-clock positions after first divergence, rather than only first64 postfork lags; no shift search, no changed primary endpoint.',stages=result));clock('5 full-suffix run scope checkpoint')
if __name__=='__main__':main()
