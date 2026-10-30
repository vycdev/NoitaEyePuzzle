import json
from pathlib import Path
O=Path(__file__).resolve().parent
books=[1400,1342,5186,11940,13691,13920,36190,7000,45046]
pilot=[]
for lang in ('en','fi'):
 for t in range(519000000,519000100):
  if (t%9<3)==(lang=='en') and len([x for x in pilot if x['language']==lang])<4:
   pilot.append(dict(trial=t,language=lang,book_id=books[t%9]))
main=[]; used=set()
for residue,n in enumerate([6,5,5,3,3,3,3,2,2]):
 for _ in range(n):
  t=next(t for t in range(519100000,519101000) if t%9==residue and t not in used);used.add(t)
  main.append(dict(trial=t,language='en' if residue<3 else 'fi',book_id=books[residue]))
for name,rows in [('pilot',pilot),('main',main)]:
 (O/(name+'_jobs.json')).write_text(json.dumps(rows,indent=2)+'\n')
