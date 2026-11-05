"""Pin prior puzzle recipes and audit safe committed book reservations."""
from cd1089_common import *
STEPS={1004,*range(1006,1090)}
DENY=['joint_long','jl964','longjob','long_job','long-job','lj1050','1045','1050','tt1015','tolerant_windows_1015','cl_census_anneal_1035','sp1083','starprop','jq1082','queue_run','m69_queue','er1087','embed_rebuild','jp1088','joint_passage','/generated/','/raw/','/truth/','/answers/']

def main():
 clock('stage0_before')
 node=next(n for n in ast.parse((ROOT/'scripts/an1063_stage0.py').read_text()).body if isinstance(n,ast.FunctionDef)and n.name=='audit')
 src=ast.unparse(node).replace("'-e', '\"reserved_or_used_book_ids\"'","'-e', '\"reserved_or_used_book_ids\"', '-e', '\"books\"'")
 exec(compile(src,'corrected_safe_metadata1089','exec'),globals())
 inv=globals()['audit']('1089');used=set(inv['ids']);chosen=[v for v in range(60000,77000)if v not in used][:1600]
 write(R/'RESERVATIONS1089.json',dict(before_any_plant=True,reserved_ids=chosen,used_ids=[],books=[dict(book=v,slot=i//40,candidate=i%40)for i,v in enumerate(chosen)],required_steps=sorted(STEPS),audit={k:v for k,v in inv.items()if k not in ['ids','hashes']},seeds='1089xxxxxx',scope='Safe committed source metadata including explicit used_ids and books; protected and concurrent namespaces excluded before enumeration and reads. No inference of freshness inside excluded namespaces.'))
 write(G/'foreign_union1089.json',dict(ids=inv['ids'],hashes=inv['hashes']))
 base='1a2a736a4';prior=['scripts/pd1086_cp_solver.py','scripts/pd1086_raw_first_solver.py','scripts/pd1086_models.py','scripts/pd1086_source.py','results/paritydeck_1086_20261105/MENU_FREEZE1086.json','results/paritydeck_1086_20261105/ACTION_ORACLE1086.json','results/paritydeck_1086_20261105/SUMMARY1086.json','results/paritydeck_1086_20261105/PROPOSALS1086.json','results/paritydeck_1086_20261105/CONTROLS_CP1086.json']
 rows=[]
 for name in prior:
  b=subprocess.check_output(['git','show',base+':'+name]);p=ROOT/name;h=hashlib.sha256(b).hexdigest()
  dst=G/'pinned1086'/Path(name).name;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(b)
  rows.append(dict(path=name,pinned_commit=base,sha256=h,current_equal=sha(p)==h,saved=pin(dst)))
  assert sha(p)==h,('Prior pin changed; use saved pinned bytes',name)
 menu_paths=['notes/B2_EYE_CRIB_MENU_20261102.md','results/b2_eye_crib_20261102/MENU_COMPACT.json','results/b2_eye_crib_20261102/MENU.md','results/marathon68_980_20261103/MENU_INDEX980.json','results/tolerant_crib_1001_20261104/ORTHOGRAPHY1001.md','scripts/tol1001_models.py','scripts/tol1001_source.py','notes/CL_SHORT_CRIBS_20261104.md']
 idx=read(ROOT/'results/marathon68_980_20261103/MENU_INDEX980.json');menu_paths.extend(v['path']for v in idx.values())
 files=['AGENTS.md','notes/COPYTRANSPORT_20261105.md','notes/PARITYDECK_20261105.md','notes/MARATHON86_20261105.md','scripts/m86_1084_nulls.py','scripts/m85_1079_nulls.py','scripts/rt1065_controls.py','scripts/rt1065_screen.py','scripts/rt1065_native.cpp','scripts/m61_core751.cpp','scripts/ct1085_sources.py','results/free_select_1076_20261105/SCORER1076.json',*menu_paths]
 scorer=read(ROOT/'results/free_select_1076_20261105/SCORER1076.json');assert scorer['rule_sha256']==V3_SHA
 write(R/'PINS1089.json',dict(start_utc=START.isoformat(),prior=rows,files=[pin(ROOT/p)for p in files],packet_sha256_metadata_only=PACKET_SHA,packet_not_opened_or_hashed=True,A27_v3_rule_sha256=V3_SHA,A27_v3_report_only=True,max_numerical_workers=2,threads_per_worker=1,owner_rule='Fresh4plant gate >=3/4 with >=98% correct and each residual constructively equivalent by legal-key exact all9body reencryption; unique plaintext exact; matched nulls empty or unreadable. Crib-conditioned only; seal all cohort outputs before evaluator reads answers.'))
 clock('stage0_complete',reserved=len(chosen),missing_steps=inv['missing_steps'])
 checkpoint('pin inherited circuit cribs null law and reserve fresh books')
if __name__=='__main__':main()
