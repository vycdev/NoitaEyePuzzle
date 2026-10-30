"""4096-block serialized planted measurement rehearsal, including 2000 draws."""
import json,time
from report_controls713 import fixture,consume
from study713 import D,G,ROLES,clock,save,aggregate,markdown
from draws713 import run
from rebuild713 import rebuild,render,check_draws
clock('full_rehearsal_before');t=time.monotonic()
rows=[fixture(i,r,'en' if i%2==0 else 'fi',i%9,1,10,3 if r=='R_6_3' else 1,10,i%7==0) for i in range(4096) for r in ROLES]
p=G/'planted_rows.json';save(p,rows);del rows;rows=json.loads(p.read_text())
c=aggregate(rows);assert rebuild(rows)==c
b=run(rows);assert abs(b['primary']-.2)<1e-12 and all(abs(x-.2)<1e-12 for x in b['primary_draws']);assert check_draws(rows,b)
m=markdown(c,{'primary':b['primary'],'interval':b['primary_interval'],'undefined':b['primary_undefined']});assert m==render(c,b['primary'],b['primary_interval'],b['primary_undefined'])
save(D/'FULL_REHEARSAL.json',{'status':'PASS','blocks':4096,'roles':3,'draws':2000,'effect':b['primary'],'all_draws_correct':True,'independent_cells_draws_markdown':True,'seconds':time.monotonic()-t});clock('full_rehearsal_checkpoint');print('PASS full 4096-block serialization and 2000-draw independent reconstruction',flush=True)
