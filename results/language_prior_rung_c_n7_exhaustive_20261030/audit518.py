"""Read-only final replay of all sealed calibration outputs and frozen inputs."""
from run518 import *

def main():
    try:os.nice(10)
    except PermissionError:pass
    clock('audit_before');regime=read('REGIME.json');selected=classes=truths=0;tie_cells=[]
    for cell in regime['cells']:
        L=cell['L'];sealed=read(f'CAL_L{L}_SEAL.json')
        for path,pin in sealed['files'].items():assert digest(ROOT/path)==pin
        reproduced=[];ties=[]
        for i in range(16):
            stem=f'{518000000+i}_L{L}';pkt=read(f'generated/solver/{stem}.input.json');out=read(f'generated/solver/{stem}.output.json')
            cat=read(f'generated/solver/{stem}.catalogue.json');assert cat['tsv_sha256']==digest(ROOT/f'generated/solver/{stem}.tsv')
            assert len(out['rows'])==len(cat['classes']) and out['classes']>0
            ans=read(f'generated/evaluator/{stem}.answer.json')
            assert physical(ans['key'],ans['plaintext'])==pkt['ciphertext']
            for row in out['rows']:
                assert physical(row['key'],split(row['plaintext'],pkt['params']['lengths']))==pkt['ciphertext'];classes+=1
            got=grade(stem);assert got==cell['rows'][i];truths+=got['truth_present'];selected+=got['arms']['A']['exact_reencryption'];reproduced.append(got)
            truth=canon(x for b in ans['plaintext'] for x in b)
            tr=next(r for r in out['rows'] if tuple(r['plaintext'])==truth)
            maximum=max(Q(r['A_weight']) for r in out['rows'])
            ties.append(dict(tag=pkt['tag'],top_tie_width=sum(Q(r['A_weight'])==maximum for r in out['rows']),truth_is_MAP=Q(tr['A_weight'])==maximum,lexical_MAP_correct=got['arms']['A']['correct'],truth_rank=got['arms']['A']['truth_rank']))
        assert cell['accuracy']==sum(r['arms']['A']['correct'] for r in reproduced)
        assert cell['median_catalogue']==statistics.median(r['classes'] for r in reproduced)
        assert cell['qualifies']==(cell['accuracy']<=8 and cell['median_catalogue']>=4)
        tie_cells.append(dict(L=L,truth_in_MAP_set=sum(r['truth_is_MAP'] for r in ties),lexical_MAP_correct=sum(r['lexical_MAP_correct'] for r in ties),rows=ties))
    assert regime['selected_L']==next((c['L'] for c in regime['cells'] if c['qualifies']),None)
    pins=read('SOURCE_PINS.json')
    for path,pin in pins.items():assert digest(REPO/path)==pin
    for name in ('source448.py','language436.py'):
        assert digest(ROOT/name)==pins[str((HIST/name).relative_to(REPO))]
    for path,pin in read('CATALOGUE_EXACTNESS.json')['saved_B2']['read_only_pins'].items():assert digest(Path(path))==pin
    for path,pin in read('SOURCE_REBUILD.json')['source_pins'].items():assert digest(REPO/path)==pin
    assert digest(ROOT/'generated/language_model.json')==read('SOURCE_REBUILD.json')['model_sha256']
    assert digest(ROOT/'generated/word_shapes.json')==read('SOURCE_REBUILD.json')['dictionary_sha256']
    no_fresh=not any((ROOT/'generated/solver').glob('5181*.input.json')) and not any((ROOT/'generated/solver').glob('5182*.input.json'))
    if regime['selected_L'] is None:assert no_fresh and not (ROOT/'PROTOCOL.json').exists()
    fixture_rehearsal()
    save('BASELINE_TIES.json',dict(cells=tie_cells,interpretation='Exact Fraction ties, no post-hoc change to the lexical selection rule.'))
    result=dict(status='PASS',calibration_cases=64,truth_membership=truths,selected_exact_physical_reencryptions=selected,all_catalogue_representatives_replayed=classes,complete_legal_tuple_counts_per_packet=108380160,complete_legal_tuple_counts_all64=64*108380160,all_output_seals_preserved=True,all_historical_source_model_pins_preserved=True,no_fresh_generation=no_fresh,checkpoint=clock('audit_checkpoint'))
    save('FINAL_AUDIT.json',result);print(json.dumps(result),flush=True)

if __name__=='__main__':main()
