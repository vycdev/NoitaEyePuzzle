from common902 import *
import subprocess
S=ROOT/'results/small_key_solver_20261102'
FILES=[S/n for n in ['independent898.py','search898.cpp','runtime898.py','checker898.py','prepare898.py','score898.py','nulls898.py','source759_898.cpp','SCORE.md','SCORE27.json','SCORE30.json','PILOT_RANKS.json','GATE.json']]
FILES += [ROOT/'results/k0_redteam_dose_20261102'/n for n in ['reuse881.py','plans881.py','common881.py','pretext881.py']]
FILES += [ROOT/'results/grammar_map_20261102'/n for n in ['anchors_sb871.py','sb871.py']]
FILES += [ROOT/p for p in ['results/repeat_map_20261029/EYE_REPEAT_MAP.json','results/coded_input_deck_20261030/PASSAGE_POSITIONS.json','results/eye_return_ties_20261030/SITES.json','results/marathon53_20261102/PROPOSALS.md','results/marathon53_20261102/KEY_BITS.json']]
checkpoint('stage0_before')
rows=[]
for p in FILES:
 rel=str(p.relative_to(ROOT));b=p.read_bytes();committed=subprocess.check_output(['git','show','HEAD:'+rel]);assert b==committed,('uncommitted dependency',rel)
 rows.append(dict(path=rel,bytes=len(b),sha256=sha(p),HEAD_byte_match=True))
write(R/'PINS.json',dict(base_commit=subprocess.check_output(['git','rev-parse','HEAD']).decode().strip(),files=rows,unchanged_898=['independent898.py','search898.cpp','checker898.py'],unchanged_881_plan_builders=['sb871.plan (SB3L/I_ARC)','anchors_sb871.plan(K0P) (FSL)'],forbidden_access=0,initial_discovery_exception='Initial filename-only rg --files results exceeded exact-path discovery scope. No discovered private fixture or raw Eye content was read/hashed. Later reads restricted to named task files and dependency receipts.'))
d=dict(b_training_book_calibration=False,b_diagnosis='Refuted literally: prepare898.prepare assigns seq from pg1661/pg10481 before samples closes over seq. Calibration and held-out intervals are from each plant book, not T. Defect is book overlap of C,H,P, not calibration on T.',a_NONE='Confirmed: unchanged759 32-sweep Gibbs on NONE_0 plan, encoded with a legal B2 key, scored by its generating 4gram LM.',c_shared_openings='Confirmed: drawplant splits a contiguous public passage into nine bodies without imposing TREE. All four initial warmup positions can collapse under Eye framing.',d_capped_nulls='Confirmed: all four replacement NONE searches capped at110s, unresolved rather than rejections.',old_failed_truths=[dict(stage='pilot',case='pilot_4_PLANT',A=30,margin=-45.324),dict(stage='gate',case='gate_2_PLANT',A=30,margin=-22.6277989377607)],new_floor_rescore='pending stage1 calibration; report-only, never regrades898',source_issue='881 SB3L and FSL fill equality-class plans using unchanged759 4gram Gibbs; they do not paste verbatim book passages. Step902 will preserve this source implementation and report its readability separately from verbatim natural-book diagnostics.')
write(R/'DIAGNOSIS.json',d)
# Load ONLY unchanged plan code with side-effect-free common module, never old controllers.
common=types.ModuleType('common871');common.__dict__.update(globals());common.D=R;common.G=G;common.ROOT=ROOT;sys.modules['common871']=common
sb=load('sb871',ROOT/'results/grammar_map_20261102/sb871.py');anc=load('anchors_sb871',ROOT/'results/grammar_map_20261102/anchors_sb871.py')
for name,machine in [('REAL27','I_ARC'),('REAL30','K0P')]:
 p=anc.plan(machine);write(G/(name+'.json'),p)
 assert all(p['ids'][OFF[i]+t]==p['ids'][OFF[j]+t] for i,j,f in TREE for t in range(f))
 assert all(p['ids'][OFF[i]+f]!=p['ids'][OFF[j]+f] for i,j,f in TREE)
# NONE uses the exact898 copied synthetic plan; validate rather than importing old side effects.
p=read(S/'generated/NONE_0.json');assert not p['sites'] and not p['clauses'];write(G/'NONE.json',p)
write(R/'PLANS.json',{n:dict(sha256=sha(G/(n+'.json')),groups=len(read(G/(n+'.json'))['groups']),sites=len(read(G/(n+'.json'))['sites'])) for n in ['REAL27','REAL30','NONE']})
checkpoint('stage0_complete',plan_bytes_unchanged=True,diagnosis_b='refuted_training_overlap;confirmed_plant_book_overlap')
