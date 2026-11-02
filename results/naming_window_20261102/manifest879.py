from common879 import *
checkpoint('manifest_before')
pins=['results/reader_split_20261102/'+n for n in ['THEORY.md','PROTOCOL.json','REPRODUCE.md','keys877.cjs','native877.cpp','decoder877.py','source877.py','pipeline877.py','observe877.py','study877.py']]+['results/k0_arc_bridge_20261102/keys870.cjs','results/k0_arc_bridge_20261102/codec870.cpp','results/eye_map_source_20261030/machine740.cjs','results/marathon51_20261102/observer876.py','results/marathon51_20261102/recount876.py','results/marathon51_20261102/EYE_COMPARATOR.json','results/repeat_map_20261029/EYE_REPEAT_MAP.json']
write(D/'SOURCE_PINS.json',dict(repository_base_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),historical_read_only_inputs={n:sha(ROOT/n)for n in pins}))
files=[]
for p in sorted(G.rglob('*')):
 if p.is_file():files.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p),symlink_to=str(p.resolve())if p.is_symlink()else None))
write(D/'GENERATED_MANIFEST.json',dict(files=files,total_bytes=sum(p['bytes']for p in files),dependencies='Read-only symlink destinations and exact public/historical reads are listed inSOURCE_IMPORTS_FINAL.json',reproduction='results/naming_window_20261102/REPRODUCE.md'))
checkpoint('manifest_complete',files=len(files),bytes=sum(p['bytes']for p in files));print('Manifest complete',len(files),flush=True)
