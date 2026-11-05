from lr1090_common import *
STEPS={1004,*range(1006,1091)}
DENY=['joint_long','jl964','longjob','long_job','long-job','lj1050','1045','1050','tt1015','tolerant_windows_1015','cl_census_anneal_1035','sp1083','starprop','jq1082','queue_run','m69_queue_1082','cd1089','jp1088','er1087','embedrebuild','joined_prose_1088','cribdeck_1089','/generated/','/raw/','/truth/','/answers/']
def fold():
    p=ROOT/'notes/IDEAS.md';raw=p.read_bytes();rows=[]
    for q in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
        b=q.read_bytes();saved=G/'ledger_fold_payloads'/q.name;saved.parent.mkdir(parents=True,exist_ok=True);saved.write_bytes(b)
        rows.append(dict(path=str(q.relative_to(ROOT)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest()))
        if b not in raw:raw+=b'\n\n'+b
        assert b in raw
        rows[-1]['byte_for_byte_payload_present']=True;q.unlink()
    if rows:p.write_bytes(raw)
    dest=R/'LEDGER_FOLD1090.json';old=read(dest)['rows']if dest.exists()else[]
    write(dest,dict(rows=old+rows));return rows
def main():
    clock('stage0_before')
    node=next(n for n in ast.parse((ROOT/'scripts/an1063_stage0.py').read_text()).body if isinstance(n,ast.FunctionDef)and n.name=='audit')
    src=ast.unparse(node).replace("'-e', '\"reserved_or_used_book_ids\"'","'-e', '\"reserved_or_used_book_ids\"', '-e', '\"books\"'")
    exec(compile(src,'safe_committed_metadata1090','exec'),globals());inv=globals()['audit']('1090')
    used=set(inv['ids']);ids=[v for v in range(63000,79000)if v not in used][:400];assert len(ids)==400
    selector=read(ROOT/'results/free_select_1076_20261105/SELECTOR1076.json')
    assert not set(selector['training_ids'])&set(ids)
    write(R/'RESERVATIONS1090.json',dict(before_any_fresh_plant=True,reserved_ids=ids,used_ids=[],books=[dict(book=v,role='prospective_joined_prose_plant_or_null',slot=i//40)for i,v in enumerate(ids)],selector_training_ids=selector['training_ids'],selector_disjoint_from_1086_development_books=not set(selector['training_ids'])&{61264,61265,61267,61268},audit={k:v for k,v in inv.items()if k not in ['ids','hashes']},required_steps=sorted(STEPS),seeds='1090xxxxxx',scope='Safe committed metadata including used_ids and books. Forbidden/protected/concurrent namespaces excluded before content reads; freshness against their hidden contents is not claimed.'))
    write(G/'foreign_union1090.json',dict(ids=inv['ids'],hashes=inv['hashes']))
    files=['AGENTS.md','scripts/pd1086_models.py','scripts/pd1086_cp_solver.py','scripts/pd1086_source.py','scripts/m86_1084_nulls.py','scripts/bf1080_search.cpp','results/best_first_1080_20261105/SEARCH_BUDGET1080.json','results/free_select_1076_20261105/SELECTOR1076.json','results/exact_census2_1075_20261105/A27_V3_PIN1075.json']
    names=['MENU_FREEZE1086.json','ACTION_ORACLE1086.json','RAW_ARM_FREEZE1086.json','FIRST_FREEZE1086.json','IMPLEMENTATION_CP1086.json']
    files += ['results/paritydeck_1086_20261105/'+n for n in names]
    frozen=[]
    for p in ['scripts/pd1086_cp_solver.py','scripts/pd1086_models.py',*[f'results/paritydeck_1086_20261105/{n}'for n in names]]:
        data=subprocess.check_output(['git','show','545672a27:'+p]);assert hashlib.sha256(data).hexdigest()==sha(ROOT/p)
        frozen.append(pin(ROOT/p))
    assert sha(ROOT/selector['table']['path'])==selector['table']['sha256']
    write(R/'PINS1090.json',dict(start_utc=START.isoformat(),files=[pin(ROOT/p)for p in files],at_commit545672a27=frozen,selector=selector['table'],packet_sha256_metadata_only=PACKET_SHA,packet_not_read_or_hashed=True,A27_v3_rule_sha256='cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69',report_only=True,workers=1,threads=1,hard_seconds=12600,owner_rule='3/4 fresh cases >=98%; every residual constructively equivalent; recovered legal key reencrypts all nine bodies exactly; unique plaintext exact; all matched nulls empty or unreadable; fresh gate follows fresh pilot; freeze and seal outputs before grade.',owned=['scripts/lr1090_*','generated/lr1090/','results/langdeck_1090_20261106/','notes/LANGDECK_20261106.md','notes/IDEAS.md','README.md','data/research-map.json'],forbidden=['scratch/finnish_language_fixture_private.json','results/m69_queue_1082/generated/','cd1089','jp1088','er1087','running_long_job']))
    rows=fold();clock('stage0_complete',observations=inv['observations'],missing_steps=inv['missing_steps'],folded=len(rows));checkpoint('pins reservations and verbatim ledger fold',extra=['notes/IDEAS.md',*[r['path']for r in rows]])
if __name__=='__main__':main()
