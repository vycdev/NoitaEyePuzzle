"""Predeclared descriptive curve fits; capped layers constrain lower bounds."""
from sc1289_common import *
import numpy as np
from scipy.optimize import minimize, LinearConstraint

def model_fit(rows,kind):
 good=[r for r in rows if r['complete'] and r['seconds']>0]
 censored=[r for r in rows if not r['complete'] and r['seconds']>0]
 if len(good)<3:return dict(estimable=False,reason='Fewer than three completed target layers; no supported extrapolation',completed=len(good),censored=len(censored))
 x=lambda d:float(d) if kind=='exponential' else math.log(d)
 A=np.array([[1,x(r['depth'])] for r in good]);y=np.log([r['seconds'] for r in good]);C=np.array([[1,x(r['depth'])] for r in censored]);cy=np.log([r['seconds'] for r in censored])
 b=np.linalg.lstsq(A,y,rcond=None)[0];b[1]=max(0,b[1])
 constraints=[LinearConstraint(C,cy,np.inf)] if censored else []
 fit=minimize(lambda z:float(np.sum((A@z-y)**2)),b,jac=lambda z:2*A.T@(A@z-y),bounds=[(None,None),(0,None)],constraints=constraints,method='SLSQP',options=dict(maxiter=1000,ftol=1e-10))
 assert fit.success,(kind,fit.message)
 b=fit.x;res=A@b-y;rmse=float(np.sqrt(np.mean(res**2)));raw=float(np.sqrt(np.mean((np.exp(A@b)-np.exp(y))**2)))
 # A right-censored final layer is still unfinished, so include its full
 # predicted time plus all later unit depths. Full goal is depth136.
 lastdone=max(r['depth'] for r in good);depths=list(range(lastdone+1,137));logs=np.array([b[0]+b[1]*x(d) for d in depths]);peak=float(max(logs,default=-1000));logtotal=peak+math.log(float(np.exp(logs-peak).sum())) if depths else -1000
 hours=math.exp(logtotal-math.log(3600)) if logtotal<700 else None
 pessimistic=math.exp(logtotal+2*rmse-math.log(3600)) if logtotal+2*rmse<700 else None
 weights=np.array([137-d for d in depths]);weighted=peak+math.log(float((np.exp(logs-peak)*weights).sum())) if depths else -1000
 prefix=min((r.get('prefix_replay_seconds') or 0 for r in good),default=0);known=max(1e-100,len(depths)*(prefix+sum(r['seconds'] for r in good)))
 replay_log=float(np.logaddexp(weighted,math.log(known)));replay_hours=math.exp(replay_log-math.log(3600)) if replay_log<700 else None
 replay_pess=math.exp(replay_log+2*rmse-math.log(3600)) if replay_log+2*rmse<700 else None
 return dict(estimable=True,intercept=float(b[0]),slope_or_power=float(b[1]),log_rmse=rmse,seconds_rmse=raw,residuals=[dict(depth=r['depth'],observed_seconds=r['seconds'],predicted_seconds=float(math.exp(b[0]+b[1]*x(r['depth']))),log_residual=float(rr)) for r,rr in zip(good,res)],censored_lower_bounds=[dict(depth=r['depth'],seconds=r['seconds'],predicted_seconds=float(math.exp(b[0]+b[1]*x(r['depth'])))) for r in censored],remaining_from_depth=lastdone+1,total_to_depth=136,remaining_hours=hours,remaining_log10_hours=float((logtotal-math.log(3600))/math.log(10)),replay_remaining_hours=replay_hours,pessimistic_with_replay_hours=replay_pess,pessimistic_with_replay_log10_hours=float((replay_log+2*rmse-math.log(3600))/math.log(10)),pessimistic_hours=pessimistic,pessimistic_log10_hours=float((logtotal+2*rmse-math.log(3600))/math.log(10)),scope='Descriptive extrapolation of unit-layer cost, conditional on fitted form continuing; not a confidence interval or complexity proof')

