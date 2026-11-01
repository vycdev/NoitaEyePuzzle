print('786_FINALIZE_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from base786 import *
import reduce786 as V

def run():
 clock('stage4_finalize_before');rs=list(rows(G/'main/rows.jsonl'));counts=read(D/'MAIN_COUNTS.json');expected=counts['expected'];z=V.tables(rs,'main',expected);assert canon(z)==canon(read(D/'MAIN_TABLES.json'))
 s=state();s['complete']=all(counts['actual'].get(a,0)>=1536 and counts['actual'].get(REFERENCE[a],0)>=1536 for a in BUILT);s['no_value_drops']=len(counts['no_value']);s['no_value_rates'].update({'main/'+a:sum(e.get('id')==a+'_NULL' for e in counts['no_value'])/counts['expected'][a+'_NULL'] for a in BUILT});s['source_failures']=counts['source_failure_rate'];seal(s);p=V.primitive(z);label=V.finalize(p);save('FINAL_LABEL.json',dict(label=label,primitive=p,state_hash=sha(D/'CONTROL_LEDGER.json'),H82='NOT_BUILT_LITERAL',weight='Lead applies frozen strongest-cell rule after review. CM, CM5F, source shape and descriptive tables have zero weight. No Eye run authorized.'));(D/'MAIN_TABLES.md').write_text(V.renderer(z,label));V.export_tables(z,'MAIN_TABLES');
 pilot=read(D/'PILOT_TABLES.json');V.export_tables(pilot,'PILOT_TABLES')
 save('SCIENCE_COMPLETE.json',dict(clock=clock('science_complete'),formal_label=label,main_counts=expected,unstarted_as_zero=False,stage_limit_cut=False));checkpoint('stage4',status='DONE',label=label)
if __name__=='__main__':run()
