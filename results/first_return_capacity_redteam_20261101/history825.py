print('ENTRY825_HISTORY',flush=True)
import faulthandler
faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import runtime825 as R
import json

R.checkpoint('historical_comparison','before')
assert (R.HERE/'REBUILD_COMPARISON.json').exists()
assert all(json.loads((R.HERE/'REBUILD_COMPARISON.json').read_text())['exact_byte_matches'].values())
H=R.ROOT/'results/first_return_alphabet_capacity_20261101'
graph=json.loads((H/'GRAPH.json').read_text())
if '--inspect' in sys.argv:
    print(json.dumps({k:{'type':type(v).__name__,'size':len(v) if hasattr(v,'__len__') else None,
                    'sample':v[:2] if isinstance(v,list) and k!='maps' else v if not isinstance(v,(list,dict)) else None}
                      for k,v in graph.items()},sort_keys=True))
else:
    import observer_a as A
    import observer_b as B
    import production as P
    own=json.loads((R.GEN/'primary/OBJECT.json').read_text())
    native=own['domains'][-1]
    projected=dict(N=83,p=101,maps=native['maps'],pairs=[])
    for left,right,hits in native['pairs']:
        origin=hits[0] if hits else -1
        target=native['maps'][left-1][origin] if hits else -1
        projected['pairs'].append([left,right,origin,target])
    raw=(H/'CERTIFICATE.json').read_bytes()
    certificate=json.loads(raw)
    final=json.loads((H/'FINAL_DECISION.json').read_text())
    original=json.loads((H/'NATIVE.json').read_text())
    report=(H/'FINAL_REPORT.md').read_text()
    summary=final['summary']
    expected=dict(L=42,U=52,N=83,p=101,edges=sum(bool(r[2]) for r in native['pairs']),
        map_states=8300,pairs=4950,pair_state_comparisons=410850,capped=True,
        roundtrip_words=own['inverse']['words'],roundtrip_symbols=own['inverse']['symbols'],
        status='THRESHOLD_CERTIFIED/BOUNDS_ONLY',threshold27='YES',threshold30='YES')
    checks={
        'all_8300_native_map_values':graph['maps']==native['maps'],
        'all_4950_edge_and_absent_records':graph['pairs']==projected['pairs'],
        'complete_named_graph_semantics':graph==projected,
        'complete_named_graph_bytes':(H/'GRAPH.json').read_bytes()==P.packed(projected),
        'candidate_unchanged_after_seals':R.pin(H/'CERTIFICATE.json')['sha256']==json.loads((R.HERE/'CANDIDATE_INPUT.json').read_text())['sha256'],
        'candidate_both_parsers':A.parse_candidate(raw.decode())==B.parse_candidate(raw.decode())==own['certificate'],
        'candidate_checks_both':A.check(native,own['certificate'])==B.check(native,own['certificate'])==(42,52),
        'final_summary_fields':all(summary[k]==v for k,v in expected.items()),
        'final_errors_empty':final['errors']==[],
        'summary_graph_hash':summary['graph_sha256']==P.sha(P.packed(projected['pairs'])),
        'summary_maps_hash':summary['maps_sha256']==P.sha(P.packed(projected['maps'])),
        'summary_labels_hash':summary['labels_sha256']==P.sha(P.packed(list(range(83)))),
        'summary_candidate_hash':summary['certificate_sha256']==R.pin(H/'CERTIFICATE.json')['sha256'],
        'report_parser':json.loads(report.split('```json\n',1)[1].split('\n```',1)[0])==final,
        'original_capped_bounds_preserved':original['detail']['summary']['L']==42 and original['detail']['summary']['U']==53 and original['detail']['summary']['capped'] is True,
        'no_exact_claim':summary['L']<summary['U'] and certificate['capped'] is True and summary['status']=='THRESHOLD_CERTIFIED/BOUNDS_ONLY',
    }
    inputs={name:R.pin(H/name) for name in ('GRAPH.json','CERTIFICATE.json','FINAL_DECISION.json','FINAL_REPORT.md','NATIVE.json')}
    result=dict(utc=R.utc(),checks=checks,inputs=inputs,independent_outputs_sealed_before_access=True,
         status='REPLICATION_COMPLETE' if all(checks.values()) else 'SCIENTIFIC_DISCREPANCY_STOP',
         source_opened=True,source_reason='Attribution only: core821 summary graph_sha256 hashes named_pairs, not GRAPH.json file bytes; see retained attempt1.',
         production_science_changed=False,ignored_tree_opened=False,graph_bytes=R.pin(H/'GRAPH.json')['bytes'],
         comparisons=dict(map_values=8300,pairs=4950,pair_states=410850,edges=162,absent=4788),
         original_search=dict(lower=42,upper=53,capped=True,nodes=original['detail']['summary']['nodes']),
         compact_certificate=dict(lower=42,upper=52,capped=True,exact_optimum='UNKNOWN'))
    R.write(R.HERE/'HISTORICAL_COMPARISON.json',result)
    assert all(checks.values()), 'SCIENTIFIC_DISCREPANCY_STOP; do not repair/regrade'
    summary_own=dict(status='REPLICATION_COMPLETE',p=101,n=83,vertices=100,
        map_values=8300,pairs=4950,pair_state_comparisons=410850,edges=162,absent_pairs=4788,
        lower=42,upper=52,threshold27='YES',threshold30='YES',exact_alpha='UNKNOWN',
        inverse=own['inverse'],full_catalogues=4,total_full_words=386968,total_full_symbols=1146912,
        tiny=own['tiny'],faults_detected=18,legal_controls=2,parser_fault_inputs=3,
        failed_pre_pilot_attempts=1,post_pilot_scientific_repairs=0,
        retained_comparison_adapter_failures=1,eye_access=False,readable_eye_text=False)
    R.write(R.HERE/'SUMMARY.json',summary_own)
R.checkpoint('historical_comparison','after')
