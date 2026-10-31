import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common755 import *
def dispersion():
 rows=readrows(G/'rectangle_rows.jsonl');out={}
 for l in ['all',*LANGS]:
  rr=[r for r in rows if l=='all' or r['language']==l];groups={'all':rr,'low':[r for r in rr if 45<=r['S2']<=95 and r['E8']<=.227],'rest':[r for r in rr if not(45<=r['S2']<=95 and r['E8']<=.227)]};out[l]={}
  for name,v in groups.items():
   p=float(np.mean([r['E8'] for r in v]));expect=float(np.mean([p*(1-p)/r['S2'] for r in v]));var=float(np.var([r['E8'] for r in v],ddof=1));lens=[min(length,33-start) for r in v for pair in r['pairs'] for start,length in pair['runs'] if start<=32]
   out[l][name]={'n':len(v),'mean_E8':p,'E8_variance':var,'binomial_reference_variance':expect,'E8_variance_ratio':var/expect,'mean_run_length':float(np.mean(lens)),'run_length_factor':sum(x*x for x in lens)/sum(lens),'interpretation':'p(1-p) E[1/S2] is the independent-return binomial reference. E[L2]/E[L] is a compound-cluster approximation, not mean length; source/key heterogeneity, random denominator and finite-window boundaries also affect the observed ratio.'}
 save('DISPERSION.json',{'status':'LATE_DESCRIPTIVE','exposed_posthoc':True,'groups':out});print(canon(out['all']['all']),flush=True)
if __name__=='__main__':dispersion()
