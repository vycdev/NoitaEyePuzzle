"""Independent physical replay and post-seal, explicitly answer-aware ambiguity audit."""
import sys
sys.dont_write_bytecode = True
import copy
import hashlib
import itertools
import json
import math
from pathlib import Path
from known_plaintext_ladder_solver_20261029 import canonical
from known_plaintext_ladder_run_20261029 import ROOT, OUT, GEN, pin, put, clock

N=83


def inverse(p):
    q=[0]*N
    for i,v in enumerate(p):q[v]=i
    return q


def physical(key, letters):
    """Track each card's slot, rather than using the historical deck-array update."""
    pos=inverse(key['deck']);out=[]
    actions=[inverse(a) for a in key['actions']]
    cycle=key['family']=='near_class'
    for a in letters:
        if cycle:out.append(pos.index(key['read'][a]))
        pos=[actions[a][p] for p in pos]
        if not cycle:out.append(pos.index(0))
    return out


def legal(key):
    assert sorted(key['deck'])==list(range(N))
    assert all(sorted(p)==list(range(N)) for p in key['actions'])
    if key['family']=='near_class':
        assert len(set(key['read']))==len(key['read'])
        p=0;seen=set()
        for _ in range(N):seen.add(p);p=key['S'][p]
        assert p==0 and len(seen)==N
        assert not set(key['read']) & {key['S'][p] for p in key['read']}
        sinv=inverse(key['S'])
        for a,action in enumerate(key['actions']):
            T=[sinv[v] for v in action];support=[p for p in range(N) if T[p]!=p]
            assert len(support) in (0,3)
            if support:
                x=support[0];assert T[T[T[x]]]==x and T[T[x]]!=x
            assert all(action[r]!=key['read'][a] for r in key['read'])
    else:
        heads=[p[0] for p in key['actions']]
        assert 0 not in heads and len(set(heads))==len(heads)
    return True


def materialize(k,family):
    if family=='cycle3':
        deck=inverse(k['phi']);S=[(p+1)%N for p in range(N)];actions=[]
        for on,q in zip(k['enabled'],k['triples']):
            T=list(range(N))
            if on:
                for p,v in zip(q,q[1:]+q[:1]):T[p]=v
            actions.append([S[p] for p in T])
        return dict(family='near_class',deck=deck,read=k['read'],S=S,actions=actions,
                    enabled=k['enabled'],perturbations=k['triples'])
    deck=list(range(N));deck[0],deck[k['zero']]=deck[k['zero']],deck[0]
    return dict(family='full_xgak',deck=deck,actions=[inverse(p) for p in k['inverse']])


def ambiguity(answer):
    key=answer['key'];flat=sum(answer['known'],[]);A=answer['A']
    unused=[a for a in range(A) if a not in flat]
    result=dict(unused_letters=unused,unused_names=[answer['alphabet'][a] for a in unused],
                key_lower_bound='1',log2_key_lower_bound=0.,certificate=None)
    if not unused:return result
    alternate=copy.deepcopy(key);a=unused[0]
    if answer['family']=='cycle3':
        outside=[p for p in range(N) if p not in key['read']]
        for triple in itertools.permutations(outside[:4],3):
            T=list(range(N))
            for p,v in zip(triple,triple[1:]+triple[:1]):T[p]=v
            action=[key['S'][p] for p in T]
            if action!=key['actions'][a]:break
        alternate['actions'][a]=action;alternate['enabled'][a]=True
        alternate['perturbations'][a]=list(triple)
        choices=1+2*math.comb(N-A,3)
        bound=choices**len(unused)
        rule='For each unused letter independently, identity or any oriented 3-cycle on the non-read bank; fixed deck, reads and common S.'
    else:
        alternate['actions'][a][1],alternate['actions'][a][2]=alternate['actions'][a][2],alternate['actions'][a][1]
        choices=math.factorial(82);bound=choices**len(unused)
        rule='For each unused letter independently, all 82! tail permutations with its original head fixed; deck and other actions fixed.'
    legal(alternate)
    replay=[physical(alternate,row) for row in answer['known']]
    assert replay==answer['ciphertext']
    assert canonical(alternate)!=canonical(key)
    # Equal decks force the position relabeling to be identity because all labels are distinct.
    assert alternate['deck']==key['deck'] and alternate['actions']!=key['actions']
    result.update(key_lower_bound=str(bound),log2_key_lower_bound=math.log2(choices)*len(unused),
                  choices_per_unused_letter=str(choices),rule=rule,
                  certificate=dict(changed_letter=a,changed_name=answer['alphabet'][a],
                    replacement_action=alternate['actions'][a],
                    replacement_enabled=alternate.get('enabled',[None]*A)[a],
                    replacement_perturbation=alternate.get('perturbations',[None]*A)[a],
                    legal=True,full_given_plaintext_reencryption=True,gauge_inequivalent=True,
                    gauge_proof='Identical complete deck labelings force h=id; a named action differs.',
                    ciphertext_sha256=hashlib.sha256(json.dumps(replay,separators=(',',':')).encode()).hexdigest()))
    return result


