"""Pre-Eye exact uniform-alphabet safeguard for a zero-coincidence packet."""
from cb1183_column import design
from cb1183_common import *
def main():
 cc,neq,ep,forced=design();shape=[]
 for t in range(49):
  roots={cc[b][t]for b in range(9)};e=sum(a in roots and b in roots for a,b in neq);assert e in (0,1,3)
  c=0 if e==0 else 2 if e==1 else 3;shape.append((len(roots),c))
 def logp(q):return sum(math.log1p(-j/q)for m,c in shape for j in range(c,m))
 qmin=next(q for q in range(max(m for m,c in shape),100001)if logp(q)>=math.log(.025))
 write(R/'UNIFORM_ZERO_AUX1183.json',dict(K=0,minimum_uniform_alphabet95=qmin,probability_zero=math.exp(logp(qmin)),previous_probability=math.exp(logp(qmin-1)),assumptions='Independent uniform letter draws by public equality class at each clock, conditioned on each public forced-different clique. This is exactly the uniform control source law. K0 requires all remaining public classes distinct.',proof='At a clock with m classes and a forced-different clique of size c (0,2,3), Pr(K_clock=0)=(q)_m/((q)_c*q^(m-c)); multiply all49 clocks. The expression increases in q. The smallest q with Pr(K<=0)>=.025 is the central95% lower confidence limit; the upper limit is unbounded.',shape=shape,use='Only if Eye K is zero, when a percentile cluster bootstrap is degenerate. Otherwise retain the predeclared bootstrap-derived effective alphabet interval. K statistic, bands and verdict unchanged.',computed_before_eye=True))
if __name__=='__main__':main()
