"""Independent saved-output recount. No Eye loader and no new search."""
from deck960_common import *
import functools, shutil, importlib.util

def route_count(A, route):
    @functools.lru_cache(None)
    def visit(d, previous):
        if d==6:
            return 1
        low=0 if d==0 else previous+int(route[d-1]>route[d])
        return sum(visit(d+1,x) for x in range(low,A))
    return visit(0,0)

def run():
    clock('stage5_independent_recount_before')
    started=time.monotonic()
    pins=read(R/'PINS.json')
    for p,h in pins['files'].items():
        assert sha(Path(p) if Path(p).is_absolute() else ROOT/p)==h,('PIN_CHANGED',p)
    # Deliberately do not re-open or rehash the Eye packet during closeout.
    assert pins['eye_packet']['hash_only'] and not pins['eye_packet']['parsed']
    menu=read(R/'DECK_MENU.json')
    assert sha(R/'DECK_MENU.json')==read(R/'MENU_SEAL.json')['sha256']
    assert sha(ROOT/'scripts/deck960_layouts.py')==menu['scripts_sha256']
    replay=read(R/'REPLAY.json');seal=read(R/'REPLAY_SEAL.json')
    assert sha(G/'replay/OUTPUTS.json')==seal['output_sha256']
    outputs=read(G/'replay/OUTPUTS.json');inp=read(G/'replay/INPUT.json')
    # Dynamic-programming count, separate from the production recursion and
    # the closed stars-and-bars formula used by Stage0.
    counts={r:route_count(30,r) for r in ROUTES}
    assert sum(counts.values())==30**6
    expected=sum(counts[ROUTES[r]] for r,m,o in inp['labels'])
    assert expected==replay['total_words']==seal['total_words']
    at=0;hits=[];calls=[]
    for out in outputs:
        assert out['lo']==at and out['hi']>at and out['stats'][0]==out['hi']-at and not out['stats'][7]
        at=out['hi'];hits+=out['hits']
        calls.append(dict(kind='historical_synthetic_replay',lo=out['lo'],hi=out['hi'],tested=out['stats'][0],accepted=len(out['hits']),complete=True))
    assert at==expected and len(hits)==replay['accepted_keys']
    # A third representation: copied pure Python949 literal deck model.
    source=ROOT/'scripts/engrt949_model.py';target=ROOT/'scripts/deck960_python949.py'
    assert sha(source)==pins['files']['scripts/engrt949_model.py']
    shutil.copyfile(source,target)
    spec=importlib.util.spec_from_file_location('deck960_python949',target)
    model=importlib.util.module_from_spec(spec);spec.loader.exec_module(model)
    unique=set();texts=set();verified=0
    for key,plain in hits:
        assert tuple(key) not in unique;unique.add(tuple(key));texts.add(digest(plain))
        decoded,depth=model.physical(30,'H3',inp['ciphertext'],key,True)
        assert decoded==split(plain) and depth==L
        encoded,depth=model.physical(30,'H3',split(plain),key)
        assert encoded==inp['ciphertext'] and depth==L
        verified+=len(plain)
    assert len(texts)==1 and verified==303992
    eq=read(R/'EQUIVALENCE_CHECKS.json')
    assert eq['same_as_naming_cells']==48 and eq['deck_new_cells']==0
    parameter_counts={row['id']:row['raw_extra_parameters'] for row in menu['layouts']}
    tally={k:0 for k in ['small_bodies','small_characters','full_bodies','full_characters','affine_bodies','affine_characters','base_expansion_checks','errors']}
    checker_calls=0
    for row in eq['per_alphabet_rows']:
        n=parameter_counts[row['layout']]
        expected_row=dict(small_bodies=64*n*128,small_characters=64*n*128*7,full_bodies=64*n*9,full_characters=64*n*1027,affine_bodies=3*n*9,affine_characters=3*n*1027,base_expansion_checks=64+3*n,errors=0)
        assert all(row[k]==v for k,v in expected_row.items()),row
        for k,v in expected_row.items():tally[k]+=v
        checker_calls+=n*(64*2+3)
    for row in eq['rows']:
        per=[p for p in eq['per_alphabet_rows'] if p['rule']==row['rule'] and p['layout']==row['layout']]
        assert len(per)==2 and row['label']=='DECK_SAME_AS_NAMING'
        assert all(row['checks'][k]==sum(p[k] for p in per) for k in tally)
    faults=read(R/'FAULTS.json')
    assert faults['caught']==3 and all(x['stats'][2]>0 for x in faults['rows']) and not faults['baseline'][2]
    pairs=read(R/'NAMING_OVERLAP.json')
    assert pairs['ordered_pair_bijection_checks']==64*sum(parameter_counts.values())**2
    assert pairs['anchor_composition_checks']==pairs['ordered_pair_bijection_checks']
    assert all(row['outside_951_witness'] is not None for row in pairs['rows'])
    for row in pairs['rows']:
        w=row['outside_951_witness'];h=w['map']
        assert sorted(h)==list(range(83)) and digest(h)==w['map_sha256']
    write(R/'RECOUNT.json',dict(label='PASS',search_production_calls=calls,search_calls=len(calls),summed_rank_words=expected,replay_catalogue_keys=len(hits),replay_distinct_texts=len(texts),pure_python949_decode_and_reencrypt_characters=verified,stage1_checker_calls=checker_calls,stage1_baseline_plus_fault_calls=4,totals=tally,total_equivariance_characters=sum(tally[k] for k in ['small_characters','full_characters','affine_characters']),ordered_layout_pair_checks=pairs['ordered_pair_bijection_checks'],all_pins_unchanged=True,eye_packet_reopened=False,eye_search_calls=0,pilot_search_calls=0,gate_search_calls=0,source_copy_sha256=sha(target),independent_count='dynamic programming on stable rank inequalities, summed over authenticated warmup tuples',scope='all2production searches replayed and independently recounted; Stage1 universal proof supported by controlled finite checks'))
    charge('stage5_independent_recount',time.monotonic()-started)
    clock('stage5_recount_checkpoint',label='PASS')

def alias_only():
    clock('stage5_alias_recount_before')
    started=time.monotonic()
    a=read(R/'LAYOUT_ALIASES.json')
    assert a['row_and_col7']['inverse_multiplier']==12
    for m in range(1,83):
        assert 7*m%83 and (12*(7*m%83))%83==m
    # Invert the independently specified7-column traversal at all83 positions.
    traversal=[x for c in range(7) for x in range(c,83,7)]
    assert all(traversal[p]==7*p%83 for p in range(83))
    assert len(a['base_cyclic_six_column_routes'])==6
    for row in a['base_cyclic_six_column_routes']:
        traversal=[x for c in row['columns'] for x in range(c,83,6)]
        assert traversal==[(6*p+row['columns'][0])%83 for p in range(83)]
    assert a['literal_parameter_aliases']['KEYCOL6']['parameter_alias_class_sizes']==[6,15,15]
    z=read(R/'RECOUNT.json')
    z['structural_alias_recount']=dict(label='PASS',all82affine_multipliers=True,seven_column_positions=83,cyclic_six_column_routes=6,keyword_nominal_parameters=36,keyword_distinct_route_classes=3)
    write(R/'RECOUNT.json',z)
    charge('stage5_alias_recount',time.monotonic()-started)
    clock('stage5_alias_recount_checkpoint',label='PASS')

if __name__=='__main__':
    if '--alias-only' in sys.argv:alias_only()
    else:run()
