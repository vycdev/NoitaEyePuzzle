"""Finite key-free ABA certificate; no corpus, model, solver or captured source import."""
from __future__ import annotations
import argparse
import ast
import hashlib
import json
import os
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
SIZE=83
P='scratch/fixed_shuffle_aba_'
SOURCE_BINDINGS={
    'scripts/rotation_shuffle_probe.py':'1f18e86bacbd032f3f4e87c8fb0437fa6b7be2674bdc83ff8ecf652bc24861af',
    'notes/ROTATION_SHUFFLE.md':'b2de5ada33cd1945ebf22c77bff2e04a5a7be8f373850495cc25e93ea5c5803d',
    'notes/ADJACENT_CODEBOOKS.md':'3e0cb1ef8410c630ab0b8cc4d277a22806f73b5a966a4c767a1ae42c4bb70df7',
    'notes/ADJACENT_NORMALIZATION.md':'184a226d27049db24dc982e4ae10e5b6170e308f65d43be363041b42c8a2d3f8'}
SELF='scripts/rotation_shuffle_aba_probe.py'
LETTERS=tuple(range(33,59))
SPACE=(0,*LETTERS)

def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False).encode('ascii')

def write_new(name,value):
    raw=canonical(value)+b'\n'; assert len(raw)<=1048576
    with (ROOT/name).open('xb') as f:
        assert f.write(raw)==len(raw); f.flush(); os.fsync(f.fileno())
    return {'path':name,'sha256':hashlib.sha256(raw).hexdigest(),'size_bytes':len(raw)}

def inverse(permutation):
    result = [None] * len(permutation)
    for i, p in enumerate(permutation):
        result[p] = i
    return result

def fixed_shuffles():
    """new_deck[i]=rotated_deck[B[i]], independently of selected rank."""
    result, seen = {}, set()
    def add(name, p):
        assert sorted(p) == list(range(SIZE))
        if tuple(p) not in seen:
            seen.add(tuple(p))
            result[name] = p
    add("identity", list(range(SIZE)))
    for distance in range(1, SIZE):
        p = list(range(SIZE))
        p[0], p[distance] = p[distance], p[0]
        add(f"swap_top_{distance}", p)
        p = list(range(1, SIZE))
        p.insert(distance, 0)
        add(f"move_top_to_{distance}", p)
    for distance in range(2, SIZE):
        p = list(range(SIZE))
        p.pop(1)
        p.insert(distance, 1)
        add(f"move_second_to_{distance}", p)
    add("reverse", list(range(SIZE-1, -1, -1)))
    for cut in (41, 42):
        for first in (0, 1):
            halves = [list(range(cut)), list(range(cut, SIZE))]
            p = []
            for i in range(max(map(len, halves))):
                for side in (first, 1-first):
                    if i < len(halves[side]):
                        p.append(halves[side][i])
            add(f"interleave_cut{cut}_first{first}", p)
            add(f"inverse_interleave_cut{cut}_first{first}", inverse(p))
    for first_front in (False, True):
        p = []
        for i in range(SIZE):
            if bool(i % 2) == first_front:
                p.insert(0, i)
            else:
                p.append(i)
        add(f"alternating_front_back_{int(first_front)}", p)
        add(f"inverse_alternating_front_back_{int(first_front)}", inverse(p))
    for multiplier in range(1, SIZE):
        add(f"mod83_multiply_{multiplier}", [(multiplier*i) % SIZE for i in range(SIZE)])
    return result

def owner_pairs(shuffle,codes,forbid_zero_pair):
    inv=inverse(shuffle); h=inv[0]; code_set=set(codes)
    return [(q,inv[(h-q)%SIZE]) for q in codes if q!=h and
        inv[(h-q)%SIZE] in code_set and
        not(forbid_zero_pair and q==0 and inv[(h-q)%SIZE]==0)]

def literal_pairs(shuffle,codes,forbid_zero_pair):
    # The first rank is a virtual zero on a labeled identity deck. After this
    # action A=0 is at h. No inverse or owner's return recurrence is used.
    deck=list(range(SIZE)); rotated=deck[:]
    after_first=[rotated[i] for i in shuffle]
    result=[]; code_set=set(codes)
    for q in codes:
        if after_first[q]==0: continue
        rotated=after_first[q:]+after_first[:q]
        after_middle=[rotated[i] for i in shuffle]
        for r in codes:
            if after_middle[r]==0 and not(forbid_zero_pair and q==r==0):
                result.append((q,r))
    return result

