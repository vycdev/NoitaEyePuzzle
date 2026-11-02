"""Input/bulk manifests after every scientific child has exited."""
from common866 import *
def main():
 checkpoint('manifest_before');paths=[
 'results/arc_parity_20261101/cohort788.py','results/arc_parity_20261101/common788.py','results/arc_parity_20261101/adapter788.py','results/arc_parity_20261101/decoder788.py',
 'results/arc_family_20261031/adapter787.py','results/arc_family_20261031/common787.py',
 'results/fence_rail_parity_20261031/base782.py','results/site_lead_text_20261031/base779.py','results/fair_back_text_20261031/base775.py','results/delay_window_text_20261031/base772.py',
 'results/map_corner_redteam_20261031/run759.py','results/map_corner_redteam_20261031/source759.py','results/map_corner_redteam_20261031/stages759.py',
 'results/slip_twin_text_20261031/runtime780.py','results/slip_twin_text_20261031/reduce780.py',
 'results/slip_dose_redteam_20261031/independent784.py','results/slip_dose_redteam_20261031/independent784.cpp','results/slip_dose_redteam_20261031/independent_floors784.py',
 'results/eye_map_source_20261030/machine740.cjs','results/eye_map_source_20261030/generated/books.json',
 'results/eye_map_source_20261030/generated/closure/vendor/results/marathon31_delayed_commit_20261030/tc109.cjs',
 'results/eye_map_source_20261030/generated/closure/vendor/results/marathon31_delayed_commit_20261030/core.cjs',
 'results/eye_map_source_20261030/generated/closure/vendor/results/lf4_k0_fresh_replication_20261030/encoders.cjs']
 paths+=read(D/'PROTOCOL.json')['eye_receipts']
 write(D/'INPUTS.json',dict(files={p:dict(sha256=filehash(ROOT/p),bytes=(ROOT/p).stat().st_size) for p in paths},scope='Exact named historical/public/native dependencies; raw Eye never opened. Four receipts only for Eye targets. Inherited source prefix tree is read from a saved synthetic source as766, not historical Eye answer. Native lane2 bank read-only.'))
 manifest=[]
 for p in sorted(G.rglob('*')):
  if not p.is_file() or p==G/'manifest.json':continue
  manifest.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=filehash(p),**(dict(readonly_symlink_target=str(p.resolve())) if p.is_symlink() else {})))
 bulk=G/'manifest.json';write(bulk,manifest)
 compact=dict(files=len(manifest),bytes=sum(p['bytes'] for p in manifest),manifest_path=str(bulk.relative_to(ROOT)),manifest_sha256=filehash(bulk),regenerate='REPRODUCE.md',scientific_children='Both foreground numerical slots collected after every stage; no persistent helper started.')
 write(D/'GENERATED_MANIFEST.json',compact)
 write(D/'FINAL_CODE_PINS.json',dict(utc=utc(),code={p.name:dict(bytes=p.stat().st_size,sha256=filehash(p)) for p in D.iterdir() if p.suffix in ['.py','.cjs','.md']},report_sha256=filehash(ROOT/'notes/K0_LAWFUL_SUPPORT_PARITY_20261102.md'),AGENTS_sha256=filehash(ROOT/'AGENTS.md')))
 checkpoint('manifest_complete',files=len(manifest),bytes=compact['bytes'])
if __name__=='__main__':main()
