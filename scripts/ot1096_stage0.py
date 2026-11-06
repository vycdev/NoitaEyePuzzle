"""Freeze inherited Noita puzzle circuit and safe book freshness metadata."""
from ot1096_common import *
STEPS={1004,*range(1006,1097)}
DENY=['joint_long','jl964','longjob','long_job','long-job','lj1050','1045','1050','tt1015','tolerant','cl_census_anneal_1035','sp1083','starprop','jq1082','queue_run','m69_queue','er1087','embed_rebuild','jp1088','joint_passage','banksweep_1094','latentbank_1095','/generated/','/raw/','/truth/','/answers/']
node=next(n for n in ast.parse((ROOT/'scripts/an1063_stage0.py').read_text()).body if isinstance(n,ast.FunctionDef)and n.name=='audit')
src=ast.unparse(node).replace("'-e', '\"reserved_or_used_book_ids\"'","'-e', '\"reserved_or_used_book_ids\"', '-e', '\"books\"'")
exec(compile(src,'safe1066metadata1096','exec'),globals())

def main():
 clock('stage0_before')
 inv=audit('1096');used=set(inv['ids']);chosen=[v for v in range(20000,76000)if v not in used][:120]
 write(G/'foreign_union1096.json',dict(ids=inv['ids'],hashes=inv['hashes']))
 write(R/'RESERVATIONS1096.json',dict(before_any_plant=True,reserved_ids=chosen,used_ids=[],books=[dict(book=v,role='fresh_gate_candidate')for v in chosen],required_steps=sorted(STEPS),audit={k:v for k,v in inv.items()if k not in ['ids','hashes']},seeds=[1096300000+i for i in range(4)],scope='1066 corrected exclusions including all tolerant aliases applied before listing and reading. Explicit used_ids/books discovered. 1094/1095 paths excluded per task. Missing/excluded metadata supplies no freshness claim. Own1096reservation follows audit.'))
 base='c74f53e84';paths=['scripts/pd1086_cp_solver.py','scripts/pd1086_models.py','results/paritydeck_1086_20261105/MENU_FREEZE1086.json','results/paritydeck_1086_20261105/PROPOSALS1086.json','results/paritydeck_1086_20261105/POWER_CP_FREEZE1086.json','results/paritydeck_1086_20261105/ACTION_ORACLE1086.json','scripts/cd1089_solver.py','scripts/cd1089_models.py','scripts/cd1089_source.py','results/cribdeck_1089_20261106/FRESH_GATE_FREEZE1089.json','results/cribdeck_1089_20261106/STATUS_PORT101089.json','results/cribdeck_1089_20261106/PORT10_freshgate1_GRADE1089.json','results/cribdeck_1089_20261106/GATE_NULL_RULE1089.json','results/cribdeck_1089_20261106/EYE_FREEZE1089.json','scripts/m86_1084_nulls.py','scripts/m85_1079_nulls.py','scripts/rt1065_native.cpp','results/free_select_1076_20261105/SELECTOR1076.json','results/free_select_1076_20261105/SCORER1076.json']
 rows=[]
 for path in paths:
  b=subprocess.check_output(['git','show',base+':'+path]);h=hashlib.sha256(b).hexdigest();assert sha(ROOT/path)==h,path
  rows.append(dict(path=path,sha256=h,bytes=len(b),commit=base,current_equal=True))
 eye=read(ROOT/'results/cribdeck_1089_20261106/EYE_FREEZE1089.json');assert eye['packet_sha256']==PACKET_SHA and len(eye['nulls']['nulls'])==4
 owner=(ROOT/'AGENTS.md').read_text().split('# Superseded:')[0]
 write(R/'GATES1096.json',dict(inherited=pin(ROOT/'results/cribdeck_1089_20261106/STATUS_PORT101089.json'),new='No crib: fresh4 plants >=3/4 at1007/1027 with exact legal-key re-encryption of every message and certified residual equivalence; all4strictnulls unreadable. Must finish complete tree; any cap unresolved. Only then one pushed Eye freeze.',old_crib_gate_does_not_authorize_crib_free_Eye=True))
 write(R/'PINS1096.json',dict(start_utc=START.isoformat(),files=rows,owner_file=pin(ROOT/'AGENTS.md'),owner_rule_sha256=hashlib.sha256(owner.encode()).hexdigest(),packet_sha256_metadata_only=PACKET_SHA,eye_packet_unopened_unhashed=True,A27_v3_rule_sha256=V3_SHA,A27_v3_report_only=True,eye_freeze_four_constructions=eye['nulls']['nulls'],workers_max=2,threads_per_worker=1,excluded_other_lanes=['bs1094','banksweep_1094_20261106','lb1095','latentbank_1095_20261106'],running_job_never_accessed=True))
 # Fetch and normalize public source books only, no plant generation here.
 from ot1096_sources import fetch
 res=read(R/'RESERVATIONS1096.json');books=[];rejected=[];old=set(inv['hashes'])
 for bid in chosen:
  try:
   b=fetch(bid);hh={b['raw']['sha256'],b['normalized']['sha256'],b['collapsed_sha256'],b['normalized_newline_sha256']};assert not hh&old,'Prior source collision'
   books.append(b);old|=hh
  except Exception as e:rejected.append(dict(book=bid,error=str(e)))
  write(R/'SOURCE_GATE1096.json',dict(before_any_plant=True,books=books,rejected=rejected))
  if len(books)==4:break
 assert len(books)==4,'Public fresh-source candidate pool exhausted'
 res['used_ids']=[b['book']for b in books];res['four_fresh_books']=books;write(R/'RESERVATIONS1096.json',res)
 clock('stage0_complete',books=res['used_ids'],missing_steps=inv['missing_steps'])
 checkpoint('stage0 pins and fresh book reservation')
if __name__=='__main__':main()
