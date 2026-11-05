from m85_1079_common import *
STEPS={1004,*range(1006,1080)}
DENY=['joint_long','jl964','longjob','long_job','long-job','lj1050','1045','1050','tt1015','tolerant','cl_census_anneal_1035','/generated/','/raw/','/truth/','/answers/']
node=next(n for n in ast.parse((ROOT/'scripts/an1063_stage0.py').read_text()).body if isinstance(n,ast.FunctionDef)and n.name=='audit')
src=ast.unparse(node).replace("'-e', '\"reserved_or_used_book_ids\"'","'-e', '\"reserved_or_used_book_ids\"', '-e', '\"books\"'")
exec(compile(src,'corrected1066_metadata_audit1079','exec'),globals())
def main():
 clock('stage0_start');inv=audit('1079');used=set(inv['ids']);chosen=[v for v in range(72000,77000)if v not in used][:480];assert len(chosen)==480
 write(R/'RESERVATIONS1079.json',dict(before_any_plant=True,reserved_ids=chosen,used_ids=[],books=[dict(book=v,cohort_slot=i//20,candidate_index=i%20)for i,v in enumerate(chosen)],audit={k:v for k,v in inv.items()if k not in ['ids','hashes']},required_steps=sorted(STEPS),training_only_ids=[11,84],seeds='1079xxxxxx',scope='Safe committed top-level source metadata only; protected aliases excluded before reads. Own1079reservation necessarily follows audit.'))
 write(G/'foreign_union1079.json',dict(ids=inv['ids'],hashes=inv['hashes']))
 paths=['scripts/fm1077_free.cpp','scripts/fm1077_recipe.hpp','scripts/fm1077_solver.py','scripts/fm1077_affine.cpp','scripts/fm1077_affine_v4.cpp','scripts/fm1077_fold_canon_qualify.py','scripts/fm1077_campaign.py','scripts/fm1077_audit.py','scripts/rt1065_controls.py','scripts/ec1075_readability.py','results/exact_census2_1075_20261105/FREEZE1075.json','results/exact_census2_1075_20261105/A27_V3_PIN1075.json','generated/fm1077/readability27.npy','generated/fm1077/free','generated/fm1077/affine_v4','/Users/vycdev/code/NoitaEyePuzzle/scripts/fn1074_free.cpp','/Users/vycdev/code/NoitaEyePuzzle/scripts/fn1074_solver.py']
 write(R/'PINS1079.json',dict(start_utc=START.isoformat(),packet_sha256_metadata_only=PACKET_SHA,packet_not_opened_or_hashed=True,lengths=L,files=[pin(p)for p in paths],workers_max=2,threads_per_worker=1,owner_rule=read(ROOT/paths[10])['owner_rule'],preservation='No private fixture or historical answer; no long-job clone. Read-only1074solver in lane1; all writes local.'))
 clock('stage0_complete',reserved=len(chosen),missing_steps=inv['missing_steps']);checkpoint('pin inputs and reserve fresh sources before plants')
if __name__=='__main__':main()
