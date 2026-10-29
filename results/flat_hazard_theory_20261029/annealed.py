"""Validate the fresh-action relaxation, explicitly separate from fixed legal keys."""
from model import *
from validate import clock,save

def prediction(m,kind,edits):
 h=83 if kind=='uniform' else 41
 lam=1-2/82 if kind=='uniform' else 1-(41/83)*(2/40)
 f=1+(h-1)*lam**(2*m);out=[]
 for t in range(1,65):
  diff=t in edits;out.append((h-f)/(h*(h-1)) if diff else f/h)
  if diff:f=1+(f-1)*lam**(2*m)
 return np.array(out)

def simulate(m,kind,edits,n,seed):
 r=rng(seed);rows=np.arange(n);D=np.tile(ID,(n,1));E=D.copy();v=np.zeros((n,64),np.uint8)
 S=(ID+1)%N if kind=='uniform' else np.concatenate([(np.arange(41)+1)%41,41+(np.arange(42)+1)%42])
 def swaps(D,E,same):
  for _ in range(m):
   x=r.integers(N,size=n)
   if kind=='uniform':y=r.integers(N-1,size=n);y+=y>=x
   else:
    z=r.random(n);y=np.where(x<41,np.floor(z*40).astype(int),41+np.floor(z*41).astype(int));y+=y>=x
   z=D[rows,x].copy();D[rows,x]=D[rows,y];D[rows,y]=z
   if not same:
    x=r.integers(N,size=n)
    if kind=='uniform':y=r.integers(N-1,size=n);y+=y>=x
    else:
     z=r.random(n);y=np.where(x<41,np.floor(z*40).astype(int),41+np.floor(z*41).astype(int));y+=y>=x
   z=E[rows,x].copy();E[rows,x]=E[rows,y];E[rows,y]=z
  return D,E
 D,E=swaps(D[:,S],E[:,S],False)
 h=83 if kind=='uniform' else 41
 for t in range(1,65):
  diff=t in edits;a=r.integers(h,size=n);b=a.copy()
  if diff:b=r.integers(h-1,size=n);b+=b>=a
  v[:,t-1]=D[rows,a]==E[rows,b]
  D,E=swaps(D[:,S],E[:,S],not diff)
 return np.column_stack([v[:,a-1:b].mean(axis=1) for a,b in BINS])

def main():
 clock('before_annealed_validation');out=[]
 for kind in ['uniform','tc_closed']:
  for m in MS:
   for block in [1,3,4,5,8]:
    edits=list(range(1,block));idx=len(out);p=prediction(m,kind,edits);y=simulate(m,kind,edits,4000,122200000+idx)
    out.append({'cell':f'{kind}-m{m}-block{block}','kind':kind,'m':m,'total_early_differences':block,'further_difference_lags':edits,'p_curve':p.tolist(),**summary(y,binmean(p))})
   edits=[4,12,20,28];idx=len(out);p=prediction(m,kind,edits);y=simulate(m,kind,edits,4000,122200000+idx)
   out.append({'cell':f'{kind}-m{m}-spread4','kind':kind,'m':m,'further_difference_lags':edits,'p_curve':p.tolist(),**summary(y,binmean(p))})
 save('ANNEALED_VALIDATION.json',{'scope':'Fresh per-occurrence transpositions and fresh independent uniform read sites; no fixed-letter reuse and no no-double key rejection. TC is closed c=0 only. Exact for this relaxation, not the historical encoder prior.','cells':out,'cells_total':len(out),'pairs_per_cell':4000,'pair_total':4000*len(out),'strict_failures':[x['cell'] for x in out if not x['pass_every_bin']]})
 clock('annealed_validation_complete')
if __name__=='__main__':main()
