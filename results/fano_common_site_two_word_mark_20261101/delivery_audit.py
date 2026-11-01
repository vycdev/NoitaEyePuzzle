"""Delivery-only audit of retained code/outputs; no group or physical generation.
This is NOT a protocol repair and supplies no retroactive authorization.
"""
from pathlib import Path
import ast,json
from runtime import ROOT,entry,clock,write,sha,parse,UNIT,FIXED
import accounting_check

def main():
    entry();clock('delivery_static_audit');frozen=parse((ROOT/'FROZEN_FILES.json').read_bytes())
    unchanged={p:sha((ROOT/p).read_bytes())==h for p,h in frozen['files'].items()};assert all(unchanged.values())
    # Scope regression in a TASK-LOCAL generated copy of the frozen static
    # checker inputs. No scientific program or outcome is executed or repaired.
    target=ROOT/'generated/static_binding_mutant';assert not target.exists();target.mkdir()
    source_names=['runtime.py','route_a.py','route_b.py','catalog.py','check_c.py','worker.py','controls.py','compare.py','pilot.py','supervise.py','accounting_check.py']
    for name in source_names:
        source=(ROOT/name).read_text()
        if name=='worker.py':
            assert source.count('c=check_c.consume(data,mode,receipt)')==1
            source=source.replace('c=check_c.consume(data,mode,receipt)','result=check_c.consume(data,mode,receipt)')
        (target/name).write_text(source)
    old=accounting_check.D
    try:
        accounting_check.D=target
        try:result=accounting_check.check()
        except AssertionError:accepted=False;result={'status':'STATIC_REJECT'}
        else:accepted=True
    finally:accounting_check.D=old
    worker=ast.parse((target/'worker.py').read_text())
    consumer=next(n for n in worker.body if isinstance(n,ast.FunctionDef) and n.name=='consumer')
    local={n.id for n in ast.walk(consumer) if isinstance(n,ast.Name) and isinstance(n.ctx,ast.Store)}
    assert 'c' not in local and any(isinstance(n,ast.Name) and n.id=='c' and isinstance(n.ctx,ast.Load) for n in ast.walk(consumer))
    # Frozen checker only compares per-component occurrences/coordinates/scalars.
    # There is no per-component byte derivation or fee[i==3] assertion.
    checker=(ROOT/'accounting_check.py').read_text()
    loop=checker[checker.index('for key in fees:'):checker.index('# Report <10MB')]
    byte_derived='fees[key][3]' in loop
    base=parse((ROOT/'generated/mainA/report.json').read_bytes())
    i,j=base['selection'];u=base['group'][i][2];v=base['group'][j][2]
    witness={'ids':[i,j],'u':u,'v':v,'point_mask':base['atlas']['point/id'][i*168+j][6],
       'plane_mask':base['atlas']['plane/id'][i*168+j][6],
       'counts':base['observer']['selected_counts'],'clock':base['atlas']['point/id'][i*168+j][8],
       'individual_characters':[[base['single'][k][1].bit_count()+base['single'][k][3],base['single'][k][2].bit_count()+base['single'][k][3]] for k in (i,j)]}
    fail=accepted or not byte_derived
    result={'status':'USEFUL_PARTIAL_REQUIRED_STATIC_AUDIT_FAILURE_AFTER_NUMERICAL_MAINS' if fail else 'AUDIT_PASS',
      'frozen_files_unchanged':unchanged,'undefined_local_C_mutant_accepted':accepted,
      'mutant_static_result':result['status'],'per_component_byte_derivation_present':byte_derived,
      'explanation':'whole-file union binding check accepts undefined local c in consumer because run binds another c; per-component checker verifies only fields0,1,2 and omits field3 byte bounds',
      'numerical_science':'six complete catalogues, controls and both whole-stream comparisons retained; no compliant-main/whole-task credit',
      'stop_rule':'no scientific repair/retry/reseal or additional science after discovery',
      'witness':witness,'charged_six_plus_fixed':[FIXED[k]+6*UNIT[k] for k in range(5)],
      'eight_reserves':'unused; no refund or cap expansion',
      'admin_launch_error':'wrong-year path before M2 entry retained separately; no M2 scientific child/output existed for that invocation',
      'admin_python':'scientific and supervised static work use754bootstrap; a standard-library file-edit command and artifact checker used absolute isolated ownerPython directly, charged in fixed work'}
    write(ROOT/'FINAL_AUDIT.json',result)
    clock('delivery_static_audit',True)
if __name__=='__main__':main()
