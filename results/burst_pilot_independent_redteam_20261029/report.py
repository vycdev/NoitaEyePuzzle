import json,sys,pathlib,math
p=pathlib.Path(sys.argv[1]); out=pathlib.Path(sys.argv[2]);r=json.loads(p.read_text()); status=sys.argv[3]
lines=['# Burst-score synthetic measurement', '',f'Status: {status}.',f"Groups per truth: {r['n']}; AUC denominator: {r['denominator']}; ties: {r['ties']}.",'']
for i,name in enumerate(('S1','S2')):
 point=r['auc'][i];key='S1' if not i else 'S2_refit';ci=r['intervals'].get(key)
 if point<=.75: projection='NO FINITE COUNT under the plug-in effect'
 elif ci and ci[0]<point:projection=f"about {math.ceil(r['n']*((point-ci[0])/(point-.75))**2)} groups per reader under 1/sqrt(n) scaling"
 else:projection='not estimable from this interval'
 lines.append(f'{name}: AUC {point:.9f}; central 95% group interval {ci}; conditional projection: {projection}.')
lines+=['',f"S2 fixed-score interval: {r['intervals'].get('S2_fixed')}. Bootstrap resamples the same matched groups within language, 2,000 draws, and refits S2 with multiplicities while retaining original folds. Projection is conditional and optimistic with 32 groups and changing training sizes; the .75 point gate differs from a lower-bound target.",'','Per-reader scores and burst histograms, folds, and ties are in the accompanying machine-readable table. Nulls have no uniformity or mixing certificate. No Eye data or readable-text search.']
out.write_text('\n'.join(lines)+'\n')
