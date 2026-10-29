#!/usr/bin/env python3
import collections, json, pathlib, hashlib, math
P=pathlib.Path(__file__).resolve().parent; G=P/'generated'; names=['E1','W1','E2','W2','E3','W3','E4','W4','E5'];rows=json.loads((G/'fixed_mask_ten_sets.json').read_text());assert len(rows)==10
base=rows[0]
def key(h):return tuple(h[k] for k in ('i','j','start','end','other_start','other_end'))
original=base['detector'];allh={key(h):h for r in rows for h in r['detector']+r['induced']};ids={key(h):f'P{n+1:02}' for n,h in enumerate(original)}
for k in sorted(set(allh)-set(ids)):ids[k]=f'N{sum(x.startswith("N") for x in ids.values())+1:02}'
passages=[]
for k,id in ids.items():
 h=allh[k];passages.append(dict(id=id,**h,removed_by=[names[h['i']],names[h['j']]],surviving_but_absent_rerun=[r['selector'] for r in rows[1:] if h['i'] in r['ids'] and h['j'] in r['ids'] and k not in {key(x) for x in r['detector']}]))
def endpoint(ids_,H):
 out={str(i):set() for i in ids_}
 for h in H:
  if str(h['i']) in out:out[str(h['i'])].update(range(h['start'],h['end']))
  if str(h['j']) in out:out[str(h['j'])].update(range(h['other_start'],h['other_end']))
 return {k:sorted(v) for k,v in out.items()}
tables=[];masks=[]
for r in rows:
 l=r['lag'];tables.append(dict(selector=r['selector'],ids=r['ids'],primary=r['primary'],subset_bc=r['subset_bc'],subset_T_bc=r['subset_T_bc'],subset_characters_bc=r['subset_characters_bc'],subset_transitions_bc=r['subset_transitions_bc'],lag={k:v for k,v in l.items() if k not in ('pairs','runs','lag_counts','lag_opportunities')},runs=l['runs'],structure_induced=r['structure_induced'],structure_subset=r['structure_subset'],prefix_cuts=r['prefix_cuts'],induced=[ids[key(h)] for h in r['induced']],detector=[ids[key(h)] for h in r['detector']],new=[ids[key(h)] for h in r['new']],lost=[ids[key(h)] for h in r['lost']]))
 masks.append(dict(selector=r['selector'],prefix_cuts=r['prefix_cuts'],primary_mask=r['primary_masks'],subset_mask=r['subset_masks'],original_endpoint_mask=endpoint(r['ids'],original),subset_endpoint_mask=endpoint(r['ids'],r['detector'])))
def getmetrics(r):
 x=dict(r['primary']);l=r['lag'];x.update({k:l[k] for k in ('S2','E8','Lmax','N4','N8','RF','RF_numerator','RF_denominator')});x.update({f'lag_count_{a}':v for a,v in enumerate(l['counts'],1)});x.update({f'lag_opportunity_{a}':v for a,v in enumerate(l['opportunities'],1)});x.update({f'marginal_{a}':v for a,v in enumerate(l['marginals'],1)});x['subset_bc']=r['subset_bc'];x['subset_T_bc']=r['subset_T_bc'];return x
b=getmetrics(base);rankings={}
for field,v in b.items():
 if not isinstance(v,(int,float)):continue
 a=[]
 for r in rows[1:]:
  w=getmetrics(r).get(field)
  if isinstance(w,(int,float)) and math.isfinite(w):a.append({'removed':r['selector'],'value':w,'change':w-v,'absolute_change':abs(w-v)})
 rankings[field]=sorted(a,key=lambda q:(-q['absolute_change'],names.index(q['removed'])))
def write(name,x): (P/name).write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
write('TABLES.json',tables);write('PASSAGES.json',passages);write('MASKS.json',masks);write('RANKINGS.json',rankings)
def fmt(x):
 if x is None:return 'missing'
 if isinstance(x,float):return f'{x:.9g}'
 if isinstance(x,list):return '/'.join(map(fmt,x))
 return str(x)
