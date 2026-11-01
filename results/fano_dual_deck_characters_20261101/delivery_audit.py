"""Administrative static closeout only. Does not repair or rerun science."""
import ast
import json
from runtime import ROOT,FIELDS,FEES,FIXED,entry,clock,write,digest,totals

if __name__=='__main__':
    entry();clock('delivery:before:audit')
    frozen=json.loads((ROOT/'FREEZE.json').read_bytes())
    source_checks={name:digest((ROOT/name).read_bytes())==record for name,record in frozen['sources'].items()}
    assert all(source_checks.values()),'frozen source changed'
    controls=json.loads((ROOT/'CONTROLS.json').read_bytes())
    consumed=[r['name'] for r in controls['routes']]
    # Explicit audit of the actual call sites, rather than trusting status PASS.
    tree=ast.parse((ROOT/'controls.py').read_text())
    empty_calls=[n for n in ast.walk(tree) if isinstance(n,ast.Call) and isinstance(n.func,ast.Name)
        and n.func.id=='consume' and n.args and isinstance(n.args[0],ast.Constant)
        and n.args[0].value in ('empty_domain','cap0')]
    assert not empty_calls and not any(n in consumed for n in ('empty_domain','cap0'))
    components=[];max_cpu_ratio=0;max_nodes=0;stream_bytes=0
    for label in ('cold_a','cold_b','mutant1','mutant2','main_a','main_b'):
        meters=json.loads((ROOT/'generated'/label/'meters.json').read_bytes())
        assert len(meters)==10
        for m in meters:
            assert m['status']=='COMPLETE' and m['measured_cpu']<=m['charged']['cpu']
            max_cpu_ratio=max(max_cpu_ratio,m['measured_cpu']/m['charged']['cpu'])
            max_nodes=max(max_nodes,m.get('scalar_nodes',0))
        rec=json.loads((ROOT/(label.upper()+'.json')).read_bytes())
        assert rec['C']['ok'] and len(rec['seal'])==9
        stream_bytes+=sum(v['bytes'] for v in rec['seal'].values())
        components.append({'catalogue':label,'components':meters,'C':rec['C']})
    children=[json.loads(s) for s in (ROOT/'CHILDREN.jsonl').read_text().splitlines()]
    assert all(c['collected'] for c in children)
    fees=totals(6)
    result={'status':'REQUIRED_CONTROL_FAILURE_DISCOVERED_AFTER_NUMERICAL_MAINS',
      'frozen_sources_unchanged':source_checks,
      'failure':{'required':'empty-domain and genuine cap0 INCOMPLETE through complete production report/parser/C consumer',
        'actual':'literal empty report assertion and genuine zero-constructor cap boundary, both written; neither consumed by parser/C',
        'evidence':'controls.py:54-57;19 consume routes exclude empty_domain and cap0',
        'C_boundary_support':'C.expected always reconstructs the728-row complete domain; no empty/incomplete semantic branch',
        'causal_limit':'CONTROLS PASS and MAIN_AUTHORIZATION PASS were too broad; preserve them as historical receipts, do not treat as valid complete gate',
        'stop':'No required-gate repair/reseal/retry/domain reduction/additional science. Both mains numerical-only, no compliant-main/screen/cadence credit'},
      'executed':{'full_catalogues':6,'physical_rows':6*728,'source_events':6*712,'epsilon_rows':6*8,
        'matrix_rows_per_catalogue':672,'path_rows_per_catalogue':56,'C_full_acceptances':6,
        'report_consumers':19,'semantic_consumers':17,'syntax_only_consumers':2,
        'cold_and_main_byte_semantic_comparisons':2,'streams_per_comparison':9},
      'not_executed':['empty-domain complete pipeline/parser/C control','genuine cap0 complete pipeline/parser/C control',
        'any repaired control or scientific retry','any follow-up or Eye run'],
      'component_fee_audit':components,'maximum_component_cpu_fraction':max_cpu_ratio,
      'maximum_observed_scalar_nodes':max_nodes,'sealed_stream_bytes_six_catalogues':stream_bytes,
      'charged_actual_plus_fixed':dict(zip(FIELDS,fees)),
      'strict_reserve_authorization':dict(zip(FIELDS,totals(16))),
      'eight_reserves':'STILL_UNUSED','supervised_children_before_this_child_collection':len(children),
      'measured_child_cpu_before_this_child_collection':sum(c['child_cpu'] for c in children),
      'input_scope_qualification':'Initial filename-only rg inventory under scripts/notes/results was broader than exact allowlist; no private/raw/truth/other-running-lane content opened; later content reads exact allowlisted paths',
      'utc':clock('delivery:checkpoint:audit')}
    write(ROOT/'FINAL_AUDIT.json',result)
    print(json.dumps({'status':result['status'],'fees':result['charged_actual_plus_fixed'],
          'catalogues':6,'max_nodes':max_nodes,'components_within_frozen_fees':True}))
