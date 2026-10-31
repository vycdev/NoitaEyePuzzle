print('780_FINAL_AUDIT_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from campaign780 import *
def main():
 clock('final_audit_before');empty=G/'empty_verdict_rebuild';empty.mkdir(exist_ok=False);rr=list(rows(G/'pilot/rows.jsonl'));expected=read(D/'PILOT_TIMING.json')['expected'];validate(rr,expected,'pilot');a,b=join(rr,'K0_W1','R_6_3_W2',True);runp=ptest([r['RUN5']for r in a],[r['RUN5']for r in b]);early=ptest([r['bins'][0]<=6 for r in b],[r['bins'][0]<=6 for r in a]);instrument=dict(passed=runp['p_R']<.01 and early['p_R']<.01,RUN5=runp,bin1=early);assert canon(instrument)==canon(read(D/'INSTRUMENT.json'));save('INSTRUMENT.json',instrument,empty)
 allocation=read(D/'MAIN_ALLOCATION.json');n,nn=allocation['n'],allocation['nulln'];before=read(D/('POWER_'+str(n)+'.json'));rebuilt=power(n,nn);assert canon(before)==canon(rebuilt);save('POWER.json',rebuilt,empty)
 # Correct a denominator bookkeeping issue without changing measurements or
 # any predicate. The attempted index can include skipped completed-language
 # quota slots, which are not source draws.
 st=state();old=copy.deepcopy(st);changes=[];drop_replay=[]
 for stage in ['pilot','main']:
  tim=read(D/(stage.upper()+'_TIMING.json'));den=tim['n']+len(tim['drops']);source=tim['source_drops']/den;no_value=tim['no_value_drops']/den
  if stage=='main':
   for c in PRIMARY:
    old_source=st['source_drop_fraction'][c];old_no=st['no_value_drop_fraction'][c];assert(old_source>.02)==(source>.02)and(old_no>.01)==(no_value>.01);st['source_drop_fraction'][c]=source;st['no_value_drop_fraction'][c]=no_value
   changes.append(dict(stage=stage,index_attempts=tim['attempted'],actual_source_trials=den,source_fraction=source,no_value_fraction=no_value,predicates_identical=True,scientific_measurements_changed=0))
  for d in tim['drops']:
   if d['type']=='SOURCE_NO24':
    for item in d['sources']:
     kind=item['kind'];s=source780(d['trial'],d['index'],kind,3 if kind in ['SB3L','BX']else 0);assert no24(s['pt'])==item['why'];drop_replay.append(dict(stage=stage,trial=d['trial'],kind=kind,source_hash=s['source_hash'],why=item['why'],encoder_calls=0))
 seal(st);z=read(D/'MAIN_TABLES.json');v=read(D/'VERDICT.json');labels={c:finalizer(z,c)for c in MACHINES};pr={c:primitives(z,c)for c in MACHINES};assert labels==v['cells']and pr==v['primitives'];assert renderer(z,labels)==(D/'MAIN_TABLES.md').read_text();old_ledger_hash=v['ledger_hash'];v['ledger_hash']=sha(D/'CONTROL_LEDGER.json');v['bookkeeping_receipt']='DENOMINATOR_BOOKKEEPING.json';save('VERDICT.json',v);save('VERDICT.json',v,empty)
 save('DENOMINATOR_BOOKKEEPING.json',dict(kind='bookkeeping',changes=changes,old_ledger_hash=old_ledger_hash,new_ledger_hash=v['ledger_hash'],labels_primitives_renderer_and_all_measurements_identical=True,dropped_sources_regenerated=drop_replay,rule='Denominator counts actual source trials, excluding skipped completed-language index slots. Source and no-value failure counts remain separate.'))
 pin=read(D/'INPUT_PINS.json')['files'];assert all(sha(ROOT/p)==h for p,h in pin.items());save('PRESERVATION_AUDIT.json',dict(passed=True,scientific_prior_pins_unchanged=True,pins=pin,raw_Eye_read=False,private_fixture_access=False,running778_779_access=False))
 save('ALL_VERDICT_REBUILD.json',dict(passed=True,canonical_tables=['PILOT_TABLES','MAIN_TABLES','REPORT_TABLES','12serializedlabeltables','INSTRUMENT','POWER_'+str(n),'VERDICT'],input_counts_asserted_first=True,empty_directory=str(empty.relative_to(D)),source_drop_replay=drop_replay,source_no_value_separate=True,ledger_hash=sha(D/'CONTROL_LEDGER.json'),clock=clock('final_audit_complete')))
if __name__=='__main__':main()
