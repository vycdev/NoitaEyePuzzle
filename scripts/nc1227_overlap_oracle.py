"""Independent exhaustive minimum checks with shared physical target costs."""
from nc1227_oracle import brute
from nc1227_engine import *
def main():
 clock('overlap_small_oracle',True);rng=random.Random(3122900100);rows=[]
 for i in range(12):
  kind,lens=[('C83',[5]),('D83',[5]),('C41_42',[2,3]),('C27_28_28',[1,2,2]),('MULTIPLY',[1,4])][i%5]
  obs=[[(rng.randrange(5),rng.randrange(5),(0,t))for t in range(3)]for w in range(2)];pool={(0,t)for t in range(3)};expected,V=brute(obs,kind,lens,5);m,x,p,v,split=cpmodel(obs,kind,pool,alphabet=5,lens_override=lens);m.minimize(sum(v.values()));s=cp_model.CpSolver();s.parameters.num_search_workers=1;s.parameters.max_time_in_seconds=5;status=s.solve(m);assert status==cp_model.OPTIMAL and int(round(s.objective_value))==expected
  key=extract(s,x,p,split,kind,5,lens);vv={c for c,z in v.items()if s.value(z)};assert witness(obs,key,vv);rows.append(dict(case=i,kind=kind,minimum=expected,distinct_target_costs=3,window_equations=6))
 dump('OVERLAP_ORACLE1227',dict(status='PASS',cases=12,code=pin(Path(__file__)),rows=rows,method='Every small naming and every transport pair, with a cost variable shared between two windows.'))
 print('overlap oracle 12/12 PASS',flush=True)
if __name__=='__main__':main()
