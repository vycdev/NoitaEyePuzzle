"""Final manifest refresh, run after every own output/log writer has exited."""
import hashlib,json
from pathlib import Path
R=Path(__file__).resolve().parent
rows=[]
for p in sorted((R/'generated').rglob('*')):
 if p.is_file():rows.append(dict(path=str(p.relative_to(R)),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),bytes=p.stat().st_size))
(R/'GENERATED_MANIFEST.json').write_text(json.dumps(dict(files=rows,regeneration='REPRODUCE.md; absolute Python -B deliver749.py; then absolute Python -B manifest749.py after logs close'),sort_keys=True,indent=2)+'\n')
