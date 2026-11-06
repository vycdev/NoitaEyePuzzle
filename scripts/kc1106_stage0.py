from kc1106_common import *
STEPS={1004,*range(1006,1107)}
DENY=['joint_long','jl964','longjob','long_job','long-job','lj1050','1045','1050','tt1015','tolerant','cl_census_anneal_1035','m69_queue_1082','/generated/','/raw/','/truth/','/answers/']
def fold():
    p=ROOT/'notes/IDEAS.md';raw=p.read_bytes();dest=R/'LEDGER_FOLD1106.json';old=read(dest) if dest.exists() else dict(rows=[],deferred=[]);rows=[];deferred=[]
    for q in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
        match=re.search(r'step(110[45])_',q.name)
        if match:
            step=match[1];log=subprocess.check_output(['git','log','origin/main','--format=%H %s','--',str(q.relative_to(ROOT))],text=True)
            if not re.search(r'(?im)^\w+ .*step'+step+r'.*(close|stage5|handoff|final)',log):
                deferred.append(dict(path=str(q.relative_to(ROOT)),reason='Final close/handoff commit not on origin/main'));continue
        b=q.read_bytes();save=G/'ledger_fold_payloads'/q.name;save.parent.mkdir(parents=True,exist_ok=True);save.write_bytes(b)
        if b not in raw:raw+=b'\n\n'+b
        rows.append(dict(path=str(q.relative_to(ROOT)),sha256=hashlib.sha256(b).hexdigest(),bytes=len(b),verbatim=b in raw));q.unlink()
    if rows:p.write_bytes(raw)
    write(dest,dict(rows=old['rows']+rows,deferred=deferred,rule='1104/1105 payloads only after their final close/handoff is on origin/main; no scientific output read.'))
    return rows
def main():
    clock('stage0_before')
    node=next(n for n in ast.parse((ROOT/'scripts/an1063_stage0.py').read_text()).body if isinstance(n,ast.FunctionDef) and n.name=='audit')
    src=ast.unparse(node).replace("'-e', '\"reserved_or_used_book_ids\"'","'-e', '\"reserved_or_used_book_ids\"', '-e', '\"books\"'")
    src=src.replace('if any(v in p.lower() for v in DENY) or len(Path(p).parts) != 3:',"if (any(v in p.lower() for v in DENY) or len(Path(p).parts) != 3 or (re.search(r'(?<!\\d)(1104|1105)(?!\\d)',p) and not re.fullmatch(r'RESERVATIONS\\d+\\.json',Path(p).name))):")
    exec(compile(src,'strict1066audit1106','exec'),globals());inv=audit('1106')
    training={22408,26734,25780,45723,21415,5803};used=set(inv['ids'])|training;chosen=[i for i in range(60000,77000) if i not in used][:160]
    write(R/'RESERVATIONS1106.json',dict(before_any_plant=True,reserved_ids=chosen,used_ids=[],books=[dict(book=v,slot=i//40) for i,v in enumerate(chosen)],required_steps=sorted(STEPS),training_ids=sorted(training),audit={k:v for k,v in inv.items() if k not in ['ids','hashes']},scope='Strict1066 alias filter; 1104/1105 reservation descriptors only. No scientific outputs from these steps. Accessible metadata only.'))
    write(G/'foreign_union1106.json',dict(ids=inv['ids'],hashes=inv['hashes']))
    paths=['AGENTS.md','scripts/c1k1_eye_frame933.py','scripts/efrt959_frame.py','scripts/pd1086_cp_solver.py','scripts/pd1086_models.py','scripts/pd1086_source.py','scripts/pd1086_design.py','scripts/m86_1084_nulls.py','scripts/fs1076_selector.py','results/free_select_1076_20261105/SELECTOR1076.json','results/paritydeck_1086_20261105/PROPOSALS1086.json','results/paritydeck_1086_20261105/CONTROLS_CP1086.json','results/paritydeck_1086_20261105/POWER_CP1086.json','results/unarydeath_1100_20261106/UNARY_SCREEN1100.json','results/marathon89_1103_20261106/CORE_ANATOMY1103.json','notes/PARITYDECK_20261105.md','notes/BANKSWEEP_20261106.md','notes/UNARYDEATH_20261106.md','notes/MARATHON89_20261106.md','notes/WIRESELECT_20261106.md']
    write(R/'PINS1106.json',dict(start_utc=START.isoformat(),hard_limit_seconds=12600,files=[pin(ROOT/p) for p in paths],packet_sha256_metadata_only=PACKET_SHA,eye_read_or_hashed=False,workers=1,owner_gate='>=98%, certified residual equivalence, every message exact reencryption, >=3/4 fresh frozen blind cases, readable-free strict nulls. Unique plaintext exact.',protected=['1104 scientific outputs','1105 scientific outputs','m69_queue_1082','scratch/finnish_language_fixture_private.json']))
    rows=fold()
    if rows:
        subprocess.run([PY,'-B','scripts/build_research_map.py'],check=True);subprocess.run(['node','tests/test_research_map.cjs'],check=True)
    clock('stage0_complete',observations=inv['observations'],reserved=len(chosen),missing_steps=inv['missing_steps'],folded=len(rows))
    checkpoint('stage0 pins reservations and verified lane1 ledger fold',extra=['notes/IDEAS.md','research-map.html',*[r['path'] for r in rows]])
if __name__=='__main__':main()
