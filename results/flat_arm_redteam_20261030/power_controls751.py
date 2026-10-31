from power751 import *
from controls751 import fixture_rows

def main():
 check=[]
 for w,l in [(0,0),(54,32),(62,32),(40,40),(10,45),(1,0)]:
  a=hold([1]*w+[0]*(1024-w),[0]*w+[1]*l+[0]*(1024-w-l));b=hold_fast(w,l,1024);assert abs(a-b)<1e-7;check.append([w,l,a,b])
 assert not necessary(6)['strict_p_lt_01_reachable'] and necessary(7)['strict_p_lt_01_reachable']
 z=whole_power(fixture_rows(n=128),1024,reps=8,seed=751099000);assert z['labels']=={'FLAT_REPLICATES':8}
 save('POWER_CONTROLS.json',dict(status='DONE',closed_score_checks=check,allocation6_7=True,whole_rule=z))
if __name__=='__main__':main()
