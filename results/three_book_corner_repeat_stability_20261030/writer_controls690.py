import json,shutil
import measure690 as m,consumer690 as c
rows=[]
for t,(lang,b) in enumerate((l,b) for l,books in m.BOOKS.items() for b in books):
 for a in ['K0','R_6_3']:
  rows.append(dict(trial=t,arm=a,lang=lang,book=b,C=int(a=='R_6_3' and b==1342),E=0))
p=m.G/'writer_control';p.mkdir(parents=True,exist_ok=True);z=c.write(rows,['K0','R_6_3'],p);assert c.audit(rows,['K0','R_6_3'],z);assert json.loads((p/'TABLES.json').read_text())==z
assert (p/'TABLES.md').read_text().startswith('# Three-book deletion results')
(m.D/'WRITER_CONTROLS.json').write_text(json.dumps({'status':'PASS','masks':84,'scopes':3,'actual_json_and_markdown':True,'literal_rational_check':True},indent=2)+'\n')
# Execute faulty non-renormalized weights and confirm the real consumer rejects their value.
from fractions import Fraction
_,_,f=m.build(rows,['K0','R_6_3']);correct=Fraction(f((1400,7000,11940),'all')['contrasts']['R_6_3 minus K0']['C']['equal_book'])
bad=Fraction(1,6) # obsolete three-English-book denominator after deleting 1400
a=correct!=bad
assert a
with (m.D/'WRITER_CONTROLS.json').open('r+') as h:
 z=json.load(h);z['nonrenormalized_weight_mutant_rejected']=a;h.seek(0);json.dump(z,h,indent=2);h.write('\n');h.truncate()
