import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common755 import *
if __name__=='__main__':
 clock('late_stage5_pair_covariance_before');rs=readrows(G/'rectangle_rows.jsonl');out={}
 for l in ['all',*LANGS]:
  rr=[r for r in rs if l=='all' or r['language']==l];mu=float(np.mean([r['E8'] for r in rr]));v=np.array([[(sum(g<=8 for g in p['lags'])-mu*sum(g<=32 for g in p['lags']))/r['S2'] for p in r['pairs']] for r in rr]);cov=np.cov(v,rowvar=False,ddof=1);within=float(np.trace(cov));total=float(np.var([r['E8'] for r in rr],ddof=1));between=float(cov.sum()-within);base=float(np.mean([mu*(1-mu)/r['S2'] for r in rr]));assert abs(total-within-between)<1e-12;names=[(p['i'],p['j']) for p in rr[0]['pairs']];edges=sorted([(float(2*cov[i,j]),names[i],names[j]) for i in range(36) for j in range(i+1,36)],reverse=True)
  out[l]={'E8_variance':total,'within_pair_variance':within,'between_pair_covariance_contribution':between,'within_fraction':within/total,'between_fraction':between/total,'within_pair_to_binomial':within/base,'between_pair_to_binomial':between/base,'largest_covariance_edges':[{'contribution':x,'pair_a':list(a),'pair_b':list(b)} for x,a,b in edges[:10]],'identity':'Y_pair=(early_pair-mean_E8*returns32_pair)/S2; sum(Y_pair)=E8-mean_E8. Var(sum Y)=sum VarY+2sum CovY. Exact sample moment decomposition, no fitted classifier or cipher model.'}
 save('PAIR_COVARIANCE.json',{'status':'LATE_DESCRIPTIVE','exposed_posthoc':True,'groups':out});clock('late_stage5_pair_covariance_checkpoint');print(canon(out['all']),flush=True)
