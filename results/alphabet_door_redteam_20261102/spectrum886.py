from tables886 import *
def two_sample(x,reference):
 # Equal packet opportunities. Both samples estimate the pooled rate. This
 # is a descriptive Pearson sum; overlapping gaps are not independent cells.
 m=len(reference);s=reference.sum(axis=0);pooled=(s+x)/(m+1);mu=s/m
 return float(np.sum((x-mu)**2/(pooled*(1+1/m))))
def run():
 checkpoint('spectrum_before');tic=time.monotonic();rows=load('main');out={};eye=np.array(EYE['gaps'],dtype=float)
 for a in sorted({r['id']for r in rows}):
  v=[r for r in rows if r['id']==a];gap=np.array([r['gaps']for r in v]);mean=gap.mean(axis=0);terms=(eye-mean)**2/mean;placements=[]
  # First and second chronological halves each contain both languages equally.
  for direction in [0,1]:
   half=len(v)//2;calibration=gap[:half]if direction==0 else gap[half:];heldout=gap[half:]if direction==0 else gap[:half];scores=np.array([two_sample(x,heldout)for x in calibration]);score=two_sample(eye,heldout)
   placements.append(dict(calibration_n=len(calibration),heldout_n=len(heldout),Eye_score=score,Eye_lower_tail=float((np.sum(scores<score)+.5*np.sum(scores==score))/len(scores)),upper_tail_plus_one=float((1+np.sum(scores>=score))/(len(scores)+1)),score_mean=float(scores.mean()),score_median=float(np.median(scores)),direction=direction))
  out[a]=dict(n=len(v),gap9_ge18=sum(r['gaps'][7]>=18 for r in v),gap8_le11=sum(r['gaps'][6]<=11 for r in v),gap12_le7=sum(r['gaps'][10]<=7 for r in v),JOINT51_and_gap9_ge18=sum(r['JOINT51']and r['gaps'][7]>=18 for r in v),means=mean.tolist(),Eye_terms=terms.tolist(),Eye_sum=float(terms.sum()),placements=placements)
 write(D/'SPECTRUM.json',dict(groups=out,Eye_receipt='results/marathon51_20261102/EYE_COMPARATOR.json',report_only=True,weights=0,labels=0,two_sample='For x and m held-out packets, sum (x-mean)^2/[pooled_mean*(1+1/m)], pooled_mean=(x+sum(reference))/(m+1); each calibration packet is disjoint from held-out group. The Eye score is placed in the same empirical calibration distribution. Raw requested Eye-vs-full-mean sum is separately reported. No chi-square reference distribution or independence assumption for overlapping gaps.',seconds=time.monotonic()-tic));checkpoint('spectrum_complete',seconds=time.monotonic()-tic)
if __name__=='__main__':run()
