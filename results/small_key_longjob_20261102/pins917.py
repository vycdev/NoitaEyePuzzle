from common917 import *
import subprocess,shutil
checkpoint('stage0_before');t=time.monotonic();files=[]
def pin(src,dst):
 src=ROOT/src;dst=G/'pins'/dst;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst)
 files.append(dict(source=str(src.relative_to(ROOT)),copy=str(dst.relative_to(R)),bytes=dst.stat().st_size,sha256=sha(src)));assert sha(dst)==files[-1]['sha256']
for n in ['independent898.py','search898.cpp','checker898.py']:
 pin('results/small_key_solver_20261102/'+n,'898/'+n)
for n in ['search904.cpp','filler904.py','plan904.py','readability904.py','runtime904.py','heldout904.py','nulls904.py','source759_904.cpp','READABILITY.md','READABILITY_FREEZE.json','CALIBRATION.json','PRUNE_CONTROLS.json','PILOT.json','PILOT_INPUT_COMMITMENT.json']:
 pin('results/small_key_gate2_20261102/'+n,'904/'+n)
for n in ['OPENINGS.json','pilot_inputs/pilot_0_PLANT.json','pilot_outputs/pilot_0_PLANT.json','pilot_sealed_answers/pilot_0_PLANT.json']:
 pin('results/small_key_gate2_20261102/generated/'+n,'904/'+n)
for n in ['BOOKS.json','books902.py','source902.py','common902.py']:
 pin('results/small_key_gate_20261102/'+n,'902/'+n)
for n in [f'pg{b}.txt' for a,sets in SETS.items() for ids in sets.values() for b in ids]+[f'{kind}{b}.{ext}' for a,sets in SETS.items() for ids in sets.values() for b in ids for kind,ext in [('text','txt'),('seq','npy')]]+[f'{k}{a}.{ext}' for a in [27,30] for k,ext in [('lm','npy'),('lex','json')]]:
 pin('results/small_key_gate_20261102/generated/'+n,'books/'+n)
shutil.copyfile(D904/'OPENINGS.json',G/'OPENINGS.json')
# Task-owned adaptations; byte-identical originals remain in ignored pins.
(R/'filler917.py').write_text((D904/'filler904.py').read_text().split('def full_attempt')[0].replace('from common904 import *','from common917 import *'))
(R/'source917.py').write_text((D904/'readability904.py').read_text().split('# A finite family')[0].replace('from filler904 import *','from filler917 import *'))
s=(D904/'heldout904.py').read_text();(R/'salad917.py').write_text(s[:s.index('\ndef run():')].replace('from readability904 import *','from source917 import *'))
rt=(D904/'runtime904.py').read_text().replace('from readability904 import *','from source917 import *').replace("R/'encoder898_reused904.py'","S/'independent898.py'").replace("R/'CALIBRATION.json'","D904/'CALIBRATION.json'")
(R/'replay_native917.py').write_text(rt)
for src,dst in [(D904/'search904.cpp',G/'search904.dylib'),(S/'search898.cpp',G/'search898.dylib'),(D904/'source759_904.cpp',G/'source759.dylib')]:
 subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(src),'-o',str(dst)],check=True)
write(R/'PINS.json',dict(base_commit=subprocess.check_output(['git','rev-parse','HEAD']).decode().strip(),files=files,external_longjob_rule=dict(path='/Users/vycdev/eyeloop/LONGJOB.md',sha256=sha('/Users/vycdev/eyeloop/LONGJOB.md')),raw_eye_reads=0,private_reads=0))
charge('stage0_copy_compile',time.monotonic()-t);checkpoint('stage0_pins_complete',files=len(files))
