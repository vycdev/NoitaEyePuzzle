print('781_CONTROL_REPAIR_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib,shutil
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common781 import *
clock('logic_repair2_before');retired=G/'retired_uniform_tail_control';retired.mkdir(exist_ok=False)
shutil.move(str(G/'pilot_refs'),str(retired/'pilot_refs'))
names=['STAGE4_REFERENCES_PART0.json','STAGE4_REFERENCES_PART1.json','INSTRUMENT.json','KILL_CONTROLS.json','REFERENCE_TABLES.json','OWN_NULL_CONTROLS.json','STAGE4_CHECKPOINT.json','PRE_STUDY_ARM_SEAL.json','CONTROL_CHECKLIST.json','CONTROL_LEDGER.json','CONTROL_LEDGER.sha256']
for name in names:
 p=D/name
 if p.exists():shutil.copyfile(p,retired/name)
if (G/'prearm_null_controls.jsonl').exists():shutil.move(str(G/'prearm_null_controls.jsonl'),str(retired/'prearm_null_controls.jsonl'))
st=state();st.update(controls_done=False,failed_control=False,instrument=False,logic_repairs=2,complete=False,source_failure_rates={},source_attempts=0,source_drops=0);seal(st)
save('LOGIC_REPAIR2_FREEZE.json',dict(clock=clock('logic_repair2_frozen'),issue='The intended uniform negative control randomized only suffixes after OPEN+1, leaving natural-text prefix-node letters. It therefore was not uniform on all allowed text positions.',counterexample='Its root character is fixed by the public corpus rather than uniform over the alphabet. Every node on a unary prefix path likewise has a corpus-fixed value.',correction='For every prefix-trie parent, sample its child-node letters uniformly without replacement. Different parents sample independently. Every node has uniform marginal; sibling distinctness preserves the exact public opening tree. Reject only forbidden same-clock24, as before. No Eye map/site/window enters this control.',proof='Uniform without-replacement child assignment is invariant under all alphabet relabelings, so each child has probability1/A for each letter. Distinct child labels preserve the exact fork position. Once branches split, their parent nodes differ and later letters are independent.',changes=['UNIFORM kill control only','Fresh source/key/reference/control trial base1783000000+ replaces1781000000+'],unchanged=['Twelve writing laws','A screen and selection','CM/MF and every detector/reducer','759 key law and source references','BAND/REPEAT kill thresholds','instrument and verdict rules','public books'],retired=str(retired.relative_to(D)),fresh_redraw='All256 baseline/reference trials and64 negative controls per machine, including prepared writing-law sources, redrawn. No study-arm ciphertext had been emitted.',logic_repairs_charged=2,no_value_repairs=0,code_pins={n:sha(D/n) for n in ['channel781.cjs','cohort781.py','cipher781.py','reduce781.py','source781.cjs']}))
