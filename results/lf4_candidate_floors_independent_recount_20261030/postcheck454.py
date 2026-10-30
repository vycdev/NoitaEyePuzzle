"""Post-seal checks addressing rehearsal coverage gaps; no producer reducer imports."""
import copy,json,pathlib,sys
from recount import structure,maps
from report454 import candidate

def edge(i,j,S):
 f={a:b for a,b in zip(S[i],S[j])};return dict(i=i,j=j,start=0,end=25,other_start=0,other_end=25,offset=0,length=25,arrows=[list(v) for v in sorted(f.items())])
S=[list(range(25)) for i in range(9)];H=[edge(i,j,S) for i,j in [(0,1),(1,2),(0,2),(3,4),(4,5),(3,5)]];m=maps(S,H);m[-1]={i:(i+1)%25 for i in range(25)};z=structure(S,H,override=m);assert z['triangle_agreements']==25 and z['triangle_failures']>0 and not z['hits']['triangle_agreements']
d=pathlib.Path(sys.argv[1]);rows=json.loads((d/'metrics_256.json').read_text());tc7=[x for x in map(json.loads,(pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane6/results/lf4_core_strength_dose_curve_20261030/generated/main_scores.jsonl')).open()) if x['id']=='TC7'];bad=copy.deepcopy(rows);next(x for x in bad if x['id']=='TC5')['E8']=None
assert candidate(bad,tc7)['gates']['TC5']['E8'] # detected missing-value guard defect
print(json.dumps({'valid_triangle_plus_conflicting_triangle_veto':'PASS','frozen_candidate_renderer_missing_E8_veto':'DEFECT','actual_selected_missing_E8':sum(x['E8'] is None for x in rows if not x['control']),'phase':'post-exposure'},indent=2))
