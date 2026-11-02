print('869_BOUNDS_ENTRY',flush=True)
import sys,faulthandler;faulthandler.enable()
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common869 import *
from kernel869 import probability
from codec869 import make_key
from ortools.sat.python import cp_model
clock('stage2_bounds_before');binary=[]
for x in itertools.product([0,1],repeat=4):
 if any(a*b for a,b in zip(x,x[1:])):continue
 union=int(any(x));value=sum(x)-x[0]*x[2]-x[1]*x[3]-x[0]*x[3];assert value==union;binary.append(dict(x=x,union=union,value=value))
# Separate direct enumeration of all independent cyclic subsets at each requested prime.
enum=[]
for N in [11,19,23]:
 count=0;worst3=worst4=1e9
 def visit(b,at):
  global count,worst3,worst4
  if at>=N:
   if 0 in b and N-1 in b:return
   X=set(b);A=len(b);h={g:sum((p+g)%N in X for p in X)for g in [2,3,4]};a=2*h[2]+h[3]-(4*A-N);c=N-3*A+2*h[2]-h[4];assert a>=0 and c>=0;(None)
   count+=1;worst3=min(worst3,a);worst4=min(worst4,c);return
  visit(b,at+1)
  if not b or b[-1]!=at-1:visit(b+[at],at+1)
 visit([],0);enum.append(dict(N=N,independent_subsets=count,min_gap23_slack=worst3,min_gap24_slack=worst4))
cp=[];trade=[]
for A in [27,30]:
 c2max=math.floor(8*A*A/1009);c3max=math.floor(15*A*A/1000);need=4*A-83
 m=cp_model.CpModel();h2=m.new_int_var(0,c2max,'h2');h3=m.new_int_var(0,c3max,'h3');m.add(2*h2+h3>=need);s=cp_model.CpSolver();s.parameters.num_search_workers=1;status=s.solve(m);assert status==cp_model.INFEASIBLE
 cap2=8*A*A/1009;necessary_g3=(need-2*cap2)*1000/(A*A);cap4=(83-3*A+2*cap2)*991/(A*A)
 cp.append(dict(A=A,integer_no_swap_status=s.status_name(status),integer_lhs_max=2*c2max+c3max,required_lhs=need,all_support_fifo_at_least3_gap3_lower_when_gap2_at_most8=necessary_g3,all_support_fifo_at_least4_gap4_upper_when_gap2_at_most8=cap4))
 for g4 in range(0,41):trade.append(dict(A=A,gap4_level=g4,iid_fifo_at_least4_gap2_lower=max(0,(g4*A*A/991-(83-3*A))/2)*1009/(A*A),qualification='Universal lower bound, not a proved attainable frontier.'))
checks=[]
for i in range(64):
 A=27 if i%2==0 else 30;k=make_key(seed('bound-key',i),A);k['d']=4;p=probability(k);h2=p[1]*A*A;h3=p[2]*A*A;h4=p[3]*A*A;assert 2*h2+h3>=4*A-83-1e-10 and h4<=83-3*A+2*h2+1e-10;checks.append(dict(A=A,gap23_slack=2*h2+h3-(4*A-83),gap24_slack=83-3*A+2*h2-h4))
write(D/'EXACT_BOUNDS.json',dict(status='PASS',binary_truth_table=binary,exhaustive_cyclic_checks=enum,markov_checks=checks,cp=cp,tradeoff_lower_bounds=trade,proof23='Under the uniform stationary position law, the binary process 1{position in X} has marginal A/N and no adjacent ones. In a four-clock window there are at most two ones, so inclusion-exclusion is exact: Pr(any X)=4A/N-2h2/N-h3/N<=1. Thus 2h2+h3>=4A-N. FIFO depth>=3 makes the iid cipher return probabilities exactly hg/A^2 for g=2,3, regardless of reader rotation multiplier or lawful within-side swap support.',proof24='For any stationary no-adjacent binary process, let w_j be the rate of successive visits separated by j clocks. Then h2/N=w2; h4/N=w4+w22; w22<=w2; and sum(j*w_j)<=1, so w4<=1-3A/N+w2. Hence h4<=N-3A+2h2. FIFO depth>=4 supplies the iid return interpretation. Cyclic subsets and independent random Markov kernels separately recheck it.',scope='Proves no stationary iid region setting at A27 or A30 for every independent bank, every within-side swap support, every nonzero cycle step and every FIFO depth>=3. It does not prove impossibility at depths0,1,2 or under SB3L language correlations. Therefore it does not authorize the global NO_LAWFUL_BANK label.'))
checkpoint('stage2_bounds_complete',status='PASS')
