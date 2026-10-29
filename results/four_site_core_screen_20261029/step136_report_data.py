from step136_main import *
clock('report audit start')
qs=rows(G/'main_packets.jsonl'); ns=rows(G/'null_packets.jsonl');out={}
for c in ['C0','C1','C2']:
 out[c]={}
 for lang in ['en','fi']:
  a=[q for q in qs if q['id']==c and q['language']==lang];s=[score(q) for q in a];out[c][lang]=dict(profile=profile(a),S2_median=statistics.median(x['S2'] for x in s),E8_median=statistics.median(x['E8'] for x in s if x['E8'] is not None),C6_median=statistics.median(x['C6'] for x in s),b_median=statistics.median(x['b'] for x in s))
for c in ['C1','C2']:
 a=[q for q in ns if q['id']==c];out[c]['null']=summarize(a)
save('STRATA_AND_NULL_SCORES.json',out);clock('report audit checkpoint')
