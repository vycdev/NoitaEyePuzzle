"""Independent one-card baseline and frozen synthetic pair-strength comparison."""
import argparse
import hashlib
import importlib.util
import itertools
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAIR_SOURCE = ROOT/'results/prefix_pair_solver_v1/solver.py'
PAIR_SHA = '4a2349ec020e1b0a44bfaa686ff530a058ff458447325a5a7d286e0ce20998ae'


def physical_maps(n):
    maps = []
    for q in range(n):
        deck = list(range(n))
        deck = deck[:q+1][::-1] + deck[q+1:]
        deck = deck[-1:] + deck[:-1]
        maps.append([deck.index(z) for z in range(n)])
    return maps


def one_card(n, ciphertext, label, domains):
    """Exact event-local rank supports, arbitrary initial tracked position."""
    maps = physical_maps(n)
    live = set(range(n)); edges = []
    for c, ranks in zip(ciphertext, domains):
        layer = [(z, q, maps[q][z]) for z in sorted(live) for q in sorted(set(ranks))
                 if (q == z) == (c == label)]
        edges.append(layer)
        live = {dest for _, _, dest in layer}
    supports = [set() for _ in ciphertext]
    for i in range(len(ciphertext)-1, -1, -1):
        supported = [(z,q) for z,q,dest in edges[i] if dest in live]
        supports[i] = {q for _,q in supported}
        live = {z for z,_ in supported}
    return {'initial_positions':sorted(live), 'rank_supports':[sorted(x) for x in supports]}


def unary_fixedpoint(n, ciphertext, pair, domains):
    current = [set(d) for d in domains]
    passes = 0
    while True:
        passes += 1
        results = [one_card(n, ciphertext, c, current) for c in pair]
        reduced = [current[i].intersection(*(set(r['rank_supports'][i]) for r in results))
                   for i in range(len(current))]
        if any(not d for d in reduced):
            return {'status':'INFEASIBLE_UNARY', 'domains':[sorted(x) for x in reduced], 'passes':passes}
        if reduced == current:
            return {'status':'NONEMPTY_UNARY_FIXEDPOINT', 'domains':[sorted(x) for x in reduced], 'passes':passes}
        current = reduced


def literal_one_card(n, ciphertext, label, domains):
    starts, ranks = set(), [set() for _ in ciphertext]
    # Enumerate complete action words and use materialized decks throughout.
    for z in range(n):
        initial = list(range(n)); initial[0], initial[z] = initial[z], initial[0]
        for word in itertools.product(*domains):
            deck = initial[:]
            for c, q in zip(ciphertext, word):
                if (deck[q] == 0) != (c == label):
                    break
                deck = deck[:q+1][::-1] + deck[q+1:]
                deck = deck[-1:] + deck[:-1]
            else:
                starts.add(z)
                for i, q in enumerate(word): ranks[i].add(q)
    return {'initial_positions':sorted(starts), 'rank_supports':[sorted(x) for x in ranks]}


def save(path, value):
    with path.open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(value, stream, indent=2); stream.write('\n')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', required=True)
    args = parser.parse_args()
    if sys.flags.optimize: raise ValueError('optimized assertions forbidden')
    digest = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
    if digest(PAIR_SOURCE) != PAIR_SHA: raise ValueError('candidate identity')
    out = ROOT/args.output; out.mkdir(parents=True, exist_ok=False)
    save(out/'STARTED.json', {'source_sha256':digest(Path(__file__)), 'pair_source_sha256':PAIR_SHA,
        'one_card_oracle':{'seed':2026100522,'cases':80,'n':[3,4],'length':[1,5],
                           'domains':'Each rank independently included with probability 1/2, including empty domains.'},
        'strictness_menu':'All no-adjacent-repeat sequences: N3 lengths2..6 and N4 lengths2..5, pair(0,1), constant ALL or NO_RANK1 domains. Repeated one-card filtering to a fixed point before pair comparison; node cap100000.',
        'criteria':'Literal one-card supports agree; pair supports contained in unary fixed point; any strictness is recorded, not required. Capped cases UNKNOWN. No Eye data.'})
    spec = importlib.util.spec_from_file_location('pair_candidate',PAIR_SOURCE)
    candidate = importlib.util.module_from_spec(spec); spec.loader.exec_module(candidate)
    rng = random.Random(2026100522)
    oracle_rows = []
    for i in range(80):
        n = rng.choice((3,4)); length = rng.randrange(1,6)
        cipher = [rng.randrange(n) for _ in range(length)]
        label = rng.randrange(n)
        domains = [[q for q in range(n) if rng.randrange(2)] for _ in cipher]
        actual = one_card(n,cipher,label,domains)
        expected = literal_one_card(n,cipher,label,domains)
        if actual != expected: raise ValueError(('one-card oracle disagreement',i))
        oracle_rows.append({'n':n,'cipher':cipher,'label':label,'domains':domains,'expected':expected})
    cases, strict, capped, unary_exclusions = [], [], 0, 0
    for n, max_length in ((3,6),(4,5)):
        for length in range(2,max_length+1):
            for cipher in itertools.product(range(n), repeat=length):
                if any(a==b for a,b in zip(cipher,cipher[1:])): continue
                for prior in ('ALL','NO_RANK1'):
                    q = list(range(n)) if prior=='ALL' else [v for v in range(n) if v!=1]
                    original = [q[:] for _ in cipher]
                    unary = unary_fixedpoint(n,cipher,(0,1),original)
                    if unary['status']=='INFEASIBLE_UNARY': unary_exclusions += 1
                    pair = candidate.solve_pair(n,list(cipher),(0,1),unary['domains'],transition_cap=100000)
                    row = {'n':n,'cipher':list(cipher),'prior':prior,'unary':unary,
                           'pair_status':pair['status'],'pair_rank_supports':pair['rank_supports']}
                    if pair['status']=='UNKNOWN_CAP':
                        capped += 1
                    else:
                        if any(not set(p).issubset(u) for p,u in zip(pair['rank_supports'],unary['domains'])):
                            raise ValueError('pair expanded unary domains')
                        is_strict = unary['status']=='NONEMPTY_UNARY_FIXEDPOINT' and (
                            pair['status']=='INFEASIBLE_PAIR' or pair['rank_supports']!=unary['domains'])
                        if is_strict: strict.append(row)
                    cases.append(row)
    save(out/'oracle_cases.json', oracle_rows)
    save(out/'comparison_cases.json', cases)
    save(out/'strict_cases.json', strict)
    result = {'status':'PASS','one_card_literal_cases':80,'comparison_cases':len(cases),
              'unary_exclusions':unary_exclusions,'pair_caps':capped,
              'strict_cases':len(strict),'strict_pair_exclusions':sum(x['pair_status']=='INFEASIBLE_PAIR' for x in strict),
              'first_strict_case':strict[0] if strict else None,
              'scope':'Synthetic event-local domains only. No Eye input or whole-deck recovery.'}
    save(out/'result.json',result)
    save(out/'COMPLETION.json',{'status':'PASS','source_sha256':digest(Path(__file__)),
                               'result_sha256':digest(out/'result.json')})
    print(json.dumps(result))


if __name__=='__main__': main()
