from common747 import *
from analysis747 import seal_state
import shutil
clock('logic_repair1_before')
dest=G/'initial_placement_attempt';dest.mkdir(exist_ok=False)
for name in ['screen','screen_regenerated','counter_replay_empty']:
 p=G/name
 if p.exists():shutil.move(str(p),dest/name)
for name in ['SCREEN_TABLES.json','SCREEN_TABLES.md','SCREEN_PAIRED_RECOVERY.json','J_RETENTION_S0.json','SELECTION.json','SCREEN_CHECKPOINT.json','SCREEN_AUDIT.json','FULL_COUNTER_REPLAY.json','CARRIAGE.json','SOURCE_AUDIT.json','SOURCE_CONSTRUCTION_SEAL.json']:
 p=P/name
 if p.exists():shutil.move(str(p),dest/name)
for name in ['source_audit.jsonl','carriage_rows.jsonl']:
 p=G/name
 if p.exists():shutil.move(str(p),dest/name)
for name in ['PROTOCOL.json','PRE_SCREEN_SEAL.json','CONTROL_CHECKLIST.json']:
 if (P/name).exists():shutil.copyfile(P/name,dest/name)
x=load(P/'REPAIRS.json');x['wrong_value_logic'].append(dict(issue='At200 the initial fixed finite packing optimizer returned its feasible warm-start geometry with zero ties on both emphasized pairs, rather than a weighted placement sampler. Declared counts were correct but this placement did not adequately implement the requested proportional law.',fix='Replace200 fallback by fixed16-sweep two-run updates. Each replacement pair is drawn with18:11:37/34 or uniform weights among legal candidates, clock uniform, second run conditioned feasible;32 attempts then retain old run. All geometry stays outside map/forks, disjoint and total200. No stationary-mixing or exact marginal-quota claim. Fresh full source audit and64 paired screen blocks747150000+ across every machine/dial/placement. Initial screen and partial slow audit are excluded and preserved.',fresh_namespace=747150000));save('REPAIRS.json',x)
x=load(P/'PROTOCOL.json');x['placement200']='Logic repair1: weighted fixed16-sweep two-run geometry updates from pre-cipher feasible200 witness,32 proposal attempts per update. Body pair sampled with stated weights among feasible choices, clock uniform. Finite nonstationary sampler; saturation and empirical per-pair budgets are reported. No fixed optimized template.';x['fresh_screen_base']=747150000;save('PROTOCOL.json',x)
x=load(P/'CONTROL_CHECKLIST.json');x['late_descriptive']=[];save('CONTROL_CHECKLIST.json',x);seal_state()
save('REDRAW_FREEZE.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files=[pin(P/n) for n in ['source747.py','gibbs747.cpp','PROTOCOL.json','worker747.cjs','machine740.cjs','CONTROL_LEDGER.json','REPAIRS.json']],fresh_namespace=747150000,all_initial_screen_outputs_excluded=True))
clock('logic_repair1_checkpoint')
