"""Step940 exact allowlist pins, legacy synthetic replay, and prior catalogue."""
from m61_common import *
import subprocess
from m61_legacy_search import solve

OLD=ROOT/'results/m60_eye_run_20261102'
CATALOGUES=[ROOT/f'results/marathon{n}_20261102/PROPOSALS.md' for n in range(50,58)]
CATALOGUES += [ROOT/'results/b2_eye_crib_20261102/MENU.md',ROOT/'results/marathon59_decode_20261102/PROPOSALS.md',ROOT/'results/marathon60_20261102/PROPOSALS.md']

def main():
 checkpoint('stage0_before');start=time.monotonic()
 assert subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip().startswith('7db7a3aa')
 paths=[ROOT/'scripts/m60_frame.py',ROOT/'scripts/m60b_frame.py',ROOT/'scripts/m60_native.cpp',ROOT/'scripts/m60b_recount_native.cpp',ROOT/'results/small_key_longjob_20261102/READABILITY_V3.md',ROOT/'results/natural_forms_20261102/vendor/core751.cpp',ROOT/'scripts/marathon8b_card_20261029.py',ROOT/'results/c1k1_keygate_20261102/SCREEN_PROTOCOL.json']
 for directory in ['marathon60_20261102','m60_eye_run_20261102']:
  paths.extend(sorted((ROOT/'results'/directory).glob('GATE_*.md')))
  paths.extend(sorted((ROOT/'results'/directory).glob('EYE_RUN_*.md')))
 hashes={str(p.relative_to(ROOT)):sha(p) for p in paths}
 assert sha(ROOT/'results/small_key_longjob_20261102/READABILITY_V3.md')=='cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69'
 assert sha(ROOT/'scripts/m61_core751.cpp')==sha(ROOT/'results/natural_forms_20261102/vendor/core751.cpp')
 lines=['# Personas and mechanisms already used in Marathons50–60','', 'Exact catalogues reviewed; roles belong to one author, not independent agents. All table mechanism rows, model bullets, and persona headings are transcribed below; detailed prior clauses remain in the pinned originals. M56/M57 stopped before proposals.','']
 cats=[]
 for p in CATALOGUES:
  s=p.read_text();cats.append(dict(path=str(p.relative_to(ROOT)),sha256=sha(p)))
  lines.extend(['## '+str(p.relative_to(ROOT)),''])
  for line in s.splitlines():
   if line.startswith(('#','- **','**')) or (line.startswith('|') and not re.match(r'^\|[\s:|-]+\|?$',line)) or ('persona' in line.lower() and len(line)<500):lines.append(line)
  lines.append('')
 # The ledger is a permitted summary input, never the private scratch tree.
 ledger=(ROOT/'notes/IDEAS.md').read_text();focus=[]
 for i,line in enumerate(ledger.splitlines()):
  if re.search(r'Marathon\s*(?:5[0-9]|60)|marathon(?:5[0-9]|60)|dihedral|M[oö]bius|pneumatic|crystallograph|robotic.grasp|sailing.navigation|multiplicative.affine',line,re.I):focus.append(dict(line=i+1,text=line))
 (R/'USED_M50_M60.md').write_text('\n'.join(lines)+'\n')
 write(R/'NOVELTY_INPUTS.json',dict(catalogues=cats,ledger_sha256=sha(ROOT/'notes/IDEAS.md'),ledger_lines=len(ledger.splitlines()),focused_ledger_rows=focus,scope='Exact complete mechanisms relative to these catalogues; not worldwide invention.'))
 write(R/'PINS.json',dict(commit='7db7a3aa',files=hashes,C5_floors=dict(passages=18,extras=13,max_offsets=4,closures=69,noncommuting=119,triangle_agreements=25),triangle_failures_required=0,core751_byte_identical=True,no_eye_array_read=True))
 # This explicitly requested historical SYNTHETIC plant is the only old packet.
 ip=OLD/'generated/inputs/E5_0_PLANT.json';op=OLD/'generated/outputs/E5_0_PLANT.json'
 commitment=read(OLD/'GATE_E5_INPUT_COMMITMENT.json');expected=commitment['inputs'][0]['input_sha256'];assert sha(ip)==expected
 packet=read(ip);out=solve(packet,report_pairs=commitment['inputs'][0]['report_pairs']);dest=G/'controls/938_E5_0_replay.json';write(dest,out)
 write(R/'REPLAY_SEAL.json',dict(output_sha256=sha(dest),before_historical_output_read=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
 previous=read(op)
 for field in ['stats','candidates','accepted_indices','selected']:assert out[field]==previous[field],field
 answer=read(OLD/'generated/answers/E5_0.json');best=out['candidates'][out['selected']]
 assert best['plaintext']==answer['plaintext']
 from m61_legacy_models import inverse,encode
 assert inverse('E5',best['key'],packet['ciphertext'])==best['plaintext'] and encode('E5',best['key'],best['plaintext'])==packet['ciphertext']
 write(R/'REPLAY.json',dict(label='PASS',model='E5',input_sha256=expected,output_sha256=sha(dest),full_legal=out['stats']['full_legal'],admitted=len(out['accepted_indices']),correct=1027,exact_stats_candidates_decisions_selection=True,exact_reencryption=True,source='938 E5 gate plant0, synthetic only'))
 charge('stage0_pins_replay',time.monotonic()-start);checkpoint('stage0_complete')

if __name__=='__main__':main()
