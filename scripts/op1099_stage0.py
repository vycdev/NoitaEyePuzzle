"""Step1099 safe freshness audit and inherited administrative pins."""
from op1099_common import *
STEPS={1004,*range(1006,1100)}
DENY=['joint_long','jl964','longjob','long_job','long-job','lj1050','1045','1050','tt1015','tolerant','cl_census_anneal_1035','sp1083','starprop','jq1082','queue_run','m69_queue','er1087','embed_rebuild','jp1088','joint_passage','m88_1098','marathon88_1098','lb1097','latentbank_1097','/generated/','/raw/','/truth/','/answers/']
node=next(n for n in ast.parse((ROOT/'scripts/an1063_stage0.py').read_text()).body if isinstance(n,ast.FunctionDef)and n.name=='audit')
src=ast.unparse(node).replace("'-e', '\"reserved_or_used_book_ids\"'","'-e', '\"reserved_or_used_book_ids\"', '-e', '\"books\"'")
exec(compile(src,'safe1066metadata1099','exec'),globals())

def main():
 clock('stage0_before')
 inv=audit('1099');write(G/'foreign_union1099.json',dict(ids=inv['ids'],hashes=inv['hashes']))
 old=read(ROOT/'results/opentree_1096_20261106/PINS1096.json');rows=[]
 for f in old['files']:
  assert sha(ROOT/f['path'])==f['sha256'];rows.append(pin(ROOT/f['path']))
 for p in ['results/opentree_1096_20261106/HYPOTHESIS1096.md','results/opentree_1096_20261106/REDUCED_CONTROLS1096.json','results/opentree_1096_20261106/FULL_CONTROLS1096.json','results/cribdeck_1089_20261106/LADDER_FREEZE1089.json','results/opentree_1096_20261106/SUMMARY1096.json','scripts/fs1076_score.cpp']:
  rows.append(pin(ROOT/p))
 owner=(ROOT/'AGENTS.md').read_text().split('# Superseded:')[0]
 write(R/'PINS1099.json',dict(start_utc=START.isoformat(),files=rows,owner_file=pin(ROOT/'AGENTS.md'),owner_rule_sha256=hashlib.sha256(owner.encode()).hexdigest(),packet_sha256_metadata_only=PACKET_SHA,Eye_input_unopened_unhashed=True,A27_v3_rule_sha256=V3_SHA,A27_report_only=True,workers_max=2,threads_per_worker=1,exclusions=DENY,protected_running_job_unaccessed=True))
 prev=read(ROOT/'results/opentree_1096_20261106/RESERVATIONS1096.json');books=prev['four_fresh_books'];assert [b['book']for b in books]==[20014,20015,20016,20017]
 evidence=ROOT/'notes/OPENTREE_20261106.md';assert 'Zero fresh gate plants/outputs exist.' in evidence.read_text()
 for b in books:
  p=ROOT/b['normalized']['path'];assert p.exists()and sha(p)==b['normalized']['sha256']
  dest=G/'books'/p.name;dest.write_bytes(p.read_bytes());b['transferred_source']=b['normalized'];b['normalized']=pin(dest)
 write(R/'RESERVATIONS1099.json',dict(status='RESERVED_BEFORE_ANY_PLANT',required_steps=sorted(STEPS),audit={k:v for k,v in inv.items()if k not in ['ids','hashes']},reserved_ids=[b['book']for b in books],used_ids=[],books=books,four_fresh_books=books,transfer_from_1096=True,transfer_evidence=pin(evidence),prior_gate_plant_count=0,seeds=[1099300000+i for i in range(4)],scope='Corrected1066 tolerant-alias filter, explicit used_ids/books. Committed accessible administrative metadata only; unavailable/excluded reservations are unclaimed. Four unused1096books transfer per owner direction.'))
 clock('stage0_complete',books=[b['book']for b in books],observations=inv['observations'],missing_steps=inv['missing_steps'])
 checkpoint('stage0 pins and unused book transfer')
if __name__=='__main__':main()
