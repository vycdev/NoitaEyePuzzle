import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common756 import *
def build(base=P):
 rows=list(stream(Q/'generated/main/rows.jsonl'));ev=load(P/'EVENTS.json');out={}
 for arm in('K0','R_6_3','IRREG_R6_3'):
  v=[r for r in rows if r['id']==arm];raw=np.array([r['S2']for r in v]);pp=raw.mean()/1152;bins=np.array([[sum(r['lag'][lo-1:hi])for lo,hi in BINS]for r in v]);n=np.array([144,144,288,576,1152]);p=bins.mean(axis=0)/n
  out[arm]=dict(n=len(v),raw_S2_variance_ratio=float(raw.var(ddof=1)/(1152*pp*(1-pp))),event_S2_variance_ratio=ev['cells'][arm]['S2_event_variance_ratio'],raw_bin_variance_ratio=(bins.var(axis=0,ddof=1)/(n*p*(1-p))).tolist(),event_bin_variance_ratio=[b['variance_ratio']for b in ev['cells'][arm]['bins']],raw_early_condition=sum(sum(r['lag'][:4])<=6 and sum(r['lag'][4:8])>=8 for r in v),event_early_condition=ev['cells'][arm]['event_bin_condition'])
 cl=load(P/'CLUSTERS.json');cs={}
 for g in('prose','R0'):
  v=[r for r in cl['rows']if r['group']==g];cs[g]=dict(n=len(v),share=qs([r['cluster_share']for r in v]),true_return_total=sum(r['true_returns']for r in v),accidental_return_total=sum(r['accidental_returns']for r in v),true_cluster_total=sum(r['true_cluster']for r in v),accidental_cluster_total=sum(r['accidental_cluster']for r in v))
 z=dict(status='LATE_DESCRIPTIVE',raw_and_event_same_saved_w2_blocks=out,cluster_known_plaintext=cs,scope='752 saved w2 main, not the754 R0/key-selected population; no claim to reproduce its4.3..4.9. Neither unit is statistically independent merely by being counted once.',new_draws=0)
 save('EVENT_RAW_AND_CLUSTER_SUPPLEMENT.json',z,base);return z
if __name__=='__main__':build()
