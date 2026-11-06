from m90_1108_common import *
STEPS={1004,*range(1006,1109)}
DENY=['joint_long','jl964','longjob','long_job','long-job','lj1050','1045','1050','tt1015','tolerant','cl_census_anneal_1035','sp1083','starprop','jq1082','queue_run','m69_queue','er1087','embed_rebuild','jp1088','joint_passage','lb1097','latentbank_1097','ls1101','kc1106','kclass','lt1105','lettertick','/generated/','/raw/','/truth/','/answers/']
def main():
 clock('stage0_before')
 node=next(n for n in ast.parse((ROOT/'scripts/an1063_stage0.py').read_text()).body if isinstance(n,ast.FunctionDef)and n.name=='audit')
 src=ast.unparse(node).replace("'-e', '\"reserved_or_used_book_ids\"'","'-e', '\"reserved_or_used_book_ids\"', '-e', '\"books\"'")
 exec(compile(src,'corrected1066metadata1108','exec'),globals());inv=globals()['audit']('1108')
 chosen=[i for i in range(87000,99000)if i not in set(inv['ids'])][:160]
 write(R/'RESERVATIONS1108.json',dict(required_steps=sorted(STEPS),audit={k:v for k,v in inv.items()if k not in ['ids','hashes']},reserved_ids=chosen,used_ids=[],books=[dict(book=b,role='candidate_gate',slot=i//40)for i,b in enumerate(chosen)],seeds=dict(curve_plants=[1108100000+i for i in range(4)],reduced=1108200000,plants=1108210000,Eye_nulls=[1108300000+i for i in range(4)],gate=1108400000,death_sample=1108500000),coverage='Accessible committed administrative metadata only; aliases rejected before descriptor reads. Explicit used_ids/books parsed. No books used yet.'))
 paths=['notes/'+n+'_20261106.md'for n in ['BANKSWEEP','MARATHON88','UNARYDEATH','PHASEFORK','MARATHON89','DECKDOMAIN','DECKFAMILY','WIRESELECT']]
 paths+=['results/unarydeath_1100_20261106/UNARY_SCREEN1100.json','results/phasefork_1102_20261106/F2_THEORY1102.json','results/deckdomain_1104_20261106/DOMAIN1104.json','results/deckdomain_1104_20261106/DOMAIN_SOUNDNESS1104.md','results/deckfamily_1107_20261106/DECKFAMILY1107.json','results/deckfamily_1107_20261106/DOMAIN_SOUNDNESS1107.md','results/deckfamily_1107_20261106/CORE_ATLAS1107.json','results/deckfamily_1107_20261106/EXPLICIT_CERTIFICATES1107.json','results/free_select_1076_20261105/SELECTOR1076.json','scripts/m86_1084_nulls.py','scripts/inv1054_screen.py']
 # Resolve the historic selector directory without reading adjacent science.
 paths=[p.replace('free_select_1076','free_sel_1076')if not(ROOT/p).exists()and'free_select_1076'in p else p for p in paths]
 paths=[p for p in paths if(ROOT/p).exists()]
 owner=(ROOT/'AGENTS.md').read_text().split('# Superseded:')[0]
 write(R/'PINS1108.json',dict(start_utc=START.isoformat(),hard_limit_seconds=12600,max_workers=2,threads=1,files=[pin(p)for p in paths],owner_rule_sha256=hashlib.sha256(owner.encode()).hexdigest(),packet_sha256='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f',Eye_raw_unopened=True,exclusions=DENY))
 (ROOT/'notes/MARATHON90_20261106.md').write_text('# Marathon90: combined legality atlas and early mixing — step1108\n\nStart: 2026-11-06T05:55:22Z. Maximum 12,600 awake seconds, at most two workers and one numerical thread per worker. Stage0 pins and corrected reservation audit complete. Scientific stages follow in owned task paths.\n')
 (ROOT/'notes/pending/step1108_IDEAS_ROWS.md').write_text('# Step1108 lane2 handoff\n\nMarathon90 is building a certified origin-legality atlas before new designs. No recovery gate or Eye decoder has run.\n')
 clock('stage0_complete',observations=inv['observations'],missing=inv['missing_steps']);checkpoint('stage0 pins and safe reservation audit')
if __name__=='__main__':main()
