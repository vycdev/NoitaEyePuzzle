from geo998_common import *
def main():
 rows=[dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p))for p in sorted(G.rglob('*'))if p.is_file()]
 write(R/'GENERATED_MANIFEST998.json',dict(files=rows,total_bytes=sum(x['bytes']for x in rows),reproduce='SeeREGENERATE998.md; sourceURLs/booknormalization,seeds,solverpins,ciphertextinputsealsandoutputsealsarecommitted. Never rerunEye calls; retainedinputs/outputsmayberecounted.',excluded='Nothingoutside theownedgenerateddirectoryisreadorhashed.'))
 (R/'REGENERATE998.md').write_text('''# Step998 regeneration and preservation

Python3.12, standard library, clang++ C++17; no package installs.
All scripts use one numerical worker and repository-local generated storage.
`geo998_pins.py` constructs the720orders; the initial pin commit precedesplants.
`geo998_setup.py`, `geo998_sources.py`, `geo998_controls.py`, and
`geo998_campaign.py pilot` construct and validate A27. `geo998_freeze.py`
records the protocol; commit/push it before gate generation. The campaign's
`generate`, `solve`, and `grade` stages are deliberately separate.
A30ports use `geo998_port_setup.py`, `geo998_port_sources.py`,
`geo998_port_controls.py`, and `geo998_extra.py A30 pilot`.
The fallback uses `geo998_arithmetic_controls.py` and
`geo998_extra.py ARITH pilot`. Each extra branch has separate `freeze`,
then commit/push proof, then `generate`, `solve`, and `grade` stages.
Freshness, input/answer hashes, output seals, complete call receipts and
independent physical equivalence certificates fix every experiment.

Do not execute any Eye stage again. One-shot markers and the call census
preserve the16or-fewer conditional Eye searches. `geo998_recount.py` only
checks retained call/witness artifacts and never invokes an engine.
The historical raw933packet hash is copied from metadata until Stage4.
Public source bodies and synthetic/solver bulk stay ignored with this manifest.
The frozen input-only engines receive no crib, source coordinates or answers.
Procedural separation byoneexecutor is not OS-enforced or human blinding.
''')
if __name__=='__main__':main()
