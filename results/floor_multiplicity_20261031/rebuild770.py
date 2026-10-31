print('770_REBUILD_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common770 import *
from anatomy770 import summarize
import reduce770 as V
import stages770 as S
def main():
 clock('validation_empty_rebuild_start');empty=G/'empty_rebuild';empty.mkdir(exist_ok=False);proof=[]
 for stage in ['pilot','main']:
  rs=list(rows(G/('census_'+stage+'.jsonl')));old=read(D/('CENSUS_'+stage.upper()+'_TABLES.json'));ee=old['expected']
  # JSON object-key sorting carries no scientific row-order information.
  # Restore the initial frozen primary/null order for the pilot renderer.
  expected={a:ee[a] for a in PRIMARY+[NULLS[0]]} if stage=='pilot' else ee
  V.validate_rows(rs,expected);z=V.tables(rs,expected);assert canon(z)==canon(old);(empty/(stage+'.json')).write_text(canon(z));label='PILOT_DESCRIPTIVE' if stage=='pilot' else merged_finalizer(z['decision']);text=V.renderer(z,label);assert text==(D/('CENSUS_'+stage.upper()+'_TABLES.md')).read_text();proof.append(dict(table='CENSUS_'+stage.upper(),n=len(rs),hash=digest(z),canonical_equal=True,renderer_equal=True))
 for stage in ['pilot']+(['overmain'] if read(D/'OVERHANG_MAIN_STATUS.json')['status']=='COMPLETE' else []):
  rs=list(rows(G/stage/'overhang_rows.jsonl'));active=MACHINES if stage=='pilot' else read(D/'OVERHANG_GATE.json')['active'];n=len(rs)//len(active)//len(HYP);z=S.over_tables(rs,n,active);assert canon(z)==canon(read(D/('OVERHANG_'+stage.upper()+'_TABLES.json')));(empty/(stage+'_over.json')).write_text(canon(z));proof.append(dict(table='OVERHANG_'+stage.upper(),n=len(rs),hash=digest(z),canonical_equal=True))
 ar=list(rows(G/'stage1/anatomy.jsonl'));z=summarize(ar);assert canon(z)==canon(read(D/'STAGE1.json')['cells']);proof.append(dict(table='STAGE1',n=len(ar),hash=digest(z),canonical_equal=True))
 pin=read(D/'SCIENCE_FREEZE.json');frozen={n:sha(D/n)==h for n,h in pin['code'].items()};assert all(frozen.values()),frozen
 save('EMPTY_REBUILD.json',dict(all_pass=True,tables=proof,input_counts_asserted_first=True,empty_directory=str(empty),frozen_code=frozen,frozen_pilot_row_order_restored=True));rep=read(D/'REPAIRS.json');rep['bookkeeping'].append(dict(scope='renderer replay row order',reason='Restored the frozen pilot PRIMARY/null order when reading a key-sorted JSON expected-count object. Original rendered tables and all numeric values are unchanged; no failed replay or formatting change.'));save('REPAIRS.json',rep);clock('validation_empty_rebuild_complete')
if __name__=='__main__':main()
