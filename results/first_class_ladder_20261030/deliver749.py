"""Late descriptive delivery wrapper; frozen solving/grading/labels stay intact."""
import importlib.util,json,math,statistics
from pathlib import Path
import finish749 as f
import display749
display749.install(f)
from runtime749 import *

# Independent regeneration from the exact pinned pure-stdlib generator. No scipy
# import is needed to reconstruct a seed; the resulting input/answer bytes must
# equal those from the pinned make_case adapter, which is the tested invariant.
spec=importlib.util.spec_from_file_location('regen749',ROOT/'generated/code/model518.py');old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
def regenerate(N,A,m,scale,tag):
 p=old.params(N,a=A);p['f']=max(A,N//2);p['m']=m;p['lengths']=[v*scale for v in p['lengths']]
 packet,answer=old.plant(p,tag)
 return dict(tag=tag,params=p,ciphertext=packet['ciphertext']),answer,{}
f.make_case=regenerate
original=f.document

def document(rows,ledger,tables,ref):
 s=original(rows,ledger,tables,ref)
 for t in tables:
  if t["packets"]==0 and t["L"]:
   oldline="L{}: median unmeasured complete classes,0/0 capped".format(t["L"][0])
   s=s.replace(oldline,"L{}: NOT_RUN ({} scheduled)".format(t["L"][0],t["scheduled"]))
 startup=[r for r in rows if r.get('active')=='interpreter_imports' and r.get('first_class') is None and r.get('output')]
 a4=[r for r in rows if r['cell']=='A4S4' and r.get('output')]
 a4startup=[r for r in a4 if r in startup]
 if a4 and len(a4startup)==len(a4):
  s=s.replace('The faster encoder has not rescued A4 in these fixed draws; the A3 restriction remains a plausible explanation of744’s success.','Every A4S4 packet capped before its first post-import snapshot, so this cell cannot determine whether the new encoder or A3 caused744’s success. The separate EYE/D1 contrast did reach SAT and remains informative within its tiny cells.')
 s+='\n## Late descriptive pipeline calibration\n\n'
 s+=f'{len(startup)} production packets capped before the first post-import snapshot. Their tags are {[r["tag"] for r in startup]}. They remain UNKNOWN whole-pipeline caps, not SAT-search costs. The fallback layer name interpreter_imports identifies the unobserved pre-snapshot interval; it does not prove the exact blocking call. '
 if startup:s+=f'Whole child CPU spans {min(r["cpu"] for r in startup):.6f}–{max(r["cpu"] for r in startup):.6f}s despite hundreds of wall seconds. '
 s+='The cause is UNKNOWN. A query restricted to this task’s own process names failed because the Mac process-query service was unavailable; no other process record, power/event log or setting was inspected. The ordinary LCG/SHA256 calibrations do not test fresh interpreter/library startup.\n\n'
 p=ROOT/'BOOT_CALIBRATION.json'
 if p.exists():
  b=json.loads(p.read_text());s+=f'Between stages, a post hoc report-only fresh-interpreter import calibration took {b["wall_seconds"]:.3f}s (60s cap), timeout={b["timedout"]}, checkpoints={b["checkpoints"]}. Full import timing is in ignored generated/bootcal.imports.log. It reads no packet/answer and changes no setting or study result.\n\n'
 s+='PACKET_TABLE.json/Markdown supplies every packet’s timings, G/G_r, changed cells, catalogue count kind, three-state plant membership, CNF/solve CPU and alphabet-invariant738 parity text-shape check. This is a late DESCRIPTIVE table with its own empty-directory canonical rebuild and constructed parity controls; it has no label weight. The original chosen-alignment parity fields remain preserved in ROWS.json.\n\n'
 s+='Seed validation independently invokes the exact pinned pure-stdlib generator rather than importing the historical reporting/Scipy adapter. All eight input and answer hashes must match byte for byte. This delivery choice is post hoc and cannot alter a solver output or a grade.\n'
 s += "\nThe late static copy audit adds an even cheaper unbuilt idea, ranked ahead of the prior list: hoist the flat recipe-list conversion once per table, then prove catalogue identity. N13 recipe-row reconstruction alone copies 121,640,965,056 references, versus 57,586,353 at the N11 reference. This is a static work count, not measured CPU attribution; the production encoder stays unchanged. See STATIC_TABLE_COPY.json and THEORY.md. The prior three ideas become ranks 2-4.\n"
 from augment749 import prose
 s += prose(rows,tables)
 return s
f.document=document

if __name__=='__main__':
 for pin in read("COPY_PINS.json"):
  if "copy" in pin:assert digest(ROOT.joinpath(pin["copy"]))==pin["sha256"]
 lengths=[]
 for r in read("ROWS.json"):
  assert not r.get("complete") or r.get("plant_in_catalogue"),("LEGAL_PLANT_EXCLUDED",r["tag"])
  p=read("generated/solver/packet{}.input.json".format(r["tag"]))
  actual=[len(b) for b in p["ciphertext"]]
  assert actual==r["lengths"] and sum(actual)==r["L"]
  lengths.append(dict(tag=r["tag"],actual_lengths=actual,L=sum(actual)))
 save("REALIZED_LENGTHS.json",dict(role="DESCRIPTIVE",status="LATE_DESCRIPTIVE",rows=lengths,complete_plants_present=True))
 f.main()
 import packet_table749
 packet_table749.main()
 # Prove the appended descriptive entries leave the sealed-ledger verdict intact.
 from consumers749 import labels
 assert labels(read('ROWS.json'),read('CONTROL_CHECKLIST.json'))==read('FINAL_LABELS.json')
 manifest=[]
 for p in sorted((ROOT/'generated').rglob('*')):
  if p.is_file():manifest.append(dict(path=str(p.relative_to(ROOT)),sha256=digest(p),bytes=p.stat().st_size))
 save('GENERATED_MANIFEST.json',dict(files=manifest,regeneration='REPRODUCE.md; delivery command: absolute Python -B deliver749.py'))
 print('Delivery bundle complete; frozen labels unchanged',flush=True)
