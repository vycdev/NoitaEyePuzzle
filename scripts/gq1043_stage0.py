from gq1043_common import *
clock('stage0_start')
assets=[P40/(n+'.json')for n in ['PLANTS1040','PRIORS1040','ENGINE1040','PINS1040','PRIOR_VERIFICATION1040','RECOUNT1040']]
assets += [OLD/(n+'.json')for n in ['ENGINE1029','ARM_FREEZE1029','ARM_SELECTION1029','ARM_OUTPUT_SEAL1029','REPLAY_BUILD1029']]
assets += [H13/'MODELS1013.json',P25/'PILOT_INPUT_SEAL1025.json',ROOT/'results/cl_short_1035_20261104/SCOPE_AUDIT1035.json',ROOT/'results/hybrid_naming_1019_20261104/BUILD1019.json']
assets += [ROOT/'scripts'/n for n in ['gp1040_engine.cpp','gp1040_prior.hpp','gp1040_model.cpp','gp1040_scores.py','gr1029_engine.cpp','gr1029_arms.py','gr1029_anatomy.py','rt1023_common.py','rt1023_engine.cpp','m76_1025_oracle.cpp']]
verified=[]
def add(z):check(z);assets.append(Path(z['path']));verified.append(z)
for c in read(P40/'PLANTS1040.json')['cases']:
 for k in ['input','answer','null','null_certificate']:add(c[k])
for z in read(P40/'PRIORS1040.json')['models']:add(z['model']);add(z['training'])
for k in ['binary','source','header','parent']:add(read(P40/'ENGINE1040.json')[k])
for z in read(H13/'MODELS1013.json')['models']:add(z)
for z in read(P25/'PILOT_INPUT_SEAL1025.json')['inputs']+read(P25/'PILOT_INPUT_SEAL1025.json')['answers']:add(z)
for r in read(OLD/'ARM_OUTPUT_SEAL1029.json')['records']:
 if r['arm']=='B':
  for k in ['input','output','binary','model']:add(r['call'][k])
for k in ['source','binary']:add(read(OLD/'REPLAY_BUILD1029.json')[k])
assets += [ROOT/'results/hybrid_naming_1019_20261104/generated/batch_engine',P40/'generated/models/model_tool']
write(R/'PINS1043.json',dict(status='PASS',start_utc=START.isoformat(),utc=dt.datetime.now(dt.timezone.utc).isoformat(),files=[pin(p)for p in dict.fromkeys(assets)],verified_inherited_seals=len(verified),answer_content_opened=False,workers=1,machine_budget_minutes=170,closeout_minutes=20,awake_limit_hours=3.5,owned=['scripts/gq1043_*','results/grow_replay_1043_20261105/','notes/GROW_REPLAY_20261105.md','notes/pending/step1043_IDEAS_ROWS.md'],protected_namespaces_untouched=True,freshness_filter='1035 corrected: joint_long*, jl964, longjob, long_job excluded before discovery; no book audit needed before conditional Stage3'))
clock('stage0_complete')
