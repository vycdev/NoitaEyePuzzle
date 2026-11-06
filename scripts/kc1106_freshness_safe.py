"""Fail-closed metadata filter repair; no protected scientific content reads."""
from kc1106_common import *
from kc1106_stage0 import STEPS,DENY
def safe_metadata_path(p):
    if len(Path(p).parts)!=3 or any(v in p.lower() for v in DENY):return False
    protected=bool(re.search(r'(?<!\d)(1104|1105)(?!\d)',p)) or any(v in p.lower() for v in ['deckdomain','lettertick','dd1104','lt1105'])
    return not protected or bool(re.fullmatch(r'RESERVATIONS110[45]\.json',Path(p).name))
def build_safe_audit():
    tree=ast.parse((ROOT/'scripts/an1063_stage0.py').read_text());node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='audit')
    candidates=[n for n in ast.walk(node) if isinstance(n,ast.If) and any(isinstance(b,ast.Continue) for b in n.body) and any(isinstance(v,ast.Name) and v.id=='DENY' for v in ast.walk(n.test))]
    assert len(candidates)==1,'Upstream filter shape changed: refuse content audit'
    candidates[0].test=ast.UnaryOp(op=ast.Not(),operand=ast.Call(func=ast.Name(id='safe_metadata_path',ctx=ast.Load()),args=[ast.Name(id='p',ctx=ast.Load())],keywords=[]))
    lists=[n for n in ast.walk(node) if isinstance(n,ast.List) and {'"used_ids"','"reserved_or_used_book_ids"'}<={v.value for v in n.elts if isinstance(v,ast.Constant) and isinstance(v.value,str)}]
    assert len(lists)==1
    ix=next(i for i,v in enumerate(lists[0].elts) if isinstance(v,ast.Constant) and v.value=='"reserved_or_used_book_ids"')
    lists[0].elts[ix+1:ix+1]=[ast.Constant(value='-e'),ast.Constant(value='"books"')]
    ns=dict(globals());exec(compile(ast.fix_missing_locations(ast.Module(body=[node],type_ignores=[])),'structural_safe_metadata1106','exec'),ns)
    return ns['audit']
def main():
    clock('stage6_corrected_metadata_audit_before')
    cases={
        'results/deckdomain_1104_20261106/RESERVATIONS1104.json':True,
        'results/lettertick_1105_20261106/RESERVATIONS1105.json':True,
        'results/deckdomain_1104_20261106/PINS1104.json':False,
        'results/deckdomain_1104_20261106/PRESERVATION1104.json':False,
        'results/deckdomain_1104_20261106/SOURCE_USAGE1104.json':False,
        'results/lettertick_1105_20261106/CATALOGUE_FREEZE1105.json':False,
        'results/lettertick_1105_20261106/PRICE_FREEZE1105.json':False,
        'results/lt1105/PINS.json':False,
        'results/DECKDOMAIN/FREEZE.json':False,
        'results/dd1104/RESERVATIONS9999.json':False,
        'results/m69_queue_1082/RESERVATIONS1082.json':False,
        'results/tolerant_bound_1006/RESERVATIONS1006.json':False,
        'results/tt1015/PINS1015.json':False,
        'results/x/generated/BOOKS1100.json':False,
        'results/paritydeck_1086_20261105/development_SOURCE1086.json':True,
        'results/unarydeath_1100_20261106/RESERVATIONS1100.json':True}
    assert all(safe_metadata_path(p)==want for p,want in cases.items())
    audit=build_safe_audit()
    original=read(G/'freshness_1106_inventory.json')
    incident=[r for r in original['files'] if not safe_metadata_path(r['path'])]
    write(R/'INPUT_SCOPE_INCIDENT1106.json',dict(status='INPUT_SCOPE_CONTROL_FAIL',initial_inventory=pin(G/'freshness_1106_inventory.json'),observations=incident,distinct_paths=sorted({r['path'] for r in incident}),cause='Stage0 attempted an exact text replacement of an ast.unparse predicate. It did not match and there was no assertion that the replacement occurred. Thus six non-reservation1104/1105metadata paths were automatically processed by the freshness ID/hash walker.',scope='No protected code or raw input was imported into the puzzle solver. The assistant did not inspect the six metadata contents. Automatic processing still violated the allowlist. No output/gate/novelty credit is claimed; synthetic numerical measurements are retained as diagnostics only. No Eye read/hash/fit occurred.',original_records_preserved=True,repair='AST predicate replacement with an asserted single structural match, plus16path tests. Corrected audit excludes forbidden paths before grep or blob reads. No frozen source, key, input or result is reselected or regraded.'))
    inv=audit('1106_strict')
    strict=read(G/'freshness_1106_strict_inventory.json');assert all(safe_metadata_path(r['path']) for r in strict['files'])
    write(R/'FRESHNESS_SUPPLEMENT1106.json',dict(status='CORRECTED_AUDIT_PASS_ORIGINAL_SCOPE_FAIL',path_tests=cases,audit={k:v for k,v in inv.items() if k not in ['ids','hashes']},initial_incident=pin(R/'INPUT_SCOPE_INCIDENT1106.json'),no_new_source_draw=True,original_reservations_unchanged=True,qualification='Corrected informational metadata audit only; does not erase the original input-scope failure or retroactively qualify a clean campaign.'))
    write(R/'KCLASS_CONTROL_VERDICT1106.json',dict(verdict='KCLASS_CONTROL_FAIL',numerical_inversion_controls='PASS',input_scope_control='FAIL',artifact_preservation='Logger path collision repaired with all original bytes/receipts preserved',owner_gate_credit=0,Eye_calls=0,reason='The original metadata scope filter silently failed. Numerical synthetic measurements remain diagnostic; no fresh qualification or actual-input claim survives the scope failure.'))
    clock('stage6_corrected_metadata_audit_complete',initial_bad_observations=len(incident),initial_bad_paths=len({r['path'] for r in incident}),strict_observations=inv['observations'])
    checkpoint('document input-scope failure and validate fail-closed metadata audit repair')
if __name__=='__main__':main()