def main():
 clock('fit_begin');cases={}
 for name in ('FI83','FI62','FIunknown','EN62','K8unknown','FI83identity'):
  rows=read(R/('CURVE_'+name+'.json'))['rows'];models={k:model_fit(rows,k) for k in ('exponential','polynomial')};ok=[m for m in models.values() if m['estimable']]
  if len(ok)==2:
   optimistic=min(m['remaining_log10_hours'] for m in ok);pessimistic=max(m['pessimistic_with_replay_log10_hours'] for m in ok)
  else:optimistic=None;pessimistic=None
  # Quadratic log-time curvature is a diagnostic only. With too few points or
  # censored endpoints, absence of positive curvature is unestablished.
  g=[r for r in rows if r['complete'] and r['seconds']>0];curvature=None;superexp=None
  if len(g)>=5:
   d=np.array([r['depth'] for r in g],dtype=float);v=np.log([r['seconds'] for r in g]);d=d-d.mean();quadratic=np.polyfit(d,v,2);curvature=float(quadratic[0]);signal=abs(curvature)*float(d.max()-d.min())**2;noise=min((m['log_rmse'] for m in ok),default=0);superexp=bool(curvature>0 and signal>2*noise)
  cases[name]=dict(models=models,optimistic_log10_hours=optimistic,pessimistic_log10_hours=pessimistic,quadratic_log_curvature=curvature,superexponential_diagnostic=superexp,completed_layers=len(g),last_complete_depth=max((r['depth'] for r in g),default=0),stalled_depth=next((r['depth'] for r in rows if not r['complete']),None))
 # A requested depth12 is not an observed stall if replay stopped earlier.
 for name,c in cases.items():
  failed=next((r for r in read(R/('CURVE_'+name+'.json'))['rows'] if not r['complete']),None)
  if failed:
   ls=read(G/'outputs'/(failed['tag']+'.json.layers.json'))['layers']
   actual=ls[-1]['depth'] if ls else None;c['unreached_target_depth']=failed['depth'] if actual!=failed['depth'] else None;c['stalled_depth']=actual
 candidates={}
 for name in ('FI83','FI83identity'):
  fi=cases[name]
  raw=fi['pessimistic_log10_hours'] is not None and (fi['pessimistic_log10_hours']<=math.log10(36) or (fi['optimistic_log10_hours']<=math.log10(12) and fi['superexponential_diagnostic'] is False))
  attempted=False
  for ip in (G/'inputs').glob('*.json'):
   packet=read(ip)
   if packet.get('curve_case') not in (name,name+'extension'):continue
   lp=G/'outputs'/(ip.name+'.layers.json')
   if lp.exists() and any(z['depth']>=20 for z in read(lp)['layers']):attempted=True
  certificate=read(R/('CURVE_'+name+'.json'))['certificate']
  candidates[name]=dict(raw_numerical_gate=raw,unit_depth20_attempted=attempted,observed_certificate=certificate,passes=bool(certificate or (raw and attempted)))
 passing=[n for n,z in candidates.items() if z['passes']]
 selected=min(passing,key=lambda n:cases[n]['pessimistic_log10_hours'] if cases[n]['pessimistic_log10_hours'] is not None else -1000) if passing else None
 gate=bool(passing)
 dump('FITS',dict(cases=cases,candidate_gates=candidates,selected_variant=selected,gate_pass=gate,long_job_requested=False,verdict='Gate passes; build and test resumable program before requesting' if gate else 'the depth-20 wall of the 1266 encoding is not crossable by a long job',interpretation='Operational verdict under the requested gate and measured development curves. Finite capped runs do not prove exponential asymptotics, a universal 36-hour lower bound, or a family exclusion. Unestimable curves cannot qualify a job. The requested unread-identity normalization is a legal equivalent-key representative, not a different puzzle law.'))
 crossing=next((r for r in read(R/'CURVE_FI83identity.json')['rows'] if r['depth']==20 and r['complete']),None)
 if crossing:
  result=read(R/'FITS.json');result['observed_depth20_crossing']=dict(setting='FI83identity',seconds=crossing['seconds'],full_certificate=crossing['certificate']);result['interpretation']+=' The requested negative-verdict wording is only the full-certificate scheduling decision; the identity representative actually crosses unit depth20.';write(R/'FITS.json',result)
 checkpoint('FIT',gate_pass=gate);print('LONG_JOB_GATE',gate,flush=True)
if __name__=='__main__':main()
