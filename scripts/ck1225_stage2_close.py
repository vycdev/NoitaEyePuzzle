"""Seal exact transport scope, parent equivalence and decoder eligibility."""
from ck1225_transport import *
def main():
    clock('stage2_done');old=read(R/'TRANSPORT_HOMOGENEOUS1225.json');validation=read(R/'VALIDATION1225.json');vv={r['group']:r for r in validation['rows']};factored=read(R/('REFINED_FACTOR_COUNTS1225.json'if (R/'REFINED_FACTOR_COUNTS1225.json').exists()else'FACTOR_COUNTS1225.json'));ff={r['group']:r for r in factored['rows']}
    groups={'ISO_SHIFT':'C83','ISO_SQUARE':'C83','ISO_REFLECT':'D83','ISO_CYCLE41_42':'C41_42','ISO_CYCLE27_28_28':'C27_28_28','ISO_TRIANGLE':'C83','CARRY_BUTTERFLY':'IDENTITY','CARRY_SWAP':'IDENTITY','COPYSPAN2_SHIFT':'C83','COPYSPAN2_MULTIPLY':'MULTIPLY','COPYSPAN2_CYCLE':'TWO_CYCLE'}
    rows=[]
    for r in old['rows']:
        group=groups[r['family']];v=vv[group];plants=ff[group]if group in ff else v['plants']
        assert v['pilot']['status']=='PASS' and plants['total']==200,(group,v,plants)
        rows.append(dict(family=r['family'],group=group,Eye=r['Eye'],parents=r['parents'],plants=plants,pilot=v['pilot']))
    target=read(ROOT/'results/marathon109_1222_20261109/ISOTARGET_RESULT1222.json');eye=[{int(g):h for g,h in r['mapping'].items()}for r in target['maps']]
    conjugacies=[]
    for i,p in enumerate(read(ROOT/'results/copyspan_1221_20261109/DIRECT_PARENTS1221.json')['rows']):
        mm=mapset(read(ROOT/p['packet']['path'])['ct']);pi=p['certificate']['permutation'];assert sorted(pi)==list(range(83))
        exact=mm==eye;conjugate=all({pi[g]:pi[h]for g,h in m.items()}==v for m,v in zip(eye,mm));assert exact or conjugate
        conjugacies.append(dict(parent=i,packet=p['packet'],exact_maps=exact,common_glyph_conjugacy=conjugate,permutation=pi,consequence='Under free naming the complete set of numeric transport assignments is identical to the Eye set, for homogeneous families and mixed unions.'))
    dump('PARENT_TRANSPORT_EQUIVALENCE1225',dict(status='PASS',rows=conjugacies))
    mixed=read(R/'MIXED_ACTUAL_UNION1225.json')
    mixed['scope']='Each window independently chooses a translation, scalar multiplier, reflection, arbitrary power of a split1..41two-block rotation, or27/28/28power, all under one common free naming. This includes all requested public families and allows mixtures.'
    mixed['parents']='Same full assignment set by verified common conjugacy; no duplicate solver calls.'
    mixed['plant_controls']=dict(known_legal=200,scope='First200fresh translation-law plants are also valid in this mixed union. Their complete known transports and naming provide exact membership witnesses; the free-naming mixed-union cardinality is NOT computed.',exact_assignment_count='UNKNOWN_STAGE2_TIME_LIMIT')
    out=dict(utc=utc(),equation='For every certified windoww and offsett: invsigma(ct[j,u+t]) = T_w(invsigma(ct[i,s+t])). EachT_wis independent; one common arbitraryS83 naming. No transport is attached to a source position and no map is extended across a non-copy cell.',rows=rows,union_of_homogeneous_families=dict(status='GROUP_EXCLUDED',Eye_admissible_count=0,Eye_assignment_bits='-inf',parents_admissible_count=[0]*8,proof='A union of empty homogeneous-family assignment sets is empty.'),mixed_group_union=mixed,broader_affine_envelope=read(R/'MIXED_UNION1225.json'),scope='Exact exclusions concern the stated whole-window map equation and homogeneous public cyclic/dihedral/identity transport families only. The mixed-window union remains UNKNOWN unless its finite solver returns complete INFEASIBLE. GeneralS83transports and hosts without this static-map law are not excluded.',eligible_homogeneous_decoders=[],stage3=dict(status='NOT_ENTERED_NO_SURVIVING_NAMED_FAMILY',pilots=0,gates=0,fitted_Eye_R_calls=0,seconds=0),EYE_CONTRAST=False,protocol_corrections=['Initial cheap square-only fault pilot was unpowered and generated after exploratory positive draws; preserved without gate credit. Fresh complete fault pilots precede the new validation panels.','The V_FREE novelty detail was corrected from the published Git model; no1223generated/result access beyond reservations.','Factored exact counting refines preliminary enumeration-budget UNKNOWN results without changing any sealed source or Eye output.'])
    out['unresolved_positive_cardinalities']={r['group']:r['plants']['total']-r['plants']['exact_counts']for r in rows if r['plants']['exact_counts']<r['plants']['total']}
    if mixed['status']=='UNKNOWN' or out['unresolved_positive_cardinalities']:out['external_blocker']='Stage2 45minute time limit: mixed-union decision/cardinality and the explicitly listed large positive-control cardinalities remain UNKNOWN. Every positive has a complete legal membership witness. No claim of whole mixed-line retirement.'
    dump('TRANSPORT1225',out);dump('STAGE2_1225',dict(utc=utc(),seconds_from_task_start=clock('stage2_checkpoint'),named_families=11,Eye_admissible=0,parents=8,positive_groups=7,fresh_positive_cases=1400,fresh_fault_cases=280,mixed_status=mixed['status'],stage3_skipped=True));checkpoint('stage2 TRANSPORT1225 exact named-family exclusions and scoped mixed result');pushed('TRANSPORT1225')
if __name__=='__main__':main()
