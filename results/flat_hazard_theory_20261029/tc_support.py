"""Exact class-support Markov kernel for fresh, unconditioned TC actions."""
from model import *
from validate import clock,save
from scipy.stats import binom,hypergeom

C=.015673386

def kernel(total,m,c=C):
 states=np.arange(max(0,total-42),min(41,total)+1);h=len(states);S=np.zeros((h,h));B=np.zeros((h,h));index={int(x):i for i,x in enumerate(states)}
 for i,kf in enumerate(states):
  kn=total-int(kf)
  for r in range(42):
   w=binom.pmf(r,41,c);a=np.arange(r+1);pa=hypergeom.pmf(a,41,kf,r);pb=hypergeom.pmf(a,42,kn,r)
   probs=np.convolve(pa[::-1],pb)
   for j,p in enumerate(probs):
    dest=int(kf-r+j)
    if dest in index:S[i,index[dest]]+=w*p
    else:assert p<1e-14
  plus=c*(41-kf)/41*kn/42;minus=c*kf/41*(42-kn)/42
  B[i,i]=1-plus-minus
  if int(kf)+1 in index:B[i,index[int(kf)+1]]=plus
  else:assert plus==0
  if int(kf)-1 in index:B[i,index[int(kf)-1]]=minus
  else:assert minus==0
 P=S@np.linalg.matrix_power(B,m)
 rho=(1-(1+41/42)*c)*(1-(1/41+1/42)*c)**m
 err=float(np.max(abs(P@states-(41*total/83+(states-41*total/83)*rho))))
 pi=hypergeom.pmf(states,83,total,41)
 staterr=float(np.max(abs(pi@P-pi)))
 assert np.max(abs(P.sum(axis=1)-1))<1e-12 and err<1e-11 and staterr<1e-12
 return states,P,rho,err,staterr

def physical(m,kf,kn,n,seed):
 r=rng(seed);rows=np.arange(n);D=np.tile(ID,(n,1));E=random_delta(r,n,kf,kn);v=np.zeros((n,64),np.uint8)
 for t in range(64):
  q=r.integers(41,size=n);v[:,t]=D[rows,q]==E[rows,q]
  S=np.concatenate([r.permuted(np.tile(np.arange(41),(n,1)),axis=1),r.permuted(np.tile(np.arange(41,83),(n,1)),axis=1)],axis=1)
  xf=r.permuted(np.tile(np.arange(41),(n,1)),axis=1);xn=r.permuted(np.tile(np.arange(41,83),(n,1)),axis=1)[:,:41]
  rr,jj=np.nonzero(r.random((n,41))<C);xx=xf[rr,jj];yy=xn[rr,jj];tmp=S[rr,xx].copy();S[rr,xx]=S[rr,yy];S[rr,yy]=tmp
  D=np.take_along_axis(D,S,axis=1);E=np.take_along_axis(E,S,axis=1)
  for _ in range(m):
   x=r.integers(83,size=n);cross=r.random(n)<C;f=np.where(cross,x>=41,x<41);sz=np.where(f,41,42);off=np.where(f,0,41)
   y=off+np.floor(r.random(n)*(sz-np.where(cross,0,1))).astype(int);y+=~cross&(y>=x)
   temp=D[rows,x].copy();D[rows,x]=D[rows,y];D[rows,y]=temp
   temp=E[rows,x].copy();E[rows,x]=E[rows,y];E[rows,y]=temp
 return np.column_stack([v[:,a-1:b].mean(axis=1) for a,b in BINS])

def main():
 clock('before_tc_fresh_support_kernel');out=[];audits=[]
 for m in MS:
  for kf,kn in [(39,0),(38,0),(39,39),(38,40),(32,16),(32,0)]:
   states,P,rho,err,se=kernel(kf+kn,m);lag=np.arange(64);p=1-(41*(kf+kn)/83+(kf-41*(kf+kn)/83)*rho**lag)/41
   y=physical(m,kf,kn,4000,122400000+len(out));out.append({'cell':f'tc-fresh-m{m}-kF{kf}-kN{kn}','m':m,'kF':kf,'kN':kn,'rho':rho,'legal_single_fork_support_bound':kf+kn<=4*m,**summary(y,binmean(p))});audits.append({'m':m,'total_k':kf+kn,'states':len(states),'mean_recursion_error':err,'stationary_hypergeometric_error':se})
 save('TC_SUPPORT_VALIDATION.json',{'cells':out,'cells_total':len(out),'pairs_per_cell':4000,'pair_total':4000*len(out),'strict_failures':[x['cell'] for x in out if not x['pass_every_bin']],'exact_kernel_audits':audits,'scope':'Fresh independent unconditioned S and T every tick; independent fresh read site in F. Exact class-support chain, not fixed-letter/conditioned historical TC. Initial support supplied; not all profiles obey one-fork4m bound.'})
 clock('tc_fresh_support_kernel_complete')
if __name__=='__main__':main()
