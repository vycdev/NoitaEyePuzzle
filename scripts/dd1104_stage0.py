"""Exact inherited pins and filtered administrative reservation audit."""
from dd1104_common import *
STEPS={1004,*range(1006,1105)}
DENY=['joint_long','jl964','longjob','long_job','long-job','lj1050','1045','1050','tt1015','tolerant','cl_census_anneal_1035','sp1083','starprop','jq1082','queue_run','m69_queue','er1087','embed_rebuild','jp1088','joint_passage','m88_1098','marathon88_1098','lb1097','latentbank_1097','ls1101','/generated/','/raw/','/truth/','/answers/']
def main():
 clock('stage0_before')
 node=next(n for n in ast.parse((ROOT/'scripts/an1063_stage0.py').read_text()).body if isinstance(n,ast.FunctionDef)and n.name=='audit')
 src=ast.unparse(node).replace("'-e', '\"reserved_or_used_book_ids\"'","'-e', '\"reserved_or_used_book_ids\"', '-e', '\"books\"'")
 exec(compile(src,'corrected1066metadata1104','exec'),globals());inv=globals()['audit']('1104')
 files=[]
 for f in read(ROOT/'results/openpair_1099_20261106/PINS1099.json')['files']:
  assert sha(ROOT/f['path'])==f['sha256'];files.append(pin(ROOT/f['path']))
 for p in ['scripts/op1099_solver.py','scripts/op1099_models.py','scripts/op1099_pilot.py','scripts/op1099_leaf.py','scripts/op1099_regenerate.py','scripts/c1k1_eye_frame933.py','results/openpair_1099_20261106/OPENPAIR1099.json','results/openpair_1099_20261106/LOCAL_SOUNDNESS1099.md','results/openpair_1099_20261106/LOCAL_CONTROLS1099.json','results/openpair_1099_20261106/PILOT_INPUT_SEAL1099.json','notes/OPENTREE_20261106.md','notes/OPENPAIR_20261106.md','notes/PARITYDECK_20261105.md','notes/CRIBDECK_20261106.md']:
  files.append(pin(ROOT/p))
 owner=(ROOT/'AGENTS.md').read_text().split('# Superseded:')[0]
 write(R/'PINS1104.json',dict(start_utc=START.isoformat(),hard_limit_seconds=12600,files=files,owner_file=pin(ROOT/'AGENTS.md'),owner_rule_sha256=hashlib.sha256(owner.encode()).hexdigest(),packet_sha256_metadata_only=PACKET_SHA,A27_v3_rule_sha256=V3_SHA,A27_report_only=True,workers_max=2,threads_per_worker=1,Eye_scope='Stages0-2synthetic only;Stage3after pushed freeze:legality domains only,no naming selection,no selector,no text;Stage4onlyafter fresh gate.',exclusions=DENY,protected_job_unaccessed=True))
 training={22408,26734,25780,45723,21415,5803};used=set(inv['ids'])|training;chosen=[i for i in range(85000,98000)if i not in used][:160]
 write(R/'RESERVATIONS1104.json',dict(status='RESERVED_BEFORE_NEW_PLANTS',required_steps=sorted(STEPS),audit={k:v for k,v in inv.items()if k not in ['ids','hashes']},reserved_ids=chosen,used_ids=[],books=[dict(book=v,slot=i//40,candidate=i%40)for i,v in enumerate(chosen)],seeds=dict(controls=1104100000,fresh_exposed=[1104200000,1104200001],fresh_gate=[1104400000+i for i in range(4)],Eye_nulls=[1104300000+i for i in range(4)]),scope='Corrected1066 tolerant and all named aliases excluded before listings/reads; committed top-level metadata only with explicit used_ids/books. Missing descriptors disclosed; no claim about inaccessible reservations. No books used at Stage0.'))
 clock('stage0_complete',observations=inv['observations'],missing=inv['missing_steps']);checkpoint('stage0 pins and reservations')
if __name__=='__main__':main()
