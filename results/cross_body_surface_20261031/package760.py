print('760_SCRIPT_ENTERED',flush=True)
import faulthandler;faulthandler.enable();faulthandler.dump_traceback_later(80,repeat=True)
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common760 import *

def main():
 t=time.monotonic();clock('package_before',delivery=True)
 inputs={str(path):path for path in [PROSE/'packets.jsonl',PROSE/'nulls.jsonl',MAP/'packets.jsonl',ROOT/'results/eye_return_ties_20261030/generated/main/packets.jsonl',ROOT/'results/eye_return_ties_20261030/generated/screen/packets.jsonl',ROOT/'results/map_corner_confirm_20261031/generated/placement/packets.jsonl',ROOT/'results/marathon38_20261031/generated/menu/packets.jsonl',ROOT/'results/return_tie_statistic_20261031/generated/fresh/packets.jsonl',ROOT/'results/repeat_map_delay_tension_20261030/generated/main/packets.jsonl']}
 save('INPUT_MANIFEST.json',dict(raw_Eye_hashed=False,files=[dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p))for p in inputs.values()]))
 files=[p for p in sorted(G.rglob('*'))if p.is_file()and p.name!='.DS_Store' and not(p.name.startswith('package760.py')and p.suffix=='.log')];save('GENERATED_MANIFEST.json',dict(files=[dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p))for p in files],excluded_volatile=['Current package760.py launcher log; it is still being written during this snapshot. Later delivery-only logs may be added.'],regeneration='See REPRODUCE.md; data are saved source packets only. No cipher/source/key draws.'))
 save('CODE_MANIFEST.json',dict(files=[dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p))for p in sorted(P.glob('*'))if p.is_file()and p.suffix in('.py','.cjs')],dependencies=dict(python=sys.version,numpy=np.__version__),all_raw_eye_opens=load(P/'CONTROL_LEDGER.json')['eye_open_attempts']))
 clock('package_checkpoint',delivery=True)
if __name__=='__main__':main()
