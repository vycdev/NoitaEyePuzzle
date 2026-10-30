"""Manifest only this task's ignored generated directory and owned code."""
from common import *
def main():
    files=[dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=digest(p)) for p in sorted((ROOT/'generated').rglob('*')) if p.is_file()]
    code={p.name:digest(p) for p in sorted(ROOT.iterdir()) if p.suffix in ('.py','.cpp')}
    save('GENERATED_MANIFEST.json',dict(files=files,total_bytes=sum(r['bytes'] for r in files),code_sha256=code,regenerate='See REPRODUCE.md; run sources, check518, calibration; gate pilot/rung; audit518, finish518, manifest518.',checkpoint=clock('manifest_checkpoint')))
if __name__=='__main__':main()
