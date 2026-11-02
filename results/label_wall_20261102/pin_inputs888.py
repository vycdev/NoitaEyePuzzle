"""Exact read-only historical/public allowlist; no raw Eye directory scans."""
from common888 import *
paths=[
 ROOT/'AGENTS.md',ROOT/'notes/KEY_SCHEDULE_LABELS_20261102.md',ROOT/'notes/SOLVER_LEARNING_20261102.md',ROOT/'notes/ARC_SOLVER_LADDER_20261102.md',
 OLD/'LU.cpp',OLD/'common884.py',OLD/'partb884.py',OLD/'machine884.py',OLD/'controls_b884.py',
 OLD/'B_CURVE.json',OLD/'B_CURVE.csv',OLD/'B_TINY.json',OLD/'REPRODUCE.md',
 ROOT/'results/solver_learning_20261102/source880.py',
 ROOT/'results/arc_solver_ladder_20261102/physical867.py',
 ROOT/'results/eye_map_source_20261030/generated/books.json',
 OLD/'generated/source_plan.json',OLD/'generated/source_sampler867.dylib',
]
for row in read(OLD/'B_CURVE.json')['rows']:
 if row['L']<=32 or(row['L']==48 and row['status']=='UNKNOWN'):
  paths.extend([OLD/'generated/b_inputs'/(row['id']+'.json'),OLD/'generated/b_plants'/(row['plant_id']+'.json')])
for j,ell in enumerate((4,4,6,6,8,8,8,8)):paths.append(OLD/'generated/tiny'/('tiny'+str(j)+'_L'+str(ell)+'.json'))
write(D/'INPUT_PINS.json',dict(inputs=[pin(p)for p in sorted(set(paths))],forbidden='No raw Eye input, private fixture, historical Eye answer, game/save data or other-clone writes.',old_code_preserved=all(subprocess.check_output(['git','diff','--',str(p.relative_to(ROOT))],text=True)==''for p in paths if p.suffix in('.py','.cpp'))))
assert read(D/'BUILD.json')['code']==pin(D/'LU2.cpp'),'solver changed after precontrol pin'
checkpoint('input_and_solver_preservation_checked',files=len(set(paths)))
