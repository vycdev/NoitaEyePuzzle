import json,sys,datetime
from pathlib import Path
import study530 as s
P=Path(__file__).resolve().parent
src=Path('/Users/vycdev/code/NoitaEyePuzzle-lane8/results/coset_finite_cycle_certificates_20261029/TARGET.json')
x=json.loads(src.read_text()); edges=x['certificate']['edges']; components=x['certificate']['components']; arrows=set()
for a,b,e,i,j,z in edges: arrows.update(((j,a,z),(i,b,z)))
for c in components:
 for w in c['eliminations'].values():
  if w['kind']=='outputs': arrows.update((tuple(w['a']),tuple(w['b'])))
m=tuple(tuple(sorted((a,z) for i,a,z in arrows if i==j)) for j in range(4))
ind={frozenset(v[1] for v in c[0] if v[0]=='s'):list(s.spec_component(c,83)) for c in s.comps(m)}
hist={frozenset(map(int,c['paths'])):c['admissible'] for c in components}
missing=[sorted(k) for k in hist.keys()-ind.keys()]; extra=[sorted(k) for k in ind.keys()-hist.keys()]
matched=sum(ind[k]==hist[k] for k in hist.keys() & ind.keys())
r={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'arrow_counts':[len(a) for a in m],'historical_components':len(hist),'reconstructed_components':len(ind),'matching_spectra':matched,'missing_component_identities':missing,'extra_component_identities':extra,'spectrum_mismatches':[sorted(k) for k in hist.keys() & ind.keys() if ind[k]!=hist[k]],'scope':'Uses 81 certificate-derived arrows, not the complete original maps; matching is conditional and cannot certify remaining full spectra.'}
out=Path(sys.argv[1]) if len(sys.argv)>1 else P/'PARTIAL_SPECTRUM.json';out.write_text(json.dumps(r,sort_keys=True,indent=2)+'\n')
