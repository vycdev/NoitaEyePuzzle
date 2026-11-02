"""Final hash pass after all generated logs close. Leave stdout unredirected."""
from common871 import *
clock('manifest_before')
manifest=[dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p))for p in sorted(G.rglob('*'))if p.is_file()]
write(D/'GENERATED_MANIFEST.json',dict(files=manifest,total_bytes=sum(p['bytes']for p in manifest),scope='Final pass after numerical workers and generated log writers exited. This command writes only outside generated and leaves stdout unredirected.'))
repairs=read(D/'REPAIRS.json');repairs['repairs'].append(dict(kind='manifest-bookkeeping-no-value',detail='Initial close pass hashed its still-open redirected close log. Final manifest rehashed all generated files after every log writer exited; no scientific value changed.'));write(D/'REPAIRS.json',repairs)
write(D/'FINAL_CODE_PINS.json',{p.name:sha(p)for p in sorted(D.iterdir())if p.suffix in ('.py','.cjs','.cpp')})
checkpoint('manifest_complete',files=len(manifest),bytes=sum(p['bytes']for p in manifest))
