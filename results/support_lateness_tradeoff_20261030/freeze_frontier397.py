from common397 import *
import numpy as np

def baseline(N,L):
 return (N-(N-1)*((N-2)/(N-1))**(L-1))/L

def main():
 clock('Stage3 before toy-only law fit and seal; no full-size reads by this script')
 toy=rows(OUT/'TOY_CELLS.jsonl');fit=[q for q in toy if q['arm'] in [0,1,3]]
 # Fixed finite family. The model has exactly these three linear coefficients.
 X=np.array([[1,q['E2of8'],q['rho2']] for q in fit]);Y=np.array([q['delta']/baseline(q['N'],q['L']) for q in fit])
 c=np.linalg.lstsq(X,Y,rcond=None)[0];pred=X@c
 law=dict(form='delta_hat = B(N,L) * (c0 + cE*E + cR*rho); B=[N-(N-1)*((N-2)/(N-1))^(L-1)]/L',coefficients=c.tolist(),tolerance_relative=.15,prediction_clipping='none',fit='unweighted OLS over 36 exact K0/core8, LF4/core1 and LF4/TC8 cells only; numerical mean support, rho2 within final-five suffix, E2of8. No full-size fits, no nonlinear feature selection.',toy_alias='LF4 denotes the reader; core1 is its low-core toy dose; TC8 denotes its full eight-swap core. Historical full-size LF4 is TC8.',toy_training_rmse=float(np.sqrt(np.mean((pred-Y)**2))),toy_training_max_relative_error=float(np.max(np.abs(pred-Y)/Y)),toy_file=pin(OUT/'TOY_CELLS.jsonl'),code=pin(OUT/'freeze_frontier397.py'),heldout=['381/main/TC4','381/main/TC5','381/main/TC6','381/main/TC7','386/pilot/AS8','386/pilot/LC8','386/pilot/EQ8','386/pilot/CW8'],rule='For each named arm, predict each group with a triangle, using its N=83, L, E8 and whole-body rho8; compare median observed positive-triangle delta to median delta_hat. Hit if relative absolute difference <=.15. Zero-triangle groups excluded from density, recorded separately; support and no-triangle rates retained. PASS >=6/8. Own-null arm medians are a separately reported diagnostic with no effect on grade.',exposure='Stage1 has already described these saved data as explicitly requested. This is a sealed toy-only transfer test, not a blind fresh validation.',scope='Finite-ensemble predictive relation only. No universal fixed-action-length exclusion follows, even if 8/8 hit.',utc=dt.datetime.now(dt.timezone.utc).isoformat())
 save('FRONTIER_SEALED.json',law)
 save('FRONTIER_SEAL.json',{'law':pin(OUT/'FRONTIER_SEALED.json'),'fit_eligible_cells':len(fit),'before_stage3_saved_arm_reads':True})
 print(json.dumps(law,indent=2))
if __name__=='__main__':main()
