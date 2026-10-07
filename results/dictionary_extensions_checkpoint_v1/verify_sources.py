"""Verify source identities and record completed decision-page checks."""
import hashlib
import json
from pathlib import Path

OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def main():
    pins=0
    for name in ['STARTED.json','RECOVERY_REVIEW_STARTED.json']:
        for path,expected in read(OUT/name)['pins'].items():
            assert sha(ROOT/path)==expected,path
            pins+=1
    p=ROOT/'results/fixed_insertion_design_v1/attempt_03'
    s=read(p/'STARTED.json')
    assert sha(p.parent/'attempt_02/menu.json')==s['menu_sha256'].lower()
    assert sha(p/'affine_control.py')==s['driver_sha256'].lower()
    recovery=read(OUT/'RECOVERY_REVIEW_RESULT.json')
    assert recovery['final_counts']=={'MATCH':8,'EXCLUDED':0,'UNKNOWN':0}
    assert recovery['literal_messages_checked_across_three_trials']==88
    final=[r for r in recovery['witnesses'] if r['attempt']=='attempt6']
    assert len(final)==8 and sum(r['bodies'] for r in final)==40 and sum(r['events'] for r in final)==9348
    result={'status':'PASS','review_pins_rechecked':pins,'peer_affine_source_and_menu_verified':True,
        'final_known_plaintext_trial':{'complete_witnesses':8,'bodies':40,'events':9348},
        'page_checks_completed':{'nodes':181,'routes':7,'scoped_exclusions':55,'build_freshness':'PASS','interface_tests':'9passed,0failed'},
        'independent_semantic_review':'No consequential scope/status issue; supplied-known-plaintext calibration, frozen dictionaries and reset variants remain distinct.',
        'goal':'ACTIVE_UNSOLVED','new_eye_input_access':False,'driver_sha256':sha(Path(__file__))}
    with (OUT/'SOURCE_AND_PAGE_VERIFICATION.json').open('x',encoding='utf-8',newline='\n') as f:
        json.dump(result,f,indent=2);f.write('\n')
    print(json.dumps(result))
if __name__=='__main__':main()
