import hashlib,json
from pathlib import Path
r=Path(__file__).resolve().parent
files=['generated/deps/model.py','generated/deps/source_bounds.py','generated/deps/source_probability.py','generated/enumerate499']+[f'generated/packet{463000000+i}.{ext}' for i in range(12) for ext in ('json','txt')]
rows=[{'path':s,'bytes':(r/s).stat().st_size,'sha256':hashlib.sha256((r/s).read_bytes()).hexdigest()} for s in files]
expected={'generated/deps/model.py':'f5aea27a1ededc0a6dd5ddb7ee131ef086c6429977fe18135997eb01fd47e4c5','generated/deps/source_bounds.py':'d4f11a2b6bdfef7888b9d695acbd0b43fe57ca41d91b8dcda8f49b113c794123','generated/deps/source_probability.py':'1b638c3c714cc94332d640bbfccdaecdf1b57d5cb8676964911c322cba3b9173'}
assert all(row['sha256']==expected[row['path']] for row in rows if row['path'] in expected)
(r/'MANIFEST.json').write_text(json.dumps({'status':'PASS','files':rows},indent=2)+'\n')
