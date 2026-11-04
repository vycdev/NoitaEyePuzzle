"""Regenerate all fresh synthetic packets without a language search or new credit."""
from m76_1025_helpers import *
import urllib.request,unicodedata
clock('stage4_regenerate_start')
dest=G/'regenerated';dest.mkdir(exist_ok=True);records=[]
books=read(R/'PILOT_FREEZE1025.json')['pilot_books']
for i,b in enumerate(books):
 a=b['A'];rawpath=G/f'books/pg{b["book"]}.txt';normal=G/f'books/A{a}_{b["book"]}.txt'
 if not normal.exists():
  if not rawpath.exists():rawpath.write_bytes(urllib.request.urlopen(b['url'],timeout=30).read())
  assert sha(rawpath)==b['raw_sha256'];raw=rawpath.read_bytes().decode('utf-8-sig');start=re.search(r'\*\*\* START OF .*?\*\*\*',raw);end=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert start and end
  body=unicodedata.normalize('NFC',raw[start.end():end.start()].lower());normal.write_text(''.join(c for c in body if c in ALPH[a]))
 assert sha(normal)==b['normalized_sha256']
 text,source=plant_text(b['book'],a,1025100000+i);rng=random.Random(1025200000+i);w=[rng.randrange(a),rng.randrange(a),0,0];q=list(range(83));rng.shuffle(q)
 ct=physical(83,a,w,q,text=text)[1];base=dict(n=83,a=a,ct=ct,cr=[[]for _ in ct]);null,cert=make_null(ct,1025300000+i)
 artifacts=[(f'pilot_{i}_plant.json',base,G/f'inputs/pilot_{i}_plant.json'),(f'pilot_{i}_null.json',{**base,'ct':null},G/f'inputs/pilot_{i}_null.json'),(f'pilot_{i}_answer.json',dict(w=w,q=q,text=text,source=source),G/f'answers/pilot_{i}.json'),(f'pilot_{i}_null_certificate.json',cert,G/f'pilot_{i}_null_certificate.json')]
 for name,obj,old in artifacts:
  path=dest/name;assert not path.exists();write(path,obj);assert sha(path)==sha(old),(name,'regeneration mismatch');records.append(dict(name=name,same_bytes=True,sha256=sha(path)))
write(R/'REGENERATION1025.json',dict(status='PASS',files=len(records),records=records,solver_calls=0,gate_credit=0,source='Pinned public-book bytes and frozen1025seeds; no historical Eye payload.'))
clock('stage4_regenerate_complete',files=len(records),status='PASS')
