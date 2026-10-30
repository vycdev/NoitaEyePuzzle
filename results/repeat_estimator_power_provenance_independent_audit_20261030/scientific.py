import json,pathlib,statistics,collections,hashlib
P=pathlib.Path(__file__).resolve().parent; G=P/'generated'; producer=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/forced_repeat_eye_vs_natural_v2_20261030')
r=json.loads((G/'census.json').read_text()); provenance=json.loads((G/'provenance.json').read_text()); pp={x['id']:x for x in provenance}; original=json.loads((producer/'DETECTABILITY.json').read_text()); orig={x['id']:x for x in original['rows']}; power=json.loads((producer/'EXACT_POWER.json').read_text()); diffs=[];fields=['trial','level','language','book','raw','corrected','total','false_aligned','false_endpoints','planted']
for x in r['rows']:
 y=orig[x['id']]; z=pp[x['id']]
 for k in fields:
  if x[k]!=y[k]:diffs.append([x['id'],k,x[k],y[k]])
 for k,a,b in [('accepted_windows',x['windows'],y['accepted_windows']),('physical.chars',x['physical'],y['physical']['chars']),('provenance.raw',x['raw'],z['raw'])]:
  if a!=b:diffs.append([x['id'],k,a,b])
assert r['power']['passing']==str(power['passing_ordered_bootstrap_samples']) and r['power']['denominator']==str(power['all_ordered_bootstrap_samples']) and r['power']['reduced']==power['exact_probability']
groups=[]
for t in range(532900000,532900032):
 a={str(x['level']):x for x in r['rows'] if x['trial']==t};base=a['0']['corrected'][1];arms={}
 for level,x in a.items():
  z=pp[x['id']];arms[level]={'raw':x['raw'],'correction':[0,48],'corrected':x['corrected'],'truth':x['total'],'false_endpoints':x['false_endpoints'],'accepted_windows':x['windows'],'matched_post_increment':x['corrected'][1]-base,'venn_all':z['venn'],'venn_post':z['post']}
 groups.append({'trial':t,'language':a['0']['language'],'arms':arms})
doses={}
for dose in [0,5,10,20]:
 a=[x for x in r['rows'] if x['level']==dose];z=[pp[x['id']] for x in a];c=collections.Counter();cp=collections.Counter()
 for x in z:c.update({k:v for k,v in x['venn'].items()});cp.update({k:v for k,v in x['post'].items()})
 doses[str(dose)]={'packets':len(a),'accepted':sum(x['windows']>0 for x in a),'corrected_median':[statistics.median(x['corrected'][i] for x in a) for i in (0,1)],'truth_median':[statistics.median(x['total'][i] for x in a) for i in (0,1)],'false_post_median':statistics.median(x['false_endpoints'][1] for x in a),'false_post_max':max(x['false_endpoints'][1] for x in a),'venn_all':dict(sorted(c.items(),key=lambda kv:int(kv[0]))),'venn_post':dict(sorted(cp.items(),key=lambda kv:int(kv[0]))),'matched_post_increment_median':statistics.median(g['arms'][str(dose)]['matched_post_increment'] for g in groups)}
out={'packet_count':len(r['rows']),'groups':groups,'doses':doses,'power':r['power'],'comparison':{'fields':fields+['accepted_windows','physical.chars','provenance.raw'],'differences':diffs,'power_agrees':True},'venn_definition':{'1':'inherited four-gram with the same position-level source ancestry','2':'four-gram with shared added-copy ancestry, possibly mixed with inherited positions','4':'equal cross-body four-gram with different ancestry','8':'equal overlapping same-body four-gram with different ancestry','16':'false alignment at an accepted window position','32':'equal nonoverlapping same-body four-gram with different ancestry','64':'no support from any repeated four-gram or false alignment'}}
(G/'scientific.json').write_text(json.dumps(out,indent=2)+'\n')
(G/'scientific.md').write_text('# Independent numerical and provenance reconstruction\n\n'+f"Packets {out['packet_count']}; exact power {r['power']['passing']}/{r['power']['denominator']} = {r['power']['reduced']}; compared field discrepancies {len(diffs)}.\n\n"+'\n'.join(f"Dose {d}: {v['accepted']}/{v['packets']} accepted; corrected median {v['corrected_median']}; truth median {v['truth_median']}; paired post increment {v['matched_post_increment_median']}; post Venn {v['venn_post']}." for d,v in doses.items())+'\n')
print('groups',len(groups),'differences',len(diffs))
