"""Pure short-repeat table reducer, used in production and empty rebuild."""
from common763 import *
def summarize(vv):
 out={}
 for arm in sorted({r['id']for r in vv}):
  for lang in ('all','en','fi'):
   v=[r for r in vv if r['id']==arm and(lang=='all'or r['language']==lang)];nt=sum(r['true_cross']for r in v);nr=sum(r['recovered']for r in v)
   out[arm+'/'+lang]=dict(n=len(v),T_short=D.describe([r['T_short']for r in v]),true_cross_windows=nt,recovered=nr,recall=nr/nt if nt else None,recall_exact95=D.interval(nr,nt)if nt else None,false_short_total=sum(r['false_short']for r in v),true_by_block_pair={k:sum(r['by_block_pair'].get(k,0)for r in v)for k in sorted({k for r in v for k in r['by_block_pair']})})
 return out
