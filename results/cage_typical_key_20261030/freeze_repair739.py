from common739 import *
import shutil
clock('logic_repair_freeze_before')
checkseal('PRE_BLOCK_SEAL.json')
old=D/'initial_attempt';old.mkdir(exist_ok=False)
for p in D.iterdir():
 if p.is_file() and (p.name.startswith(('SCREEN','MAP_CONTROL','STAGE_STATUS','FIRST_BLOCK_AUTHORIZATION','PRE_BLOCK_SEAL','VALIDATION_MAP','VALIDATION_SCREEN')) or p.name=='VERDICT.json'):shutil.copy2(p,old/p.name)
if (old/'VERDICT.json').exists():shutil.copy2(old/'VERDICT.json',old/'DESCRIPTIVE_VERDICT.json')
fault=dict(status='FAILED_CONTROL',attempt='initial',logic_fault_number=1,wrong_control_value='FIRST_BLOCK_AUTHORIZATION all_requested_preblock_consumers_rehearsed=true overstated coverage',reason='Complete nine-body analysis739.score and the whole validation739.audit orchestration had not been rehearsed end to end before initial natural source blocks; their parts, corner/E and row finalizer had been tested.',action='Preserve all initial outputs without regrading; one allowed logic repair completes raw-packet/whole-validator controls before independent replacement source IDs. Original numerical consumers, five laws, dials, thresholds, key/source priors and mass-key tests are unchanged.',replacement_bases=dict(map_control=739500000,screen=739600000,pilot=739700000,main=739800000),initial_natural_outcomes_used_for_tuning=False)
save('CONTROL_COVERAGE_REPAIR.json',fault);save('VERDICT.json',{s:dict(verdict='FAILED_CONTROL',weights={}) for s in ('all','en','fi')},old)
r=load(D/'REPAIRS.json');assert not r['logic'];r['logic']=[fault];save('REPAIRS.json',r)
p=load(D/'PROTOCOL.json');p['attempt']='fresh_replacement_after_one_allowed_logic_repair';p['initial_source_attempt']='FAILED_CONTROL; archived and uncredited';p['replacement_map_control_base']=739500000;p['screen']['base']=739600000;p['pilot']['base']=739700000;p['main']['base']=739800000;p['unchanged']='law,transport,letter map,source,key prior,all numerical consumers and all thresholds; mass tests unchanged';save('REPAIRED_PROTOCOL.json',p)
# Store pre-replacement intent now; it becomes READY only after all new controls pass.
save('REPAIRED_ATTEMPT.json',dict(status='CONTROLS_PENDING',source_draws_so_far=0,utc=dt.datetime.now(dt.timezone.utc).isoformat(),logic_repairs_used=1,remaining_logic_repairs=0))
clock('logic_repair_freeze_checkpoint')
