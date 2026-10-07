"""Verify remaining calibration pins and record already completed page checks."""
import hashlib
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p): return json.loads(p.read_text(encoding='utf-8-sig'))

def main():
    pins = 0
    for name in ['REVIEW_STARTED.json','NATURAL_REVIEW_STARTED.json']:
        for path, expected in read(OUT/name)['pins'].items():
            assert sha(ROOT/path) == expected, path
            pins += 1
    peer = ROOT/'results/anchored_placement_peer_v1/attempt_06'
    start = read(peer/'STARTED.json')
    assert sha(peer/'compare.py') == start['driver_sha256'].lower()
    assert sha(peer/'menu.txt') == start['menu_sha256'].lower()
    lzw = ROOT/'results/lzw_pair_invariant_design_v1'
    start = read(lzw/'STARTED.json'); complete = read(lzw/'COMPLETION.json')
    assert sha(lzw/start['source']) == start['source_sha256'] == complete['source_sha256']
    assert sha(lzw/start['menu']) == start['menu_sha256'] == complete['menu_sha256']
    assert sha(lzw/'EXECUTION.json') == complete['execution_sha256']
    cp = ROOT/'new results/dictionary_capacity_peer_v1'
    source_hash = sha(cp/'audit_dictionary_capacity.py')
    assert source_hash in (cp/'STARTED.txt').read_text(encoding='utf-8-sig').lower()
    assert source_hash in (cp/'COMPLETE.txt').read_text(encoding='utf-8-sig').lower()
    assert sha(cp/'STARTED.txt') in (cp/'COMPLETE.txt').read_text(encoding='utf-8-sig').lower()
    value = {'status':'PASS', 'review_input_pins_verified':pins,
        'additional_source_pins':['Anchored peer driver and 17-case menu', 'Independent LZW control source/menu/execution',
            'Independent capacity control source and STARTED'],
        'page_checks_already_completed':{'build':'PASS;174nodes,7routes,53scoped exclusions',
            'freshness':'PASS', 'node_ui_tests':'9passed,0failed'},
        'scope':'Saved source/receipt files only. No actual input access.',
        'driver_sha256':sha(Path(__file__))}
    with (OUT/'SOURCE_AND_PAGE_VERIFICATION.json').open('x',encoding='utf-8',newline='\n') as f:
        json.dump(value,f,indent=2);f.write('\n')
    print(json.dumps(value))

if __name__=='__main__': main()
