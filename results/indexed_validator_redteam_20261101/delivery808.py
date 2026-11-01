import sys; print('STEP808_DELIVERY_STARTED', flush=True); import faulthandler; faulthandler.enable()
import datetime, hashlib, json, re, signal
from pathlib import Path
signal.alarm(0)
signal.setitimer(signal.ITIMER_REAL, 0)
D=Path(__file__).resolve().parent
ROOT=D.parents[1]
def digest(p):
    b=p.read_bytes()
    return dict(path=str(p.relative_to(ROOT)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def checkpoint(stage):
    with (D/'CHECKPOINTS.jsonl').open('a') as f:
        f.write(json.dumps(dict(stage=stage,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()),sort_keys=True)+'\n')
checkpoint('before_documentary_delivery')
gate=json.loads((D/'INPUT_GATE.json').read_text())
assert len(gate['supplied_file_metadata'])==28
assert all(x['exists'] and x['expected_bytes']==x['observed_bytes'] for x in gate['supplied_file_metadata'])
# Authenticate inherited804 metadata, without opening any scientific output.
allow_path=Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/indexed_residual_verifier_20261101/INPUT_ALLOWLIST.json')
allow=json.loads(allow_path.read_text())
meta_verify=[]
for pin in allow['inherited_manifest_pins']:
    p=Path(pin['path'])
    # Only the two permitted metadata files, not804 SPECIFICATION here.
    if p.name not in ('INPUT_ALLOWLIST.json','DOMAIN_FREEZE.json'):
        continue
    b=p.read_bytes()
    assert len(b)==pin['bytes'] and hashlib.sha256(b).hexdigest()==pin['sha256']
    meta_verify.append(dict(path=str(p),status='MATCH'))
# This is a mechanical documentary fold. Do not print or interpret pending claims.
ledger=ROOT/'notes/IDEAS.md'
ledger_before=digest(ledger)
old=ledger.read_text()
pending=sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md'))
folded=[]
for p in pending:
    block=p.read_text()
    if not block.strip():
        continue
    marker='<!-- verbatim pending fold: '+p.name+' -->'
    if marker in old:
        raise RuntimeError('Duplicate pending fold marker; preserve input for review')
    folded.append(digest(p))
    old += '\n\n'+marker+'\n'+block
    if not old.endswith('\n'): old+='\n'
summary='''## Daily summary — November 1, 2026, step808

The independent indexed-validator audit stopped because the allowed metadata does not describe the sixteen required adversarial cases.
The twenty-eight supplied files are present at their expected sizes, but no scientific case was evaluated.
An independent design and control plan were sealed, while the historical implementation and scientific results stayed unopened.
No readable Eye text, new cipher signal, or recovery credit appeared, and earlier failures remain preserved in the ledger.
The next task is to supply exact adversarial recipes or input pins before authorizing a fresh independent audit.

'''
row='''
## Step808 — indexed validator independent red-team, November 1, 2026

|ID|Hypothesis|Expected observation|Test|Result|Numerical line|
|---|---|---|---|---|---|
|808|The complete indexed passage validator can be independently certified on its exact frozen synthetic domain.|Every required recipe is available before control rehearsal and outcomes, followed by isolated controls, two passes and a complete historical comparison.|Metadata-only exact-path audit, independent untested algorithm/oracle/cost/control design seal, and owned-child interruption/collection rehearsal.|UNCLEAR — INPUT_LIMITED/INCOMPLETE; PROOF_PARTIAL; no scientific implementation/output certification or cadence credit.|28/28 supplied files present at expected sizes;0/16 adversarial recipes/pins specified;0/23,814 binary evaluations;0 pilot/main/rebuild/comparisons;0.404418 supervised preparation CPU seconds.|

[Step808 report](INDEXED_VALIDATOR_REDTEAM_20261101.md) preserves the exact blocker and five ranked unbuilt follow-ups. The required16 adversarial cases cannot be reconstructed from count16, sizes48/192 and settingsL24,s0/3. No replacement, hidden807 access or late exemption occurred. The proposed bound still requires candidate/provenance accounting; expanded edges/output can be quadratic and the independent oracle has a separate cost. UNKNOWN_RESIDUAL stays incomplete;807 is not retrospectively repaired and798 census remains unauthorized. No readable Eye text, family points, recovered bits or recovery credit.
'''
assert '## Step808 — indexed validator independent red-team' not in old
ledger.write_text(summary+old+'\n'+row)
for p in pending:
    if p.read_text().strip(): p.unlink()
# Select an existing relevant node by documentary evidence path only; never use
# its scientific fields as evidence in the independent audit.
mp=ROOT/'data/research-map.json'
mp_before=digest(mp)
data=json.loads(mp.read_text(encoding='utf-8-sig'))
priority=['INDEXED_RESIDUAL_VERIFIER_20261101','INTERVAL_INCIDENCE_VALIDATOR_20261101','DONOR_CONTEXT_THEOREM_20261101','JOINT_SOURCE_CENSUS_20261101']
selected=None
for match in priority:
    candidates=[node for node in data['nodes'] if any(match in e.get('path','') for e in node.get('evidence',[]))]
    if candidates:
        selected=candidates[0];break
if selected is None:
    raise RuntimeError('No existing indexed/context map node; do not invent a node')
suffix=' Step808 independent certification is INPUT_LIMITED/INCOMPLETE: permitted metadata has no recipes or frozen pins for16 required adversarial cases;0 scientific evaluations, pilot, rebuild or historical comparisons. No cadence or census authorization.'
selected['observed']+=suffix
selected['limits']+=' Step808 has only a sealed untested design and metadata gate, not an implementation/output seal or independent complexity certification; its proof remains partial.'
selected['next']='Publish exact adversarial recipes/input pins as permitted metadata, then obtain direction for a fresh independent certification; preserve all historical failures.'
selected.setdefault('evidence',[]).append(dict(path='notes/INDEXED_VALIDATOR_REDTEAM_20261101.md',label='Step808: independent certification input-limited before pilot'))
mp.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
readme='''# Noita Eye Messages

**Unsolved; no readable Eye text or key recovered.** [Step808](notes/INDEXED_VALIDATOR_REDTEAM_20261101.md) stopped independent validator certification because the permitted metadata lacks recipes or frozen input pins for sixteen required adversarial cases.

**INPUT_LIMITED/INCOMPLETE.** All twenty-eight supplied files exist at their expected sizes, but no scientific case, pilot, rebuild or historical comparison ran. An independent design was sealed; historical807 scientific material remains unopened. The full indexed complexity claim remains unverified, and earlier failures and census restrictions stay in force.

See the [ledger](notes/IDEAS.md), [research map](research-map.html), prior [step805 replication](notes/NATIVE_SEGMENTATION_REDTEAM_20261101.md), and unchanged [98% plus proven-equivalence gate](AGENTS.md).

Next: Publish exact adversarial recipes or input pins before a fresh independent certification run.
'''
(ROOT/'README.md').write_text(readme)
receipt=dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),metadata_authentication=meta_verify,folded_pending=folded,ledger_before=ledger_before,map_before=mp_before,updated_existing_map_node=selected['id'],scientific_ledger_reading=False,documentary_only=True,step807_scientific_access=False,initial_discovery_deviation='Filename-only traversal of scripts/notes/results before exact-path discovery; no scratch or scientific807 contents read.')
(D/'DELIVERY.json').write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n')
checkpoint('after_documentary_delivery')
print(json.dumps(dict(folded_files=[x['path'] for x in folded],updated_existing_node=selected['id'],supplied_size_matches=28,inherited_metadata_pins_verified=len(meta_verify))),flush=True)
