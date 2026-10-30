from common import *
files=[dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=digest(p)) for p in sorted((ROOT/'generated').rglob('*')) if p.is_file()]
save('GENERATED_MANIFEST.json',dict(files=files,total_bytes=sum(r['bytes'] for r in files),code_sha256={p.name:digest(p) for p in ROOT.iterdir() if p.suffix in ('.py','.cpp')},regenerate='See REPRODUCE.md. sources; freeze; calibration; pilot ifqualified; rung ifpilotpasses; otherwise fallback ifnohurdle; audit;finish;manifest.',checkpoint=clock('manifest_checkpoint')))
