"""Apply the frozen doubled-inclusive-tail band rule to existing per-gap placements."""
from common735 import *

def run():
 data=load(P/'EYE_PLACEMENTS.json');out={}
 for key,values in data.items():
  z={}
  for mode in ('raw','removed','dedup'):
   gaps={}
   for gap,r in values[mode]['gaps4_9'].items():
    n=r['n'];lo=round(r['lower']*(n+1)-1);hi=round(r['upper']*(n+1)-1)
    assert abs(r['lower']-(lo+1)/(n+1))<1e-14 and abs(r['upper']-(hi+1)/(n+1))<1e-14
    p=min(1.,2*(1+min(lo,hi))/(n+1));assert abs(p-min(1.,2*min(r['lower'],r['upper'])))<1e-14
    gaps[gap]={'Eye':r['Eye'],'n':n,'lower_inclusive':lo,'upper_inclusive':hi,'two_sided':p,'OUT':n>=1024 and p<=.002}
   z[mode]={'gaps4_9':gaps,'Omega_2_12':values[mode]['Omega_2_12']}
  out[key]=z
 save_partitioned('EYE_ADJUSTED_BANDS.json',out)
 save('GAP_BAND_CONSUMER.json',{'status':'PASS','source':'EYE_PLACEMENTS.json inclusive ranks, independently rebuilt from aggregate receipts','same_rule':'min(1,2*(1+min(inclusive counts))/(n+1));OUT iff n>=1024,p<=.002','integer_numerators_recovered_and_verified':True,'statistics_fixed_by_task_before_Eye':True,'overall_control_order_verdict':'FAILED_CONTROL; descriptive only','raw_reads':0,'raw_hashes':0})
if __name__=='__main__':run()