def main():
    clock('before stage1 post-seal evaluation')
    seal=json.loads((OUT/'PILOT_SEAL.json').read_text())
    for row in seal['rows']:assert pin(ROOT/row['output']['path'])==row['output']
    protocol=json.loads((OUT/'PROTOCOL.json').read_text());rows=[]
    for case in protocol['pilot_cases']:
        cid=case['id'];answer=json.loads((GEN/'evaluator'/f'{cid}.json').read_text())
        output=json.loads((GEN/'outputs'/f'unknown_{cid}.json').read_text())
        fixed=json.loads((GEN/'outputs'/f'fixed_{cid}.json').read_text())
        legal(answer['key'])
        assert [physical(answer['key'],pt) for pt in answer['known']]==answer['ciphertext']
        control_ok=fixed['status']=='sat' and fixed.get('key')==canonical(answer['key'])
        if control_ok:
            control_key=materialize(fixed['key'],case['family']);legal(control_key)
            assert [physical(control_key,pt) for pt in answer['known']]==answer['ciphertext']
        exact=False;replay=False
        if 'key' in output:
            recovered=materialize(output['key'],case['family']);legal(recovered)
            replay=[physical(recovered,pt) for pt in answer['known']]==answer['ciphertext']
            assert replay,'SAT model does not independently re-encrypt'
            exact=output['key']==canonical(answer['key'])
        rows.append(dict(id=cid,family=case['family'],book=answer['book'],characters=200,
                         status=output['status'],seconds=output['seconds'],build_seconds=output.get('build_seconds'),
                         fixed_key_control=control_ok,fixed_key_seconds=fixed['seconds'],
                         exact_key_up_to_gauge=exact,reencrypts=replay,success=exact and replay,
                         projection_seconds=output['seconds']*1027/200 if exact and replay else None,
                         ambiguity=ambiguity(answer)))
    families={}
    for family in ['cycle3','full_xgak']:
        q=[r for r in rows if r['family']==family]
        passes=sum(r['success'] for r in q)
        projected=max((r['projection_seconds'] or math.inf) for r in q)
        families[family]=dict(exact_key_recoveries=passes,plants=len(q),
             fixed_key_controls=sum(r['fixed_key_control'] for r in q),
             exact_ambiguity_certificates=sum(r['ambiguity']['certificate'] is not None for r in q),
             passes=passes==2 and projected<=600,
             projected_seconds=projected if math.isfinite(projected) else None)
    result=dict(rows=rows,families=families,stop=not any(r['passes'] for r in families.values()),
                answer_aware_ambiguity_is_not_recovery=True,clock=clock('stage1 evaluated checkpoint'))
    put('PILOT.json',result)
    if result['stop']:
        put('NOT_RUN.json',dict(stage2='NOT_RUN',stage3='NOT_RUN',stage4='NOT_RUN',
            reason='Both families fail the explicit exact-key-up-to-gauge pilot. Stop instruction applies.',
            full_plaintext_recoveries=None,smallest_successful_crib=None,wrong_crib_rejection_rate=None,
            equality_uplift=None,eye_data_reads=0,eye_map_reads=0,owner_gate_credit=0,
            qualification='Unrun measurements are unavailable, not measured zero successes/rejections.'))
    print(json.dumps(dict(families=families,stop=result['stop'])),flush=True)


if __name__=='__main__':main()
