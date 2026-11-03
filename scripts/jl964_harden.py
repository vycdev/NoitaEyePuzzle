"""Apply owned harness engineering fixes before the formal code freeze."""
from pathlib import Path
p=Path('scripts/jl964_longjob.py');s=p.read_text()
s=s.replace("  s['active']=[]\n running={}","  s['active']=[]\n  if not s['queue']and s['status']=='OPEN':s['status']='UNKNOWN'if s.get('terminal_unknown')else'REFUTED'\n running={}")
s=s.replace("  wr(base/'RESULT.json',dict(utc=now()", "  progress(base,state,running)\n  wr(base/'RESULT.json',dict(utc=now()")
p.write_text(s)
p=Path('scripts/jl964_prepare.py');s=p.read_text().replace(" clock('stage2_generation_before');", " assert not(G/'inputs/plant0.json').exists(),'Existing formal cohort preserved; reproduce in fresh generated root'\n clock('stage2_generation_before');")
p.write_text(s)
p=Path('scripts/jl964_sources.py');s=p.read_text().replace(" rows.append(dict(book=bid", " pinfile=D/'BOOKS.json'\n if pinfile.exists():\n  expected=next(x for x in json.loads(pinfile.read_text())['rows']if x['book']==bid)\n  assert hashlib.sha256(p.read_bytes()).hexdigest()==expected['raw_sha256']and hashlib.sha256(q.read_bytes()).hexdigest()==expected['normalized_sha256'],'Pinned public source changed'\n rows.append(dict(book=bid")
p.write_text(s)
print('Owned restart and source-pin guards applied')