def compute():
    shuffles=fixed_shuffles(); assert len(shuffles)==337
    policies={'letters_only':(LETTERS,False),
        'space_collapsed':(SPACE,True),'space_unrestricted':(SPACE,False)}
    rows={}; literal_rank_checks=0
    for name,shuffle in shuffles.items():
        inv=inverse(shuffle); h=inv[0]
        # Exhaust the full83 middle-rank domain, including immediate repeats.
        # This checks the recurrence independently of the selected codebook.
        after_first=[i for i in shuffle]
        for q in range(SIZE):
            rotated=after_first[q:]+after_first[:q]
            after_middle=[rotated[i] for i in shuffle]
            assert after_middle.index(0)==inv[(h-q)%SIZE]
            assert (after_first[q]!=0)==(q!=h)
            literal_rank_checks+=1
        policy_rows={}
        for policy,(codes,forbid_zero_pair) in policies.items():
            pairs=owner_pairs(shuffle,codes,forbid_zero_pair)
            independently_materialized=literal_pairs(shuffle,codes,forbid_zero_pair)
            assert pairs==independently_materialized
            policy_rows[policy]={'supported_pairs':[list(p) for p in pairs],
                'has_local_ABA_support':bool(pairs)}
        rows[name]={'shuffle':shuffle,'post_emit_A_position':h,'policies':policy_rows}
    expected_rejected=[f'swap_top_{d}' for d in range(34,66)]
    for policy in ('letters_only','space_collapsed'):
        rejected=[f'swap_top_{d}' for d in range(1,83) if not rows[f'swap_top_{d}']['policies'][policy]['has_local_ABA_support']]
        assert rejected==expected_rejected
    for d in range(1,83):
        for q,r in map(tuple,rows[f'swap_top_{d}']['policies']['space_unrestricted']['supported_pairs']):
            assert (q,r)==(0,0) or q!=0 and r!=0 and (q+r)%SIZE==d
        assert rows[f'swap_top_{d}']['policies']['space_unrestricted']['has_local_ABA_support']
        if 34<=d<=65:
            assert rows[f'swap_top_{d}']['policies']['space_unrestricted']['supported_pairs']==[[0,0]]
    move_top_exclusions={}
    for policy,distances in (('letters_only',range(34,67)),
        ('space_collapsed',range(60,67)),('space_unrestricted',range(60,67))):
        # The original menu deduplicates move_top_to_1 as swap_top_1.
        excluded=[d for d in range(1,83) if not rows['swap_top_1' if d==1 else f'move_top_to_{d}']['policies'][policy]['has_local_ABA_support']]
        assert excluded==list(distances)
        move_top_exclusions[policy]=excluded
    for d in range(2,83):
        assert all(rows[f'move_second_to_{d}']['policies'][p]['has_local_ABA_support'] for p in policies)
    return {'schema':'fixed-shuffle-aba-scalar-certificate-v1','status':'PASS CONDITIONAL_KEY_FREE_SUPPORT_CERTIFICATE',
        'fixed_menu_count':337,'size':SIZE,'policies':{n:{'codes':list(c),'forbid_zero_zero':z} for n,(c,z) in policies.items()},
        'literal_all_middle_rank_comparisons':literal_rank_checks,'policy_support_comparisons':337*3,
        'rows':rows,'named_swap_conditional_exclusions':expected_rejected,
        'move_top_excluded_distances_by_policy':move_top_exclusions,
        'original_menu_name_aliases':{'move_top_to_1':'swap_top_1'},
        'all_exclusions_require_declared_rank_codebook':True,
        'swap_exclusions_require_forbidden_zero_zero':True,
        'move_top_60_through_66_exclusions_hold_when_zero_zero_allowed':True,
        'inherited_first8_ABA_premise':{'source':'notes/ADJACENT_NORMALIZATION.md',
            'message':'west2','body_indices':[20,21,22],'values':[12,21,12],
            'raw_corpus_not_reopened_or_reverified_by_this_certificate':True},
        'supported_pair_is_only_local_existence_not_common_key':True,
        'actual_mechanism_or_plaintext_or_all_nine_solution_recovered':False,
        'corpus_model_private_ninth_native_solver_or_old_receipt_access':False}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run',action='store_true',required=True)
    parser.add_argument('--source-sha256',required=True)
    args=parser.parse_args()
    if not __debug__: raise RuntimeError('Optimized execution refused.')
    assert not any((ROOT/(P+s)).exists() for s in ('started.json','result.json','failure.json'))
    source_raw={}
    for name,pin in {**SOURCE_BINDINGS,SELF:args.source_sha256}.items():
        raw=(ROOT/name).read_bytes(); assert 0<len(raw)<=1048576
        assert hashlib.sha256(raw).hexdigest()==pin,name
        source_raw[name]=raw
        if name.endswith('.py'): ast.parse(raw,filename=name)
    # The two copied menu functions must match the published source exactly.
    parent={n.name:n for n in ast.parse(source_raw['scripts/rotation_shuffle_probe.py']).body if isinstance(n,ast.FunctionDef)}
    this={n.name:n for n in ast.parse(source_raw[SELF]).body if isinstance(n,ast.FunctionDef)}
    for name in ('inverse','fixed_shuffles'):
        assert ast.dump(parent[name],include_attributes=False)==ast.dump(this[name],include_attributes=False)
    marker=write_new(P+'started.json',{'schema':'fixed-shuffle-aba-started-v1',
        'status':'STARTED sole scalar certificate','source_bindings':{**SOURCE_BINDINGS,SELF:args.source_sha256},
        'menu':337,'middle_ranks':83,'scientific_computation_before_marker':False,
        'corpus_or_protected_payload_access':False})
    try:
        result=compute()
        result['source_bindings']={**SOURCE_BINDINGS,SELF:args.source_sha256}
        result['started_sha256']=marker['sha256']
        for name,raw in source_raw.items(): assert (ROOT/name).read_bytes()==raw
        receipt=write_new(P+'result.json',result)
        print(json.dumps({'status':result['status'],'receipt':receipt,'rows':337,
            'literal_all_middle_rank_comparisons':result['literal_all_middle_rank_comparisons'],
            'policy_support_comparisons':result['policy_support_comparisons'],
            'swap_conditional_exclusions':len(result['named_swap_conditional_exclusions']),
            'move_top_excluded_distances_by_policy':result['move_top_excluded_distances_by_policy'],
            'no_actual_mechanism_plaintext_key_or_all_nine_recovery':True},sort_keys=True))
    except BaseException as error:
        write_new(P+'failure.json',{'status':'FAILED consumed scalar certificate no retry',
            'error_type':type(error).__name__,'error':str(error)[:4000],'started_sha256':marker['sha256']})
        raise

if __name__=='__main__': main()
