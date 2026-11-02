from aseal882 import *
from doors882 import *
def run():
 checkpoint('fold_report_before');by=collections.defaultdict(list);attempts=collections.Counter();parents=[];folds=[]
 for path in sorted((G/'pilot').glob('part*/sources.jsonl')):
  for q in lines(path):
   a=q['parent'];b=q['folded'];assert T.no24(b['pt'])is None
   assert folded(a)['pt']==b['pt'];old=observe(a['pt']);new=observe(b['pt']);extra=sum(n*(n-1)//2 for n in collections.Counter(sum(b['pt'],[])).values())-sum(n*(n-1)//2 for n in collections.Counter(sum(a['pt'],[])).values());assert extra>=0
   by[q['text'],a['language']].append(dict(parent={f:old[f]for f in ['R','J','M','largest','passages']},folded={f:new[f]for f in ['R','J','M','largest','passages']},added_equal_pairs=extra));attempts[q['text'],a['language'],'accepted']+=1
 drops=[r for p in D.glob('PILOT_RUN*.json')for r in read(p)['dropped']];summary={}
 for key,v in by.items():
  summary['/'.join(key)]=dict(n=len(v),parent={f:float(np.mean([q['parent'][f]for q in v]))for f in v[0]['parent']},folded={f:float(np.mean([q['folded'][f]for q in v]))for f in v[0]['folded']},added_equal_pairs_mean=float(np.mean([q['added_equal_pairs']for q in v])))
 rs=load('pilot');mapfail={}
 for a in sorted(set(r['id']for r in rs if not r['control'])):
  v=[r for r in rs if r['id']==a];mapfail[a]=dict(n=len(v),R_outside_327_399=sum(not 327<=r['R']<=399 for r in v),M_below12=sum(r['M']<12 for r in v),median_R=float(np.median([r['R']for r in v])),median_M=float(np.median([r['M']for r in v])))
 write(D/'FOLD_REPORT.json',dict(folds=FOLDS,alphabets={l:''.join(c for c in s if c not in FOLDS[l])for l,s in ALPHABETS.items()},same_parent_draws=True,every_original_equality_preserved=True,source_structure=summary,source_rejections=drops,rejection_counts=dict(collections.Counter(q['reason']for q in drops)),rejection_rate=len(drops)/(128+len(drops)),cipher_map_failures=mapfail,scope='The rejection rate is joint source-draw rejection across both texts; each accepted draw supplies SB3L/FSL on the same book index. Only prescribed no24 rejection, never outcome-selected. Folding changes text before encryption, and adds letter ties; this is not a readable unknown output.'))
 checkpoint('fold_report_complete',source_draws=128,rejected=len(drops))
if __name__=='__main__':run()
