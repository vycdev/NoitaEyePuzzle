"""Pin Noita puzzle decoder and reserve source IDs before fresh plants."""
from bs1094_common import *
STEPS={1004,*range(1006,1095)}
DENY=['joint_long','jl964','longjob','long_job','long-job','lj1050','1045','1050','tt1015','tolerant_windows_1015','cl_census_anneal_1035','/generated/','/raw/','/truth/','/answers/','m69_queue_1082']
def main():
 clock('stage0_before')
 node=next(n for n in ast.parse((ROOT/'scripts/an1063_stage0.py').read_text()).body if isinstance(n,ast.FunctionDef) and n.name=='audit')
 src=ast.unparse(node).replace("'-e', '\"reserved_or_used_book_ids\"'","'-e', '\"reserved_or_used_book_ids\"', '-e', '\"books\"'")
 exec(compile(src,'corrected1066metadata1094','exec'),globals());inv=globals()['audit']('1094')
 # The1093supplement includes neighboring metadata and the formerly live1092descriptor.
 prior=read(ROOT/'results/wiresel_1093_20261106/RESERVATIONS1093.json')
 supplement=read(ROOT/'results/wiresel_1093_20261106/FRESHNESS_SUPPLEMENT1093.json')
 inv['ids']=sorted(set(inv['ids'])|set(prior['reserved_ids'])|set(prior['used_ids'])|set(prior['direct1092']['reserved_ids'])|set(prior['direct1092']['used_ids']))
 inventory=read(G/'freshness_1094_inventory.json');inventory['ids']=inv['ids'];write(G/'freshness_1094_inventory.json',inventory)
 training={22408,26734,25780,45723,21415,5803};used=set(inv['ids']);chosen=[i for i in range(60000,77000) if i not in used|training][:160];assert len(chosen)==160
 write(R/'RESERVATIONS1094.json',dict(before_any_new_plant=True,reserved_ids=chosen,used_ids=[],books=[dict(book=v,slot=i//80,candidate=i%80) for i,v in enumerate(chosen)],required_steps=sorted(STEPS),selector_training_ids=sorted(training),audit={k:v for k,v in inv.items() if k not in ['ids','hashes']},neighbouring_supplement=pin(ROOT/'results/wiresel_1093_20261106/FRESHNESS_SUPPLEMENT1093.json'),prior_direct1092=prior['direct1092'],scope='Corrected1066safe committed top-level metadata, including1093neighbor supplement; explicit used_ids and books. Protected long-job aliases filtered BEFORE reads. Own1094not yet committed. Freshness conditional on accessible metadata.'))
 files=['AGENTS.md','notes/MARATHON87_20261106.md','notes/WIRESELECT_20261106.md','scripts/m87_1091_common.py','scripts/m87_1091_models.py','scripts/m87_1091_census.py','scripts/m87_1091_source.py','scripts/m87_1091_recount.py','scripts/ws1093_campaign.py','scripts/ws1093_select.py','scripts/fs1076_selector.py','scripts/fs1076_score.cpp','scripts/m86_1084_nulls.py','scripts/c1k1_eye_frame933.py','scripts/ec1075_readability.py','results/free_select_1076_20261105/SELECTOR1076.json','results/exact_census2_1075_20261105/A27_V3_PIN1075.json']
 files+=['results/marathon87_1091_20261106/'+f for f in ['THEORY1091.md','CANDIDATES_FREEZE1091.json','DECODE_FREEZE1091.json']]
 files+=['results/wiresel_1093_20261106/'+f for f in ['SELECT_FREEZE1093.json','RETRO1093.json','GATES1093.json','EYE_SUMMARY1093.json','RESERVATIONS1093.json','FRESHNESS_SUPPLEMENT1093.json']]
 table=ROOT/read(ROOT/'results/free_select_1076_20261105/SELECTOR1076.json')['table']['path'];assert sha(table)==TABLE_SHA
 subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/fs1076_score.cpp'),'-o',str(G/'score')],check=True)
 # Copy only qualified report-only public table/source cache, preserving exact hashes.
 q=read(ROOT/'results/wiresel_1093_20261106/A27_REPORT_QUALIFICATION1093.json')
 for p in [q['table'],*q['training']]:
  old=ROOT/p['path'];assert sha(old)==p['sha256'];dest=G/old.relative_to(ROOT/'generated/ws1093');dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(old.read_bytes())
 write(R/'A27_REPORT_QUALIFICATION1094.json',dict(status='PASS',report_only=True,table=pin(G/'readability27.npy'),training=[pin(G/f'books/A27_{b}.txt') for b in [11,84]],source_qualification=pin(ROOT/'results/wiresel_1093_20261106/A27_REPORT_QUALIFICATION1093.json')))
 write(R/'PINS1094.json',dict(start_utc=START.isoformat(),files=[pin(ROOT/p) for p in files],selector_table=pin(table),selector_native=pin(G/'score'),A27_v3='Report only',eye_unopened=True,owned=['scripts/bs1094*','generated/bs1094/','results/banksweep_1094_20261106/','notes/BANKSWEEP_20261106.md','notes/IDEAS.md','README.md','research-map.html'],read_only=['m87_1091','ws1093','cd1089','bf1092','jp1088','otherclones','longjob','m69_queue_1082'],adapters=[pin(p) for p in (ROOT/'scripts').glob('bs1094*.py')]))
 freeze=read(ROOT/'results/wiresel_1093_20261106/SELECT_FREEZE1093.json');freeze.update(gate_seeds={'RESIST':1094100000},recipe_order=['RESIST'],maximum_advancing=1,source_slots='RESISTslot0; FAMILYslot1;80candidateIDs each,first4qualifyingpublicprosebooks,source-onlyrejections,nooutcomeredraw.',retro='1093retroreport-only; no gate credit.',time_limits_minutes=[15,50,85,160,190,210],before_any_new_plant=True)
 write(R/'RESIST_FREEZE1094.json',freeze)
 rows=fold();mapcheck();clock('stage0_complete',reserved=len(chosen),observations=inv['observations'],missing_steps=inv['missing_steps'])
 checkpoint('pin frozen decoder and disjoint source reservations',extra=['.gitignore','notes/IDEAS.md','research-map.html',*[r['path'] for r in rows]])
if __name__=='__main__':main()
