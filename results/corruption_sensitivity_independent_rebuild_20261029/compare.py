#!/usr/bin/env python3
"""Frozen schema comparator; called only after main output seal."""
import pathlib,json,hashlib,collections,os
from produce import edge,cycle
R=pathlib.Path(__file__).resolve().parent;G=R/'generated'; P=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane11/results/structure_floor_corruption_sensitivity_20261029/generated')
fixture=os.environ.get('REBUILD_COMPARATOR_FIXTURE')
if fixture:G=pathlib.Path(fixture);P=G/'predecessor'
def pin(p):
 b=p.read_bytes();return len(b),hashlib.sha256(b).hexdigest()
def read(p):return [json.loads(s) for s in p.read_text().splitlines() if s]
seal=json.loads(((G/'OUTPUT_SEAL.json') if fixture else (R/'OUTPUT_SEAL.json')).read_text())
for e in seal['files']:assert pin(G/e['path'])==(e['bytes'],e['sha256'])
expected={'main_observations.jsonl':(4676546,'3a41b0f26c12411bad8b8a800f89cbfc942717a265fc5d5ccf3f2aec18c54bf8'),'main_tables.json':(32056,'a8380252af8f121b2a2607264365fec7b084881998e0d325c0595891c81a2245'),'main_certificates.jsonl':(1557749,'a19e340f311dd7c5c7c641087fcba62b90194c0f930f0f20376533a1083dd19e')}
if not fixture:
 for name,entry in expected.items():assert pin(P/name)==entry
old=read(P/'main_observations.jsonl');new=read(G/'main_closed.jsonl');measure=read(G/'main_measure.jsonl'); inputs=read(G/'main_input.jsonl'); certs=read(P/'main_certificates.jsonl')
assert len(old)==len(new)==len(measure)==len(inputs)==len(certs)==(40 if fixture else 320)
mismatches=[];caps=[];certificate_checks=0
def diff(key,name,a,b):
 if a!=b:mismatches.append({'key':key,'field':name,'original':a,'rebuilt':b})
for o,n,r,q,c in zip(old,new,measure,inputs,certs):
 key=[o['trial'],o['quota']]; assert key==[n['trial'],n['quota']]==[r['trial'],r['quota']]==[c['trial'],c['quota']]
 for field in ['S','cuts','H']:diff(key,field,o[field],q['S'] if field=='S' else r[field])
 for field in ['passages','extras','max_offsets','noncommuting','triangle_agreements','triangle_failures','hits','joint']:diff(key,'score.'+field,o['score'][field],n['score'][field])
 a=o['score'];b=n['score']
 if a['closure_status']==b['closure_status']:diff(key,'score.closures',a['closures'] if a['closure_status']!='UNKNOWN' else None,b['closures'])
 else:caps.append({'key':key,'original':[a['closure_status'],a['closures']],'rebuilt':[b['closure_status'],b['closures']]})
 ac=n['accounting']
 for field,x in [('M',ac['original_count']),('selected',ac['selected']),('broken_original',ac['broken_ids']),('edits',ac['edit_count']),('doubles',ac['doubles']),('new_passages',n['new_passages'])]:diff(key,field,o[field],x)
 for oldaction,newaction in zip(o['log'],ac['actions']):
  diff(key,'final_broken',oldaction['final_broken'],newaction['final_broken'])
 # Certificates are validated semantically; a different valid path is acceptable.
 H=r['H'];S=q['S']
 for v in c['closure_witnesses']:
  _,lo,hi=cycle(H,v['edges']);assert [lo,hi]==v['interval'];certificate_checks+=1
 for a,b,x,y,z in c['noncommuting_witnesses']:
  f=dict(H[a]['arrows']);g=dict(H[b]['arrows']);assert f[g[x]]==y and g[f[x]]==z and y!=z;certificate_checks+=1
 tw=c['triangle_witness']
 if tw:
  e=[edge(H,k) for k in tw['codes']];d=0;lo=-10**9;hi=10**9
  for u in e:lo=max(lo,u[2]-d);hi=min(hi,u[3]-d);d+=u[4]
  assert d==0 and lo<hi and [lo,hi]==tw['overlap'] and all(e[i][1]==e[(i+1)%3][0] for i in range(3))
  labels=set(S[e[0][0]][lo:hi]); agrees=sum(e[2][5][e[1][5][e[0][5][x]]]==x for x in labels);assert agrees==tw['agree'] and len(labels)-agrees==tw['fail'];certificate_checks+=1
result={'compared_rows':len(new),'discrepancies':mismatches,'closure_status_differences':caps,'predecessor_certificate_components_verified':certificate_checks,'table_comparison':'handled by independent aggregate below'}
((G/'COMPARISON.json') if fixture else (R/'COMPARISON.json')).write_text(json.dumps(result,indent=2)+'\n');print('rows',len(new),'differences',len(mismatches),'closure statuses',len(caps),'old certificates',certificate_checks)
t1=json.loads((P/'main_tables.json').read_text());t2=json.loads((G/'main_tables.json').read_text());table_differences=[]
for group,g in t2.items():
 for quota,row in g.items():
  a=json.loads(quota);oldrow=t1[group][f'{a[0]}/{a[1]}']
  for name,v in row['items'].items():
   w=oldrow['items'][name]
   for x,y in [('hits','hit'),('n','valid'),('unknown','unknown'),('paired_gains','gain'),('paired_losses','loss')]:
    if v[x]!=w[y]:table_differences.append([group,quota,name,x,v[x],w[y]])
   if any(abs(x-y)>1e-12 for x,y in zip(v['reference_ci95'],w['interval95'])):table_differences.append([group,quota,name,'interval'])
result['table_differences']=table_differences
((G/'COMPARISON.json') if fixture else (R/'COMPARISON.json')).write_text(json.dumps(result,indent=2)+'\n');print('table differences',len(table_differences))
