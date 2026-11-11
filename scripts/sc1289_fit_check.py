"""Finite arithmetic checks for the long-job scheduling gate's regressions."""
from sc1289_fit import *

def main():
 checks=[]
 for kind,b0,b1 in [('exponential',-2.,.4),('polynomial',-5.,3.)]:
  x=lambda d:float(d) if kind=='exponential' else math.log(d)
  rows=[dict(depth=d,seconds=math.exp(b0+b1*x(d)),complete=True) for d in range(12,20)]
  got=model_fit(rows,kind);assert abs(got['intercept']-b0)<1e-5;assert abs(got['slope_or_power']-b1)<1e-5;assert got['log_rmse']<1e-7
  checks.append(dict(kind=kind,exact_parameters=True))
 rows=[dict(depth=d,seconds=.1,complete=True) for d in range(12,18)]+[dict(depth=18,seconds=800,complete=False)]
 for kind in ('exponential','polynomial'):
  got=model_fit(rows,kind);assert got['censored_lower_bounds'][0]['predicted_seconds']>=799.99
  checks.append(dict(kind=kind,censored_point_not_treated_as_completion=True))
 assert not model_fit(rows[:2],'exponential')['estimable']
 dump('FIT_CHECK',dict(status='PASS',checks=checks,insufficient_points_cannot_pass=True));print('FIT CHECK PASS')
if __name__=='__main__':main()
