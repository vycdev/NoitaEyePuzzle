from st1081_common import *
STEPS={1004,*range(1006,1082)}
DENY=['joint_long','jl964','longjob','long_job','long-job','lj1050','1045','1050','tt1015','tolerant','cl_census_anneal_1035','/generated/','/raw/','/truth/','/answers/']
node=next(n for n in ast.parse((ROOT/'scripts/an1063_stage0.py').read_text()).body if isinstance(n,ast.FunctionDef)and n.name=='audit')
src=ast.unparse(node).replace("'-e', '\"reserved_or_used_book_ids\"'","'-e', '\"reserved_or_used_book_ids\"', '-e', '\"books\"'")
exec(compile(src,'corrected1066_metadata_audit1081','exec'),globals())
def main():
 clock('stage0_start');inv=audit('1081');used=set(inv['ids']);chosen=[v for v in range(60000,77000)if v not in used][:1200];assert len(chosen)==1200
 write(R/'RESERVATIONS1081.json',dict(before_any_plant=True,reserved_ids=chosen,used_ids=[],books=[dict(book=v,cohort_slot=i//20,candidate_index=i%20)for i,v in enumerate(chosen)],audit={k:v for k,v in inv.items()if k not in ['ids','hashes']},required_steps=sorted(STEPS),training_only_ids=[11,84],seeds='1081xxxxxx',scope='Corrected1066 safe committed top-level metadata including explicit used_ids and books; protected aliases excluded before enumeration/read. Own1081reservation follows audit.'))
 write(G/'foreign_union1081.json',dict(ids=inv['ids'],hashes=inv['hashes']))
 paths=['scripts/m85_1079_graph.cpp','scripts/m85_1079_models.py','scripts/m85_1079_solver.py','scripts/m85_1079_nulls.py','scripts/m85_1079_campaign.py','scripts/m85_1079_readability.py','results/marathon85_1079_20261105/SOURCE_JOIN_FREEZE1079.json','results/marathon85_1079_20261105/FREEZE1079.json','results/marathon85_1079_20261105/IMPLEMENTATION1079.json','results/exact_census2_1075_20261105/A27_V3_PIN1075.json','generated/m85_1079/readability27.npy','generated/m85_1079/graph']
 write(R/'PINS1081.json',dict(start_utc=START.isoformat(),packet_sha256_metadata_only=PACKET_SHA,packet_not_opened_or_hashed=True,lengths=L,files=[pin(p)for p in paths],owner_rule=read(ROOT/'results/marathon85_1079_20261105/FREEZE1079.json')['owner_rule'],workers_max=2,threads_per_worker=1,wall_equals_awake='Owner states this Mac never sleeps; use UTC elapsed conservatively. No power/event audit.',engine_adapter='1079 C++ height dispatch implements only CYL7/MATRIX9. Copy unchanged graph search and add explicit table input, with table bytes from pinned1079Python equations; qualify existing tables exactly. No shared files modified.'))
 for bid in [11,84]:shutil.copyfile(ROOT/f'generated/m85_1079/books/A27_{bid}.txt',G/f'books/A27_{bid}.txt')
 clock('stage0_complete',reserved=len(chosen),missing_steps=inv['missing_steps']);checkpoint('pin prior engine, owner rule and fresh source reservations')
if __name__=='__main__':main()
