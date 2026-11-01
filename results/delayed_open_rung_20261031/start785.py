print('785_START_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common785 import *
if not (D/'START.json').exists():save('START.json',dict(utc='2026-10-31T22:27:54Z',epoch=1793485674,limit_seconds=14400,delivery_reserve=1500,clock='UTC conservative awake on owner nonsleeping Mac'))
clock('stage0_before')
paths=['results/action_strength_dose_v2_20261030/THEORY.md','results/action_strength_dose_v2_20261030/worker621.cjs','results/action_strength_dose_v2_20261030/reused611/constructions599.cjs','results/action_strength_dose_v2_20261030/reused611/machines599.cjs','results/coded_reader_cover_v2_20261030/worker726.cjs','results/coded_reader_cover_v2_20261030/machines726.cjs','results/sparse_reader_dose_20261030/worker740.cjs','results/sparse_reader_dose_20261030/THEORY.md','results/sparse_reader_dose_20261030/pinned735/worker735.cjs','results/key_selected_return_20261031/boot754.py']
for directory,files in [('solver_portfolio_eye_20261031',['core765.py','methods753.py','direct749.py','mux765.py','watch765.cpp']),('fair_packet_redteam_20261031',['decoder774.cpp','cnf774.py','generate774.py','grade774.py','common774.py','sampler774.py','consumers774.py','worker774.py','COUNTER_AUDIT.json','GRADE_ROWS.json','CENSUS_ROWS.json']),('lazy_deck_search_20261031',['lazy773.cpp','BANK_PROOF.md','search773.py']),('low_density_discovery_20261031',['generated/code/model518.py','generated/code/source_bounds.py','generated/code/source_probability.py'])]:
 paths += ['results/'+directory+'/'+x for x in files]
save('INPUT_PINS.json',[dict(path=p,sha256=sha(REPO/p),bytes=(REPO/p).stat().st_size) for p in paths])
model=load('replay785',OLD/'generated/code/model518.py');co=json.loads((FAIR/'COHORT.json').read_text());rows=[]
for cell in ['OPEN_A3','OPEN_A4']:
 for r in [r for r in co if r['cell']==cell and r['fresh']][:4]:
  saved=json.loads((FAIR/f"generated/solver/packet{r['tag']}.input.json").read_text());pk,ans=model.plant(saved['params'],r['tag']);pk={'tag':r['tag'],'params':saved['params'],'ciphertext':pk['ciphertext']};assert objsha(pk)==objsha(saved)==r['input_sha'];rows.append(dict(tag=r['tag'],cell=cell,object_sha=objsha(pk),equal=True))
save('HISTORICAL_REGEN.json',rows)
save('PROTOCOL.json',dict(cells=CELLS,cap_cpu=240,census_draws=5000,all_bindings_draws=32,node_cap=20000,source='unchanged753',selection='first OPEN in shape; two A4 OPEN pilots removed first per family',weight=0,scope='synthetic only; no recovery gate credit',projection={'R3':{'kissat404':6,'sampler':0,'union':6},'R4':{'kissat404':2,'sampler':0,'union':2},'I4':{'kissat404':1,'sampler':0,'union':1},'I3':{'kissat404':2,'sampler':0,'union':2},'R4D0':{'kissat404':3,'sampler':0,'union':3}}))
save('REPAIRS.json',[])
save('CONTROL_CHECKLIST.json',[dict(name=x,kind=k,status='PENDING',receipt=None) for k,xs in [('VERDICT',['shape_input_only','CPU_cap','first_class_rival','truth_guard','separate_cells','report_only_exclusion','historical_exclusion','delay_parameter','zero_bound','first_not_recovery','threshold_6_8','join_unique_tags','instrument_gate','family_legality','sealed_control_ledger','finalizer','renderer','validator','integrated_serialized_rehearsal']),('DESCRIPTIVE',['action_counts','rail_shortcut','flatness','earlier_rungs','forecast','census_reducer','projection_score'])] for x in xs])
clock('stage0_checkpoint')
