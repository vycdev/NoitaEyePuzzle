print('770_DELIVERY_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common770 import *
from anatomy770 import summarize
import reduce770 as V
def main():
 clock('validation_delivery_checks_start');old=read(P768/'SOURCE_AVAILABILITY.json');books={}
 for b in W.books():
  q=dict(language=b['language'],normalized_text_sha256=hashlib.sha256(b['text'].encode()).hexdigest(),eligible_starts={str(k):len(v) for k,v in b['valid_starts'].items()});assert canon(q)==canon(old[str(b['book'])]);books[str(b['book'])]=q
 save('SOURCE_IDENTITY.json',dict(all_pass=True,same_as768=True,books=books,books_file_sha256=sha('/Users/vycdev/code/NoitaEyePuzzle/results/eye_map_source_20261030/generated/books.json'),receipt_sha256=sha(P768/'SOURCE_AVAILABILITY.json')))
 # Zero-weight late branch rehearsal of descriptive labels, never a verdict.
 base=dict(machine='K0',kind='H0',conflicts=[],overshoots=[],X=100,windows=101,unequal_windows=100,X_from_unequal=100,closures_u=dict(value=0),closures_touching_unequal=0)
 cases=[]
 for n,expect in [(0,'RESTART_INTERIOR'),(49,'RESTART_INTERIOR'),(50,'RESTART_MIXED'),(89,'RESTART_MIXED'),(90,'RESTART_EDGE'),(100,'RESTART_EDGE')]:
  rr=[dict(classification='TAIL' if i<n else 'UNSETTLED',endpoint_pair_is_conflict=True) for i in range(100)];save('generated/descriptive_label_fixture.json',[{**base,'restarts':rr}]);z=summarize(read(G/'descriptive_label_fixture.json'));assert z['K0/H0']['label']==expect;cases.append(dict(edge=n,label=expect))
 fr=read(G/'fixture_rows.json');ee={a:2 for a in PRIMARY+NULLS};same=V.tables(fr,ee);assert same['floor']['label']=='FLOOR_SAME'
 for r in fr:
  if r['id'] in PRIMARY[:2]:r.update(joint=False,CM=False,CM5=False,passages=17)
 save('generated/floor_label_fixture.json',fr);by=V.tables(read(G/'floor_label_fixture.json'),ee);assert by['floor']['label']=='FLOOR_BY_RESTARTS';assert 'FLOOR_BY_RESTARTS' in V.renderer(by,'MERGED_UNRESOLVED')
 save('DESCRIPTIVE_LABEL_REHEARSAL.json',dict(status='LATE_DESCRIPTIVE',zero_weight=True,all_pass=True,restart_branches=cases,floor_branches=['FLOOR_SAME','FLOOR_BY_RESTARTS'],serialized=True,real_tables_renderer=True))
 expected_failure='validation_decisions.watch.json';watch={p.name:read(p) for p in G.glob('*.watch.json')};unexpected={n:q for n,q in watch.items() if q['exit']!=0 and n!=expected_failure};assert not unexpected,unexpected;assert all(not q['capped'] and not q['stalled'] for q in watch.values());assert watch[expected_failure]['exit']==1
 final=read(D/'FINAL_LABEL.json');assert final['label']=='MERGED_UNRESOLVED' and final['overhang']=='OVERHANG_WEAK' and final['floor']=='FLOOR_BY_RESTARTS';assert final['ledger']==state();assert state()['logic_repairs']==1 and state()['no_value_repairs']==1
 checks=['EMPTY_REBUILD.json','DECISION_REBUILD.json','CENSUS_VALIDATION.json','OVERHANG_PILOT_VALIDATION.json','SUPPLEMENTARY_CONTROL_VALIDATION.json'];assert all(read(D/p)['all_pass'] for p in checks)
 assert all(q['closure_u_limit_hits']==q['closure_m_limit_hits']==0 for q in read(D/'DESCRIPTIVE_SUPPLEMENT.json')['groups'].values())
 save('DELIVERY_VALIDATION.json',dict(all_pass=True,raw_eye_reads=0,raw_eye_hashes=0,Eye_read768_unspent=True,all_requested_saved_rows=32768,all_numeric_validations_pass=True,expected_repaired_no_value_exit=expected_failure,watch=watch,ledger=state(),no_helper_kept_alive=True,source_books_identical=True,descriptive_late_labels_zero_weight=True))
 clock('validation_complete',label=final['label'])
if __name__=='__main__':main()