def table(title,headers,data):
 lines=['### '+title,'','| '+' | '.join(headers)+' |','| '+' | '.join(['---']*len(headers))+' |']
 lines += ['| '+' | '.join(fmt(x) for x in row)+' |' for row in data];return '\n'.join(lines)+'\n'
parts=[]
parts.append(table('Scalar values', ['Removed','all','b','bc fixed','bc subset','T_b','T_bc fixed','T_bc subset','EW_b','C6'], [[r['selector'],*[r['primary'][k] for k in ('flatness','b','bc')],r['subset_bc'],r['primary']['T_b'],r['primary']['T_bc'],r['subset_T_bc'],r['primary']['EW_b'],r['primary']['C6']] for r in tables]))
parts.append(table('Retained sample sizes', ['Removed','characters all/b/bc fixed','characters bc subset','transitions all/b/bc fixed','transitions bc subset'],[[r['selector'],[r['primary'][k] for k in ('characters_all','characters_b','characters_bc')],r['subset_characters_bc'],[r['primary'][k] for k in ('transitions_all','transitions_b','transitions_bc')],r['subset_transitions_bc']] for r in tables]))
parts.append(table('Lag counts and opportunities', ['Removed','five counts','five opportunities','S2 / opportunities 1–32','E8'],[[r['selector'],r['lag']['counts'],r['lag']['opportunities'],str(r['lag']['S2'])+'/'+str(sum(r['lag']['opportunities'][:4])),r['lag']['E8']] for r in tables]))
parts.append(table('Marginals and runs', ['Removed','F early','F late','weighted slope','early/flat','Lmax','N4','N8','RF numerator/denominator'],[[r['selector'],*r['lag']['marginals'],*[r['lag'][k] for k in ('Lmax','N4','N8')],str(r['lag']['RF_numerator'])+'/'+str(r['lag']['RF_denominator'])] for r in tables]))
parts.append(table('Detector readings', ['Removed','induced','rerun','new','surviving originals absent','prefix cuts'],[[r['selector'],len(r['induced']),len(r['detector']),','.join(r['new']) or '—',','.join(r['lost']) or '—','/'.join(str(r['prefix_cuts'][str(i)]) for i in r['ids'])] for r in tables]))
parts.append(table('Original passages and deletion effects', ['Passage','bodies','start positions','length','offset','deleting either destroys induced passage','survives but absent on rerun'],[[h['id'],names[h['i']]+'/'+names[h['j']],str(h['start'])+'/'+str(h['other_start']),h['length'],h['offset'],','.join(h['removed_by']),','.join(h['surviving_but_absent_rerun']) or '—'] for h in passages if h['id'].startswith('P')]))
parts.append(table('New subset detector passages', ['Passage','bodies','start positions','length','offset','found in cuts'],[[h['id'],names[h['i']]+'/'+names[h['j']],str(h['start'])+'/'+str(h['other_start']),h['length'],h['offset'],','.join(r['selector'] for r in tables if h['id'] in r['new'])] for h in passages if h['id'].startswith('N')]))
parts.append(table('Largest absolute changes', ['Metric','removed','full','cut','change'],[[k,v[0]['removed'],b[k],v[0]['value'],v[0]['change']] for k,v in rankings.items() if v]))
(P/'TABLES.md').write_text('\n'.join(parts))
print(json.dumps({'count':len(passages),'new':sum(x['id'].startswith('N') for x in passages),'detector_counts':[len(r['detector']) for r in tables],'mask_differences':[r['selector'] for r in masks if r['primary_mask']!=r['subset_mask']],'run13_destroyed':[r['selector'] for r in tables[1:] if r['lag']['Lmax']<13],'largest':{k:v[0] for k,v in rankings.items() if k in ('b','bc','C6','S2','E8')}},indent=2))
