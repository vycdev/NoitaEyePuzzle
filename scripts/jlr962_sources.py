"""Provision only the three hash-pinned public books, under owned storage."""
from pathlib import Path
import json,urllib.request,hashlib,re
R=Path(__file__).resolve().parents[1]/'results/joint_longrun_962_20261103';G=R/'generated/formal/books';G.mkdir(parents=True,exist_ok=True)
for row in json.loads((R/'BOOKS.json').read_text())['rows']:
 bid=row['book'];p=G/f'pg{bid}.txt';raw=p.read_bytes()if p.exists()else urllib.request.urlopen(row['url'],timeout=40).read();assert hashlib.sha256(raw).hexdigest()==row['raw_sha256'],'Public source changed; preserve freeze, do not silently replace'
 text=raw.decode('utf-8-sig');a=re.search(r'\*\*\* START OF .*?\*\*\*',text);b=re.search(r'\*\*\* END OF .*?\*\*\*',text);normalized=re.sub('[^a-z]+',' ',text[a.end():b.start()].lower()).strip();assert hashlib.sha256(normalized.encode()).hexdigest()==row['normalized_sha256']
 if not p.exists():p.write_bytes(raw)
 q=G/f'text{bid}.txt'
 if q.exists():assert q.read_text()==normalized
 else:q.write_text(normalized)
 print('Pinned public book',bid,'ready')
