"""Late independent full-map source check. Its failure invalidates pilot power."""
from study920 import *
def run():
    clock('late_full_ciphertext_framing_check')
    passages=read(ROOT/'results/coded_input_deck_20261030/PASSAGE_POSITIONS.json')['passages']
    def pattern(xs):
        names={};return [names.setdefault(x,len(names)) for x in xs]
    rows=[]
    for i in range(4):
        p=read(G/'pilot/inputs'/f'pilot_{i}_plant.json');hits=[]
        for w in passages:
            a=p['cipher'][w['i']][w['start']:w['end']]
            b=p['cipher'][w['j']][w['other_start']:w['other_end']]
            hits.append(pattern(a)==pattern(b))
        rows.append(dict(case=i,full_isomorphs=sum(hits),total=18,match=hits))
    good=all(r['full_isomorphs']==18 for r in rows)
    atomic(D/'CIPHERTEXT_FRAMING_AUDIT.json',dict(rows=rows,all_full_maps=good,source='Post-seal independent pattern check prompted by916 SOURCE_AMENDMENT; no Eye bytes.'))
    atomic(D/'VALIDITY.json',dict(label='PASS' if good else 'FAILED_CONTROL',scientific_power_credit=good,earlier_controls_scope='Tiny counts, supplied-key membership and injected faults only; they omitted a required full-ciphertext map geometry check.',cause='Source builder coupled passage plaintext but omitted preceding3 context letters needed for identical reader/action histories.',frozen_diagnostic_label=read(D/'FORECAST.json')['label'],diagnostic_label_credit=False,repair_after_comparison=False,no_request=True))
    if not good:
        original=G/'CONTROLS_BEFORE_CONTEXT_AUDIT.json'
        if not original.exists():shutil.copyfile(D/'CONTROLS.json',original)
        controls=read(original);controls.update(passed=False,primitive_controls_passed=True,final_label='FAILED_CONTROL',full_ciphertext_map_counts=[r['full_isomorphs'] for r in rows],required_maps_per_plant=18,original_receipt=pin(original),detected_after_pilot=True)
        atomic(D/'CONTROLS.json',controls)
    return good
if __name__=='__main__':run()
