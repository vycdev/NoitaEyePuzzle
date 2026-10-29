"""Compact legal witnesses for both posterior concentration and ambiguity."""
import json
from fractions import Fraction as F
from common import ROOT,save,clock
from posterior import aligned_distance,split
from source_bounds import old
from finalize import check_tc_support

def main():
    clock('posterior_witnesses_before')
    summary=json.loads((ROOT/'POSTERIOR_SUMMARY.json').read_text());out={}
    for kind,predicate in [('attainment',lambda r:r['attainable']),
                           ('nonattainment',lambda r:r['unattainable'])]:
        choices=[r for r in summary['rows'] if predicate(r)]
        assert choices,kind
        # Earliest frozen tag, except prefer longest tested scale for ambiguity.
        row=min(choices,key=(lambda r:r['tag']) if kind=='attainment' else (lambda r:(-r['scale'],r['tag'])))
        result=json.loads((ROOT/f'generated/posterior/case{row["tag"]}.json').read_text())
        selected=sorted(result['normalized_weights'],key=lambda w:(-F(w['posterior']),tuple(w['plaintext'])))
        if kind=='attainment':members=[next(w for w in selected if w['plaintext']==result['selected_center'])]
        else:
            first=selected[0];others=[x for x in selected[1:] if aligned_distance(first['plaintext'],x['plaintext'])>2*result['radius']]
            assert others
            members=[first,others[0]]
        for w in members:
            check_tc_support(w['key'],row['N'])
            assert old.encode(w['key'],split(w['plaintext'],result['lengths']))==result['canonical_ciphertext']
        out[kind]=dict(tag=row['tag'],N=row['N'],scale=row['scale'],L=row['L'],radius=result['radius'],
             canonical_named_ciphertext=result['canonical_ciphertext'],
             complete_positive_classes=result['positive_classes'],
             conditional_Bayes_exact=result['Bayes_class_exact'],ball_lower_exact=result['ball_lower_exact'],
             ball_upper_exact=result['ball_upper_exact'],members=members,
             aligned_distance=aligned_distance(*[m['plaintext'] for m in members]) if len(members)==2 else 0,
             scope='Exact posterior under the specified synthetic source/TC prior; not uniqueness across arbitrary plaintexts or an Eye result.')
    save('POSTERIOR_WITNESSES.json',out)
    save('WITNESS_CHECKPOINT.json',clock('posterior_witnesses_checkpoint'))
    print({k:(v['tag'],v['N'],v['L'],v['complete_positive_classes'],v['aligned_distance']) for k,v in out.items()})

if __name__=='__main__':main()
