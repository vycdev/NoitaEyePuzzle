import json,statistics,sys
from collections import Counter
p=json.load(open(sys.argv[1]));out=[]
def stats(x):return {'min':min(x),'median':statistics.median(x),'max':max(x)}
for g in p['groups']:
 n=g['nulls'];o=g['original'];out.append({'trial':g['trial'],'language':g['language'],'arm':g['arm'],'original':o,'forced_kernels':g['forced'],'null_total':stats([a['total'] for a in n]),'null_minus_original':stats([a['total']-o for a in n]),'inherited':stats([a['inherited'] for a in n]),'overlap':stats([a['overlap'] for a in n]),'outside':stats([a['outside'] for a in n]),'outside_nonzero':sum(a['outside']>0 for a in n),'rank_ge_original':g['exceed'],'draws':len(n),'distinct':g['distinct'],'duplicates':g['duplicates'],'free':stats(g['free']),'changed':stats(g['changed']),'accepted':stats(g['accepted']),'max_rejection_attempts':max(g['attempts'])})
result={'groups':out,'pooled':{}}
for lang in ['en','fi']:
 for arm in ['LF4','K0']:
  z=[x for x in out if x['language']==lang and x['arm']==arm];result['pooled'][lang+'_'+arm]={'original':stats([x['original'] for x in z]),'null_total':stats([a['total'] for g in p['groups'] if g['language']==lang and g['arm']==arm for a in g['nulls']]),'inherited':stats([a['inherited'] for g in p['groups'] if g['language']==lang and g['arm']==arm for a in g['nulls']]),'overlap':stats([a['overlap'] for g in p['groups'] if g['language']==lang and g['arm']==arm for a in g['nulls']]),'outside':stats([a['outside'] for g in p['groups'] if g['language']==lang and g['arm']==arm for a in g['nulls']])}
print(json.dumps(result,indent=2))
