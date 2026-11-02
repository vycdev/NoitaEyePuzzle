"""Report-only main agreement with the historical870 anchors."""
from common877 import *
from tables877 import load
from scipy.stats import fisher_exact
if __name__=='__main__':
 rs=load('main');hist=read(ROOT/'results/k0_arc_bridge_20261102/MAIN_COMPACT.json')['groups'];z={}
 for c,name in [('000','FIXED'),('111','IRREG')]:
  for t in ['FSL','SB3L']:
   arm=c+'_'+t;v=[r for r in rs if r['id']==arm];h=hist['K0P_D3_'+name+'_'+t+'/all']['events']
   for e in ['LATE5','CMm5']:
    k=sum(r[e]for r in v);a=h[e]['k'];m=h[e]['n'];z[arm+':'+e]=dict(current=[k,len(v)],historical=[a,m],two_sided_fisher_p=float(fisher_exact([[k,len(v)-k],[a,m-a]]).pvalue))
 write(D/'MAIN_ANCHOR_AGREEMENT.json',z);checkpoint('main_anchor_check_complete')
