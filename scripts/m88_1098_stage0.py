"""Pin historical puzzle decoder and safely reserve disjoint public sources."""
from m88_1098_common import *
STEPS={1004,*range(1006,1099)}
def main():
 clock('stage0_before')
 node=next(n for n in ast.parse((ROOT/'scripts/an1063_stage0.py').read_text()).body if isinstance(n,ast.FunctionDef) and n.name=='audit')
 src=ast.unparse(node).replace("'-e', '\"reserved_or_used_book_ids\"'","'-e', '\"reserved_or_used_book_ids\"', '-e', '\"books\"'")
 # Concurrent jobs expose ONLY committed reservation descriptors to this audit.
 src=src.replace("if any(v in p.lower() for v in DENY) or len(Path(p).parts) != 3:","if (any(v in p.lower() for v in DENY) or len(Path(p).parts) != 3 or (any(z in p for z in ['1089','1095','1096','1097']) and not re.fullmatch(r'RESERVATIONS\\d+\\.json',Path(p).name))):")
 exec(compile(src,'corrected1066reservationaudit1098','exec'),globals());inv=globals()['audit']('1098')
 training={22408,26734,25780,45723,21415,5803};used=set(inv['ids']);chosen=[i for i in range(65000,77000) if i not in used|training][:320];assert len(chosen)==320
 write(R/'RESERVATIONS1098.json',dict(before_any_plant=True,reserved_ids=chosen,used_ids=[],books=[dict(book=v,slot=i//80,candidate=i%80) for i,v in enumerate(chosen)],required_steps=sorted(STEPS),selector_training_ids=sorted(training),audit={k:v for k,v in inv.items() if k not in ['ids','hashes']},scope='Corrected1066 committed metadata, explicit used_ids and books; protected aliases excluded before content reads. For concurrent1089/1095/1096/1097 only exact reservation metadata, no scientific input/output/code. Conditional on disclosed accessible metadata. Own1098reservation not yet committed.'))
 files=['AGENTS.md','notes/BANKSWEEP_20261106.md','notes/WIRESELECT_20261106.md','notes/MARATHON87_20261106.md','scripts/c1k1_eye_frame933.py','scripts/m86_1084_nulls.py','scripts/ct1085_measure.py','scripts/m87_1091_models.py','scripts/m87_1091_census.py','scripts/m87_1091_source.py','scripts/bs1094_common.py','scripts/bs1094_campaign.py','scripts/bs1094_family.py','scripts/bs1094_sweep.py','scripts/bs1094_select.py','scripts/fs1076_score.cpp','scripts/fs1076_selector.py','scripts/ec1075_readability.py','results/free_select_1076_20261105/SELECTOR1076.json','results/exact_census2_1075_20261105/A27_V3_PIN1075.json','results/marathon87_1091_20261106/THEORY1091.md','results/copytransport_1085_20261105/TRANSPORT_THEORY1085.md']
 files+=['results/banksweep_1094_20261106/'+f for f in ['FAMILY_FREEZE1094.json','FAMILY_DEFINITION1094.json','FAMILY_INPUT_SEAL1094.json','FAMILY_OUTPUT_SEAL1094.json','FAMILY_GRADE1094.json','RESIST_GRADE1094.json','PINS1094.json']]
 table=ROOT/read(ROOT/'results/free_select_1076_20261105/SELECTOR1076.json')['table']['path'];assert sha(table)==TABLE_SHA
 subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/fs1076_score.cpp'),'-o',str(G/'score')],check=True)
 q=read(ROOT/'results/banksweep_1094_20261106/A27_REPORT_QUALIFICATION1094.json')
 for p in [q['table'],*q['training']]:
  old=ROOT/p['path'];assert sha(old)==p['sha256'];dest=G/old.relative_to(ROOT/'generated/bs1094');dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(old.read_bytes())
 write(R/'A27_REPORT_QUALIFICATION1098.json',dict(report_only=True,table=pin(G/'readability27.npy'),training=[pin(G/f'books/A27_{b}.txt') for b in [11,84]],source=pin(ROOT/'results/banksweep_1094_20261106/A27_REPORT_QUALIFICATION1094.json')))
 write(R/'PINS1098.json',dict(start_utc=START.isoformat(),files=[pin(ROOT/p) for p in files],framed_packet_sha256=PACKET_SHA,selector_table=pin(table),selector_native=pin(G/'score'),A27_v3='REPORT_ONLY',owner_rule='98percent plus legal ciphertext equivalence, >=3/4 fresh plants, exact9bodyreencryption, strict nulls EMPTY; unique plaintext exact; freeze before plants and seal outputs before answers.',eye_unopened=True,workers=1,owned=['scripts/m88_1098*','generated/m88_1098/','results/marathon88_1098_20261106/','notes/MARATHON88_20261106.md','notes/IDEAS.md','README.md','data/research-map.json','research-map.html'],never_read_scientific=['ot1096','cd1089','lb1097','lb1095','longjob','m69_queue_1082']))
 rows=fold();mapcheck();clock('stage0_complete',observations=inv['observations'],reserved=len(chosen),missing_steps=inv['missing_steps'])
 checkpoint('pin decoder, owner rule, and safe source reservations',extra=['notes/IDEAS.md','research-map.html',*[r['path'] for r in rows]])
if __name__=='__main__':main()
