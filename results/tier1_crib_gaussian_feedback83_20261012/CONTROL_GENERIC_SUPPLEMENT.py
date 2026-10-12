"""Replay the additional independently expanded generic positive control.

No canonical Eye input access. Appends the 44th check after the main controls
stage, against the same unchanged main source. The live control was executed
inline before the one actual run; this helper preserves that exact calculation.
"""
import argparse
import json
from pathlib import Path
import runpy


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--source', type=Path, required=True)
    ap.add_argument('--out', type=Path, required=True)
    args = ap.parse_args()
    module = runpy.run_path(str(args.source))
    A, B = (19,27), (41,55)
    p = [3,5,7,11,13,17,19,23,29,31,37,41,43,47,53,59,61,67,71,73,79,2,4,6,8,10,12,14,16,18,20]
    y = []
    u = v = 0
    for j in range(len(p)//2):
        a,b = (u+19)%83, (v+27)%83
        assert (a,b) != (0,0)
        x,z = p[2*j:2*j+2]
        u,v = (a*x-b*z+41)%83, (a*z+b*x+55)%83
        y += [u,v]
    a,b = (u+19)%83, (v+27)%83
    assert (a,b) != (0,0)
    y += [((a*a+b*b)*p[-1]+41)%83]
    derived = module['derive'](p[:21],y)
    assert derived['generic']['state'] == 'CRIB_HIT'
    assert derived['generic']['A'] == list(A) and derived['generic']['B'] == list(B)
    assert derived['hits'] == [{'A':list(A),'B':list(B),'branch':'generic'}]
    assert module['decrypt'](y,A,B) == p
    assert module['encrypt'](p,A,B) == y
    assert module['contextual_body_check'](p,[70]+y,A,B)
    corrupt = p[:21]
    corrupt[20] = (corrupt[20]+1)%83
    negative = module['derive'](corrupt,y)
    assert negative['generic']['state'] == 'PARTIAL_CONTRADICTION'
    assert negative['generic']['witness']['kind'] == 'partial_pair'
    assert not negative['hits']
    receipt = args.out/'CONTROL.json'
    control = json.loads(receipt.read_text(encoding='utf-8'))
    name = 'independent_generic_rank2_positive_and_partial_rejection'
    assert not any(t['name'] == name for t in control['tests']), 'append only once'
    control['tests'].append({'name':name, 'PASS':True, 'details':{
        'A':list(A),'B':list(B),'plaintext_residues':p,'ciphertext_residues':y,
        'independent_component_generation':True,'no_zero_gain':True,
        'exact_generic_key':True,'exact_fulltext':True,'contextual_body_check':True,
        'partial_corruption_rejects':True}})
    assert module['pin'](args.source) == control['source_pin']
    receipt.write_text(json.dumps(control,ensure_ascii=True,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'PASS':True,'tests':len(control['tests']),
                      'generic_rank2_positive':True,'source_unchanged':True,'canonical_accesses':0}))


if __name__ == '__main__':
    main()
