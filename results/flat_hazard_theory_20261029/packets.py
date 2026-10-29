"""Coupled nine-body conditional predictive table; no Eye arrays or saved answers."""
from model import *
from validate import clock,save
import math,hashlib,json
from pathlib import Path
O=Path(__file__).resolve().parent;G=O/'generated'
def conformal(y,obs):
 train=y[:2000];cal=y[2000:];mean=train.mean(axis=0);sd=np.maximum(train.std(axis=0,ddof=1),1.)
 scores=np.max(abs(cal-mean)/sd,axis=1);target=float(np.max(abs(obs-mean)/sd));p=(1+np.count_nonzero(scores>=target))/(len(scores)+1)
 return {'p':float(p),'consistent_95':bool(p>.05),'score_observed':target,'training_mean':mean.tolist(),'training_sd':sd.tolist(),'calibration_packets':len(cal),'critical_score':float(np.sort(scores)[math.ceil(.95*(len(scores)+1))-1])}
def main():
 clock('before_coupled_nine_body_table');out=[];manifest=[]
 for z,kind in enumerate(['uniform','tc']):
  for m in MS:
   k=key(m,kind,122000000+z*100000+m)
   allk=[int(np.count_nonzero(np.argsort(k['U'][a])[k['U'][b]]!=ID)) for a in range(A) for b in range(A) if a!=b]
   for block in [1,3,4,8]:
    idx=len(out);name=f'{kind}-m{m}-treeblock{block}';clock('start_'+name)
    expected=packet_expect(k,block);y=sim_packets(k,block,4000,122300000+idx)
    p=G/(name+'.npz');np.savez_compressed(p,counts=y);raw=p.read_bytes();manifest.append({'path':str(p.relative_to(O)),'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw)})
    out.append({'cell':name,'kind':kind,'m':m,'block_length':block,'global_differing_events':sorted(events(block)),'initial_k_support':sorted(set(allk)),'initial_k_median':float(np.median(allk)),'initial_k_range':[min(allk),max(allk)],'validation':summary(y,expected),'bin_central95':np.quantile(y,[.025,.975],axis=0,method='inverted_cdf').tolist(),'window32':conformal(y[:,:4],OBS[:4]),'window64_supplemental':conformal(y,OBS),'expected_E8_ratio_of_means':float(expected[:2].sum()/expected[:4].sum())})
    save('COUPLED_TABLE_CHECKPOINT.json',{'cells':out})
 save('COUPLED_TABLE.json',{'scope':'One preregistered fixed key per kind/m. 4000 independent nine-body packets per cell; all 36 pairs share key and bodies. First2000 train scale, second2000 split-conformal calibration. No across-key or natural-source coverage claim. 89 prefixes generated, sufficient for all 64-lag windows; full published body lengths only used for opportunity proof.','cells':out,'cells_total':len(out),'packets_per_cell':4000,'packets_total':4000*len(out),'pair_windows_total':36*4000*len(out),'formula_strict_failures':[x['cell'] for x in out if not x['validation']['pass_every_bin']],'conformal_rule':'Max absolute standardized deviations in four window32 bins; conservative inclusive add-one p>.05. Finite-sample 95% prediction only if observation follows this exact fixed-key/source law.','bins':BINS,'published_counts':OBS.tolist(),'initial_fork_k':'All870 distinct letter pairs enumerated exactly; actual per-packet fork k is not fixed by its median.'})
 save('PACKET_GENERATED_MANIFEST.json',manifest);clock('coupled_nine_body_table_complete')
if __name__=='__main__':main()
