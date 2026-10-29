import json
from pathlib import Path
ids=[];counts={'en':0,'fi':0};t=225100000
while min(counts.values())<16:
    language='en' if t%9<3 else 'fi'
    if counts[language]<16:ids.append(t);counts[language]+=1
    t+=1
assert len(ids)==32 and len({t%9 for t in ids})==9 and ids==sorted(ids)
jobs=[dict(id='TB3',trial=t,m=16,level=3,c=.015673386,stage='fresh225') for t in ids]
Path(__file__).with_name('SELECTOR.json').write_text(json.dumps({'selection':'ascending scan, book=trial mod 9, accept while language quota <16','groups':ids,'language_counts':counts,'book_indices':sorted({t%9 for t in ids}),'verification_groups':ids[:8],'jobs':jobs},indent=2)+'\n')
