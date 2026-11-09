"""Resolve the requested mixed-at-best-homogeneous decision by containment.

No raw Eye/parent input and no new solver are used. The numerical optimum
and its optimal release mask remain unknown; this does not manufacture one.
"""
from nc1227_common import *
from nc1227_engine import GROUPS

def main():
 clock('mixed_inclusion_proof');allrows=[r for k in GROUPS for r in read(R/f'EYE_{k}_1227.json')['rows']if r['pool']=='P_ALL'];lower=min(r['lower']for r in allrows if r['lower']is not None);upper=min(r['upper']for r in allrows if r['upper']is not None);best=next((k,r)for k in GROUPS for r in read(R/f'EYE_{k}_1227.json')['rows']if r['pool']=='P_ALL'and r['upper']==upper);kind,r=best
 assert kind=='TWO_CYCLE';key=r['key'];d,e=key['lens'];assert d+e==83 and 1<=d<=41;assert sorted(key['names'])==list(range(83))and len(r['V'])==upper
 modes=[[1,1,0,d,q%d,q%e,0,0]for q in key['q']];inverse=[key['names'].index(g)for g in range(83)];p=G/'outputs/mixed_upper_inclusion_witness.json';write(p,dict(inverse_naming=inverse,window_parameters=modes,V=r['V'],source=r['full_receipt'],meaning='Exact same structural assignment as the independently replayed Stage1 TWO_CYCLE witness, expressed in the mixed parameterization. Not an optimal mask.'))
 proof=['Identity and C83 translations are mixed affine mode with a=1.', 'D83 translations/reflections are mixed affine mode with a=1 or82.', 'C41_42 and every TWO_CYCLE split are mixed two-block mode; the homogeneous split is simply chosen in every window.', 'C27_28_28 is exactly mixed three-block mode.', 'MULTIPLY rotation on[1,82] is conjugate to scalar multiplication: coordinate0 maps to0, coordinate1+z maps to2^z mod83. The82powers of2are distinct.']
 assert len({pow(2,z,83)for z in range(82)})==82
 out=dict(utc=utc(),status='SAT_BY_MODEL_CONTAINMENT',numerical_k_star='UNKNOWN_STAGE1_TIME_LIMIT',k_star_interval=[lower,upper],pool='P_ALL (it contains P_S3, so the minimum over both pools is attained here)',search_call='NOT_RUN: numerical k_star and its optimal witness were not certified; no guessed budget substituted.',seconds=0,concrete_witness_at_upper=pin(p),inclusions=proof,argument='Every homogeneous feasible assignment is a mixed assignment after the stated coordinate change. Identity provides a finite assignment, so the least homogeneous cost is attained. Its winning assignment, whichever it is, proves mixed feasibility at that same least cost. The numerical cost remains unknown; this logical SAT statement is not an extra solver result, optimal mask or recovery authorization.',parents='The same existence implication holds for all eight copy-conjugate parents.',code=pin(Path(__file__)))
 dump('MIXED_AT_HOMOGENEOUS_MIN1227',out)
 (ROOT/'notes/REQUEST_DRAFT_1227.md').write_text('''# REQUEST_DRAFT_1227 — unsubmitted

No job has been submitted. Lane3 owns the job line.

No decoder gate or Eye R package is eligible: all fresh-source qualification is withheld because the Finnish volumes were already reserved, and no family has a qualified FIT_FEW result. No gate plants, gate nulls or fitted Eye R packets were generated.

The mixed decision at the best homogeneous minimum is SAT by containment, not by a second search. Its numerical budget is still unknown, within1..186. The saved TWO_CYCLE assignment gives a concrete mixed witness at186, but that mask is not claimed optimal. Do not submit a redundant feasibility job at an unknown minimum or replace the minimum with186.

A future recovery request requires a genuinely unreserved Finnish public source, a new pushed source/solver freeze, a powered fresh-source pilot, an exact qualifying minimum and optimal mask, then the standing four-plant/four-null owner gate. This draft authorizes no execution and changes no gate rule.
''')
 dump('REQUEST_DRAFT1227',dict(status='UNSUBMITTED_NO_ELIGIBLE_RECOVERY_PACKAGE',draft=pin(ROOT/'notes/REQUEST_DRAFT_1227.md'),job_submitted=False))
 print('Mixed at unknown homogeneous minimum: SAT by containment; numeric interval',lower,upper,flush=True)
if __name__=='__main__':main()
