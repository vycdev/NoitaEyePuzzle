from common781 import *
from final781 import final_rows,main_expected,correct_desc_ci,render
from reduce781 import tables,paired
from adapter781 import row_guard,primitive
from decision781 import finalize
import types,copy
def run():
 clock('empty_rebuild_before');empty=G/'empty_rebuild';empty.mkdir(exist_ok=False);rs=final_rows();expected,admitted,loss,source,attempts,drops=main_expected();assert dict(collections.Counter(r['id'] for r in rs))==expected;row_guard(rs,'main',admitted,expected);z=tables(rs,'main');correct_desc_ci(z);assert canon(z)==canon(read(D/'MAIN_TABLES.json'));(empty/'MAIN_TABLES.json').write_text(canon(z));labels=read(D/'FINAL_LABEL.json')['laws'];rebuilt={}
 for law in labels:
  rebuilt[law]={}
  for machine,old in labels[law].items():
   p=primitive(z,rs,law,machine);assert canon(p)==canon(old['primitive']);folder=G/'final_ledgers'/law/machine;assert finalize(p,folder)==old['verdict'];rebuilt[law][machine]=old
 md=render(z,rebuilt);assert md==(D/'MAIN_TABLES.md').read_text();(empty/'MAIN_TABLES.md').write_text(md)
 pilot=[r for slot in range(2) for f in ['pilot_refs','pilot'] for r in rows(G/f/f'part{slot}'/'rows.jsonl')];assert len(pilot)==2304;pfresh=tables(pilot,'pilot');assert canon(pfresh)==canon(read(D/'PILOT_TABLES.json'));(empty/'PILOT_TABLES.json').write_text(canon(pfresh))
 # The complete source census/menu is rebuilt with all writes redirected to the
 # empty directory, from its immutable serialized rows and frozen shifts.
 import menu781
 original_save,original_clock=menu781.save,menu781.clock
 def dest(n,x):
  p=empty/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(canon(x))
 menu781.save=dest;menu781.clock=lambda *a,**kw:dict(validation_rebuild=True)
 try:menu781.build()
 finally:menu781.save=original_save;menu781.clock=original_clock
 for name in ['CENSUS_TABLES.json','CENSUS_BRIEF.json','MENU.json']:assert canon(read(empty/name))==canon(read(D/name)),name
 from saved781 import summarize
 for slot in range(2):
  ss=list(rows(G/f'saved_census{slot}.jsonl'));fresh=summarize(ss);assert canon(fresh)==canon(read(D/f'SAVED_TABLES_PART{slot}.json'));(empty/f'SAVED_TABLES_PART{slot}.json').write_text(canon(fresh))
 power=read(D/'POWER.json');boundaries=read(G/'POWER_BOUNDARIES.json');assert digest(boundaries)==power['boundary_hash'];assert all(point['actual_finalizer_labels']=={'NO_TEXT':2000} for point in power['planning_points'])
 a=[dict(r,bin1pass=r['bins'][0]<=6) for r in pilot if r['id']=='K0_W1'];b=[dict(r,bin1pass=r['bins'][0]<=6) for r in pilot if r['id']=='R63_W2'];old=read(D/'INSTRUMENT.json');assert paired(a,b,'RUN5')==old['RUN5_K0_W1_above_R63_W2'];assert paired(b,a,'bin1pass')==old['bin1_R63_W2_above_K0_W1']
 save('EMPTY_REBUILD.json',dict(status='PASS',directory=str(empty.relative_to(D)),main_rows_asserted_first=len(rs),main_expected=expected,pilot_rows=2304,source_census_rows=26624,saved_rows=2560,tables_canonical=True,labels_identical=True,renderer_identical=True,power_boundary_hash=digest(boundaries),instrument_identical=True,files={str(p.relative_to(empty)):sha(p) for p in empty.iterdir() if p.is_file()}))
 save('VALIDATION_CHECKPOINT.json',dict(clock=clock('validation_after'),status='PASS',main_parts=[read(D/f'VALIDATION_MAIN_PART{s}.json') for s in range(2)],source_census=read(D/'SOURCE_VALIDATION.json'),empty_rebuild='EMPTY_REBUILD.json',control_order='Late complete adapter rehearsal retains FAILED_CONTROL; no positive gate credit.'))
 return True
