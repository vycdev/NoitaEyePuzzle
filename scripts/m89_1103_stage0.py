from m89_1103_common import *
STEPS={1004,*range(1006,1104)}
def main():
 clock('stage0_before')
 node=next(n for n in ast.parse((ROOT/'scripts/an1063_stage0.py').read_text()).body if isinstance(n,ast.FunctionDef) and n.name=='audit')
 src=ast.unparse(node).replace("'-e', '\"reserved_or_used_book_ids\"'","'-e', '\"reserved_or_used_book_ids\"', '-e', '\"books\"'")
 src=src.replace("if any(v in p.lower() for v in DENY) or len(Path(p).parts) != 3:","if (any(v in p.lower() for v in DENY) or len(Path(p).parts) != 3 or (any(z in p for z in ['1089','1095','1096','1097','1099','1101']) and not re.fullmatch(r'RESERVATIONS\\d+\\.json',Path(p).name))):")
 exec(compile(src,'safe1066audit1103','exec'),globals());inv=globals()['audit']('1103')
 used=set(inv['ids'])|{22408,26734,25780,45723,21415,5803};chosen=[i for i in range(70000,85000) if i not in used][:320]
 write(R/'RESERVATIONS1103.json',dict(before_plants=True,reserved_ids=chosen,used_ids=[],books=[dict(book=v,slot=i//80) for i,v in enumerate(chosen)],required_steps=sorted(STEPS),audit={k:v for k,v in inv.items() if k not in ['ids','hashes']},qualification='Safe committed metadata only; tolerant/protected aliases filtered before content. Missing descriptors explicitly disclosed. Own1103notyetcommitted.'))
 files=['AGENTS.md','scripts/ph1102_models.py','scripts/ud1100_checker.py','scripts/ud1100_screen.py','scripts/c1k1_eye_frame933.py','scripts/m86_1084_nulls.py','scripts/ct1085_measure.py','scripts/ct1085_sources.py','scripts/m81_1054_screen.py','scripts/m81_1054_model.py','scripts/fs1076_selector.py','scripts/m87_1091_models.py']
 files += ['results/phasefork_1102_20261106/'+p for p in ['F2_THEORY1102.json','CATALOGUE1102.json','DECODER_SEAL1102.json']]
 files += ['results/unarydeath_1100_20261106/'+p for p in ['UNARY_SCREEN1100.json','CHECKER1100.json','FACT1100.json']]
 files += ['results/banksweep_1094_20261106/FAMILY_FREEZE1094.json','results/free_select_1076_20261105/SELECTOR1076.json']
 write(R/'PINS1103.json',dict(start_utc=START.isoformat(),hard_limit=12600,files=[pin(ROOT/p) for p in files],packet_sha=PACKET_SHA,scope='Synthetic only until exact inversion freeze; Eye unary legality only after seal. No naming/selector before fresh owner gate. Unknown never UNSAT.',owned=['scripts/m89_1103_*','generated/m89_1103','results/marathon89_1103_20261106','notes/MARATHON89_20261106.md','notes/IDEAS.md','README.md','research-map.html']))
 rows=fold();mapcheck();clock('stage0_complete',observations=inv['observations'],missing=inv['missing_steps'],reservations=len(chosen));checkpoint('stage0 pins safe reservations and ledger fold',extra=['notes/IDEAS.md','research-map.html',*[x['path'] for x in rows]])
if __name__=='__main__':main()
