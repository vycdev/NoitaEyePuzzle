import json,pathlib,math
R=pathlib.Path(__file__).resolve().parent
P=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/support_lateness_tradeoff_20261030')
ours=json.loads((R/'DERIVED.json').read_text()); lookup={(x['N'],x['A'],i%6):x for i,x in enumerate(ours)}
rows={}
with (P/'LEGAL_TOY_CELLS.jsonl').open() as f:
 for line in f:
  x=json.loads(line)
  if x['N'] in (6,7) and x['A'] in (2,3):
   k=(x['N'],x['A'],x['arm']); assert k not in rows;rows[k]=x
assert set(rows)==set(lookup)
summary=json.loads((P/'STAGE2_LEGAL.json').read_text()); keys={(x['N'],x['A']):x['keys'] for x in summary['legal_keys_by_size'] if x['N'] in (6,7) and x['A'] in (2,3)}
issues=[]; comparisons=0; maxdiff=0
for k,x in lookup.items():
 y=rows[k]
 for label,a,b in [('keys',x['retained'],y['keys']),('stage2_keys',x['retained'],keys[k[:2]]),('draws',x['draws'],y['exact_draws']),('support',x['support_mean'],y['support']),('rho2',x['rho2'],y['rho2']),('E2of8',x['pooled_early_ratio'],y['E2of8']),('aligned_probability',x['aligned']/x['draws'],y['aligned_probability']),('aligned_support',sum(i*p for i,p in enumerate(x['aligned_support_pmf'])) if x['aligned_support_pmf'] else None,y['aligned_support']),('aligned_rho2',x['aligned_rho2'],y['aligned_rho2'])]+[(f'pmf{i}',v,y['support_pmf'][i]) for i,v in enumerate(x['support_pmf'])]+[(f'pmf{i}',0,y['support_pmf'][i]) for i in range(6,len(y['support_pmf']))]:
  comparisons+=1
  if a is None or b is None:
   if a!=b: issues.append([k,label,a,b])
  else:
   diff=abs(a-b);maxdiff=max(maxdiff,diff)
   if diff>1e-12:issues.append([k,label,a,b])
out={'cells':len(rows),'comparisons':comparisons,'max_absolute_difference':maxdiff,'issues':issues,'status':'MATCH' if not issues else 'DISCREPANCY'}
(R/'COMPARISON.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
