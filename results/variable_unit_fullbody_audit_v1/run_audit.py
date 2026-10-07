import hashlib, importlib.util, json, pathlib, sys
root = pathlib.Path.cwd()
audit = root/'results/variable_unit_fullbody_audit_v1'
gate_path = root/'results/variable_unit_fullbody_gate_v1/gate.py'
pinned = (audit/'SOURCE_PIN.sha256').read_text().strip()
actual = hashlib.sha256(gate_path.read_bytes()).hexdigest()
if actual != pinned:
    raise SystemExit(f'SOURCE_DRIFT before execution: {actual} != {pinned}')
spec = importlib.util.spec_from_file_location('pinned_gate', gate_path)
module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
sys.path.insert(0, str(audit))
from oracle import CASES, scalar_starts
counts = {'rows':0,'source_starts_compared':0,'exact_bitset_agreements':0,'accepted_cases':0,'rejected_cases':0,'full_shared_assignment_starts_checked':0}
for body, source, width, assignments in CASES:
    gate = module.PlacementGate([body],[source],width)
    for assn in assignments:
        if any(not isinstance(v,str) or not 1 <= len(v) <= width for v in assn.values()):
            got = gate.allowed(assn)
            assert got is False, ('malformed should reject', body, source, assn)
            assert gate.start_mask(0,assn) == 0, ('malformed direct mask', assn)
            counts['rejected_cases'] += 1
        else:
            expected = scalar_starts(body,source,width,assn)
            actual_bits = gate.start_mask(0,assn)
            actual_starts = [p for p in range(len(source)+1) if actual_bits & (1<<p)]
            assert actual_starts == expected, ('bitset mismatch', body,source,width,assn,expected,actual_starts)
            counts['source_starts_compared'] += len(source)+1
            counts['exact_bitset_agreements'] += 1
            ok = gate.allowed(assn)
            assert ok == bool(expected), ('allowed mismatch',assn,expected,ok)
            counts['accepted_cases' if ok else 'rejected_cases'] += 1
            counts['rows'] += 1
# Exhaustively compare relaxed starts with true shared-label assignments for fixed menu.
def shared_true_starts(body, source, width):
    true = set()
    def walk(i, p, env, first):
        if i == len(body):
            true.add(first); return
        label = body[i]
        choices = (env[label],) if label in env else tuple(source[p:p+n] for n in range(1,width+1) if p+n <= len(source))
        for unit in choices:
            if p+len(unit) <= len(source) and source.startswith(unit,p):
                fresh = label not in env
                if fresh: env[label] = unit
                walk(i+1,p+len(unit),env,first)
                if fresh: del env[label]
    for start in range(len(source)+1):
        walk(0,start,{},start)
    return true
for body,source,width,_ in CASES:
    gate = module.PlacementGate([body],[source],width)
    relaxed = gate.start_mask(0,{})
    full = shared_true_starts(body,source,width)
    assert all(relaxed & (1<<p) for p in full), ('unsound shared-key rejection',body,source,full)
    counts['full_shared_assignment_starts_checked'] += len(full)
# Specific overlapping occurrence check: starts are 0,1,2,3 for 'a' in 'aaaa'.
g = module.PlacementGate([(0,)],['aaaa'],3)
assert [p for p in range(5) if g.start_mask(0,{0:'a'}) & (1<<p)] == [0,1,2,3]
# Cache order: an invalid irrelevant value is globally rejected and cannot cache; a valid irrelevant key is projected away.
g = module.PlacementGate([(0,)],['abc'],3)
assert g.allowed({88:''}) is False
assert not g.cached[0]
assert g.allowed({0:'a'}) is True
before = dict(g.metrics)
assert g.allowed({0:'a',88:'z'}) is True
assert g.metrics['cache_hits'] == before['cache_hits'] + 1
assert g.metrics['body_evaluations'] == before['body_evaluations']
# Stable source pin after execution.
after = hashlib.sha256(gate_path.read_bytes()).hexdigest()
assert after == pinned, f'SOURCE_DRIFT after execution: {after} != {pinned}'
(audit/'EXECUTION.json').write_text(json.dumps({'sha256':pinned,'counts':counts,'cache_metrics':g.metrics,'source_pin_rechecked':after},indent=2)+'\n')
print(json.dumps({'sha256':pinned,'counts':counts,'cache_metrics':g.metrics},indent=2))
