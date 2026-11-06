"""Supplement the reservation-only audit with explicit source-descriptor names."""
from tt1111_stage0 import *

def safe_metadata_path(p):
    if len(Path(p).parts)!=3 or any(v in p.lower()for v in DENY):return False
    if re.search(r'(?<!\d)(1109|1110)(?!\d)',p):return False
    name=Path(p).name
    if name=='RESERVATIONS1111.json':return False # this campaign's own reservation
    return bool(re.fullmatch(r'(?:RESERVATIONS\d{4}|(?:[A-Za-z0-9_]+_)?(?:SOURCE|SOURCES|SOURCE_USAGE|BOOKS|CORPUS|FRESHNESS|SELECTION)\d{4})\.json',name))

def main():
    clock('stage0_source_supplement_before')
    tests={'results/lettertick_1105_20261106/RESERVATIONS1105.json':True,'results/whatever/development_SOURCE1091.json':True,'results/whatever/BOOKS1004.json':True,'results/whatever/PINS1100.json':False,'results/whatever/EYE_INPUT_SOURCE1100.json':True,'results/mc1109/RESERVATIONS1109.json':False,'results/kleintick_1110/RESERVATIONS1110.json':False,'results/m69_queue_1082/RESERVATIONS1082.json':False,'results/whatever/RESERVATIONS1111.json':False}
    # Even source-like names may contain puzzle inputs: independently exclude.
    base_safe=safe_metadata_path
    def guarded(p):return base_safe(p)and not re.search(r'EYE|INPUT|PACKET|ANSWER|TRUTH|WITNESS|CALLS|FRAME|MENU|OUTPUT|GENERATED',Path(p).name,re.I)
    tests['results/whatever/EYE_INPUT_SOURCE1100.json']=False
    assert all(guarded(p)==v for p,v in tests.items())
    node=next(n for n in ast.parse((ROOT/'scripts/an1063_stage0.py').read_text()).body if isinstance(n,ast.FunctionDef)and n.name=='audit')
    candidates=[n for n in ast.walk(node)if isinstance(n,ast.If)and any(isinstance(b,ast.Continue)for b in n.body)and any(isinstance(v,ast.Name)and v.id=='DENY'for v in ast.walk(n.test))]
    assert len(candidates)==1
    candidates[0].test=ast.UnaryOp(op=ast.Not(),operand=ast.Call(func=ast.Name(id='safe_metadata_path',ctx=ast.Load()),args=[ast.Name(id='p',ctx=ast.Load())],keywords=[]))
    lists=[n for n in ast.walk(node)if isinstance(n,ast.List)and {'"used_ids"','"reserved_or_used_book_ids"'}<={v.value for v in n.elts if isinstance(v,ast.Constant)and isinstance(v.value,str)}];assert len(lists)==1
    lists[0].elts.extend([ast.Constant(value='-e'),ast.Constant(value='"books"')])
    ns=dict(globals(),safe_metadata_path=guarded);exec(compile(ast.fix_missing_locations(ast.Module(body=[node],type_ignores=[])),'safe_sources1111','exec'),ns)
    inv=ns['audit']('1111_sources');inventory=read(G/'freshness_1111_sources_inventory.json');assert all(guarded(v['path'])for v in inventory['files'])
    res=read(R/'RESERVATIONS1111.json');assert not res['used_ids']
    pool=[i for i in range(60000,75000)if i not in set(inv['ids'])];random.Random(1111000000).shuffle(pool)
    res.update(reserved_ids=pool[:320],books=[dict(book=b,slot=i//40)for i,b in enumerate(pool[:320])])
    write(R/'FRESHNESS1111.json',dict(status='PASS_FAIL_CLOSED_METADATA_FILTER',audit={k:v for k,v in inv.items()if k not in ['ids','hashes']},tests=tests,before_new_source_read=True,scope='Explicit reservation/source descriptor basename allowlist; protected namespaces, all1109/1110aliases, nestedgenerated and Eye/input-like names rejected before gitgrep or blob reads. Assertion checks unique AST predicate and explicit books field insertion. Conditional on accessible disclosed administrative metadata. Own1111reservation excluded from foreign-used union.'))
    res['source_supplement']=pin(R/'FRESHNESS1111.json');write(R/'RESERVATIONS1111.json',res)
    clock('stage0_source_supplement_complete',observations=inv['observations'],missing=inv['missing_steps'])
    checkpoint('supplement source freshness with fail-closed descriptor allowlist before books')
if __name__=='__main__':main()
