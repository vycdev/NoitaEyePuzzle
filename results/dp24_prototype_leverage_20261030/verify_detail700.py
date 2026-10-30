import json,math
from pathlib import Path
P=Path('results/dp24_prototype_leverage_20261030');r=json.loads((P/'CENSUS.json').read_text());u=json.loads((P/'UNCERTAINTY.json').read_text());lines=(P/'DETAIL.md').read_text().splitlines()[6:];count=0
for line in lines:
 c=[x.strip() for x in line.strip('|').split('|')];label,weight,books,roles,comp,pairs,counts,diff,std,p,interval,bounds=c
 if label=='pooled':t=r['pooled'];key='pooled'
 elif label.startswith('delete/'):t=r['deletions'][label[7:]];key=label
 else:t=r['strata'][label];key=label
 q=t['paired'][comp];fmt=lambda x:'undefined' if x is None else format(x,'.9g')
 assert pairs==f"{q['n']}; {q['missing']}" and counts=='/'.join(map(str,q['counts'])) and diff==fmt(q['difference']) and std==fmt(t['standardized_50_50'][comp]) and p==fmt(q['p'])
 ci=u['intervals'][key][comp];assert interval==('undefined' if ci is None else '/'.join(map(fmt,ci))) and bounds=='/'.join(map(fmt,q['bounds']))
 assert weight==str(t['weights']['languages'].get('en',0))+'/'+str(t['weights']['languages'].get('fi',0))
 assert books==(', '.join(f'{a}:{b}' for a,b in t['weights']['books'].items()) or 'none')
 assert roles=='; '.join(f"{k}: {v['complete']}/{v['failed']}/{v['J5']}/{v['C5']}" for k,v in t['roles'].items());count+=1
assert count==312
(P/'DETAIL_VALIDATION.json').write_text(json.dumps({'status':'PASS','rows':count,'all_rendered_values_compared':True},indent=2)+'\n');print('PASS',count)
