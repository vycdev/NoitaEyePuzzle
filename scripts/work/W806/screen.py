"""W806 paired passage screen. Run from repository root with python3 -B."""
from collections import Counter, defaultdict
import json
import time

from inputs806 import (OUT, STAGES, eyes, packets, save,
                       slots, source)
from ordered import decide
from practice import exercise, MODES

LIMIT = 2_000_000


def count(strings):
    return [len(strings),sum(strings.values())]


def index_filter(wire, group, sizes, route):
    """Free-choice filter, including exact multiplicities and first conflicts."""
    first = {}
    repeat = []
    for i,c in enumerate(wire):
        j = first.setdefault(c,i)
        if i != j:
            repeat.append((i,j))
    survivors = {}
    fails = Counter()
    for text,weight in group.items():
        if not route:
            bad = next((i for i,j in repeat if text[i] != text[j]),None)
            if bad is not None:
                fails['owner',bad] += weight
                continue
            used = [0]*len(sizes)
            for i in first.values():
                x = text[i]
                used[x] += 1
                if used[x] > sizes[x]:
                    fails['capacity',i] += weight
                    break
            else:
                survivors[text] = weight
        else:
            by_card = dict(zip(wire,text))
            if all(by_card[v] == x for v,x in zip(wire,text)):
                letter_counts = Counter(by_card.values())
                if all(n <= sizes[x] for x,n in letter_counts.items()):
                    survivors[text] = weight
    receipt = {'support':count(survivors),'cards':len(first),'repeats':repeat,
               'failed':{f'{k}.{i}':n for (k,i),n in sorted(fails.items())}}
    if not route:
        assert sum(fails.values()) + sum(survivors.values()) == sum(group.values())
    return survivors,receipt


def indexed_pairs(wires, hits, route):
    a,b = wires
    left,right = hits
    shared = sorted(set(a) & set(b))
    if route == 0:
        lookup = defaultdict(list)
        for t in right:
            lookup[bytes(t[b.index(c)] for c in shared)].append(t)
        for t in left:
            for u in lookup.get(bytes(t[a.index(c)] for c in shared),()):
                yield t,u
    else:
        # Posting lists rather than tuple keys. Each owner must agree.
        posts = defaultdict(set)
        for t in left:
            for v,x in zip(a,t):
                if v in shared:
                    posts[v,x].add(t)
        for u in right:
            options = [posts[v,x] for v,x in dict(zip(b,u)).items() if v in shared]
            ok = set.intersection(*options) if options else left.keys()
            for t in ok:
                yield t,u


def run_cell(wires,g,s,sizes,groups,free,mode,route,limit=LIMIT,join_always=False):
    result, trace = [], []
    visited = 0
    prev = None
    for lengths in STAGES:
        sides = tuple(w[:n] for w,n in zip(wires,lengths))
        hits = []
        row = dict(lengths=lengths, panels=[])
        for k,w in enumerate(sides):
            stage = (k,len(w))
            selected = {}
            failures = Counter()
            for text,freq in free[stage].items():
                why = decide(sizes,[(w,text)],g,s,mode,route)
                if why == 'ok':
                    selected[text] = freq
                else:
                    failures[why] += freq
            assert sum(selected.values())+sum(failures.values()) == sum(free[stage].values())
            if mode == 'free':
                assert selected == free[stage]
            hits.append(selected)
            row['panels'].append(dict(survive=count(selected),failed=failures))
        both, failures = {}, Counter()
        if mode == 'pause' or (mode == 'always' and join_always):
            for t,u in indexed_pairs(sides,hits,route):
                if prev is not None:
                    # Reject any pair whose shorter prefixes already conflict.
                    i,j = result[-1]['lengths']
                    if (t[:i],u[:j]) not in prev:
                        continue
                visited += 1
                if visited > limit:
                    raise TimeoutError('join cap')
                freq = hits[0][t]*hits[1][u]
                why = decide(sizes,list(zip(sides,(t,u))),g,s,mode,route)
                if why == 'ok':
                    both[t,u] = freq
                else:
                    failures[why] += freq
            row.update(joint=count(both), tested=visited-sum(q['tested'] for q in result),
                       weight=sum(failures.values())+sum(both.values()), rejected=failures)
            prev = both
        result.append(row)
        trace.append((hits,both))
    return result,trace


def group_data(data,starts,route):
    if not route:
        full = Counter(data[i:i+64] for i in starts)
        groups = {}
        for n in (20,24,40,64):
            counter = Counter()
            for t,f in full.items():
                counter[t[:n]] += f
            groups[n] = counter
    else:
        groups = {n:Counter(data[i:i+n] for i in starts) for n in (20,24,40,64)}
    return groups


def free_filter(wires,groups,sizes,route):
    allowed, receipt = {}, {}
    for pair in STAGES:
        for i,k in enumerate(pair):
            allowed[i,k], receipt[f'{i}.{k}'] = index_filter(wires[i][:k],groups[k],sizes,route)
    return allowed,receipt


def test_index(cases,sizes):
    checked = 0
    for events,g,s,mode,k in cases:
        if k == 7:
            continue  # intentionally non-legal wires
        wires = tuple(w for w,_ in events)
        songs = [t for _,t in events]
        data = songs[0]+songs[1]+songs[0]
        starts = [0,64,128]
        group = group_data(data,starts,0)
        assert group == group_data(data,starts,1)
        traces = []
        for r in range(2):
            free,_ = free_filter(wires,group,sizes,r)
            _,tr = run_cell(wires,g,s,sizes,group,free,'pause',r)
            traces.append(tr)
            for pair,(hits,both) in zip(STAGES,tr):
                cropped = [w[:n] for w,n in zip(wires,pair)]
                direct = {}
                for t in group[pair[0]]:
                    for u in group[pair[1]]:
                        es = list(zip(cropped,(t,u)))
                        if decide(sizes,es,g,s,'pause',1-r) == 'ok':
                            direct[t,u] = group[pair[0]][t]*group[pair[1]][u]
                        checked += 1
                assert direct == both
        assert traces[0] == traces[1]
    return checked


def main():
    before = time.monotonic()
    data,starts,sizes,info = source()
    controls = json.loads((OUT/'controls.json').read_text())
    assert controls['source'] == info
    result,cases = exercise(data,starts,sizes)
    assert controls['full'] == result
    checks = test_index(cases,sizes)
    groups = group_data(data,starts,0)
    assert groups == group_data(data,starts,1)
    print('index checks',checks,flush=True)
    rows,decks,ids = eyes()
    out = dict(inputs=ids,source=info,checked_joins=checks,
               groups={n:count(gs) for n,gs in groups.items()})
    budget = [0.,0.]
    free_sets = {}
    sets = {1:{},3:{}}
    all_cells = []
    for packet,rr,dd in packets(rows,decks):
        for d,(B,s) in dd.items():
            for frame in (1,3):
                wires,g = slots(rr,B,frame)
                # Independent reversal by list lookup, including relabelled c2.
                other = tuple(bytes(B.index(v) for v in rr[i][frame:frame+64]) for i in (0,6))
                assert wires == other and g == (-1 if frame == 1 else B.index(rr[6][2]))
                if frame not in free_sets:
                    a = time.process_time()
                    free_sets[frame],rec = free_filter(wires,groups,sizes,0)
                    budget[0] += time.process_time()-a
                    a = time.process_time()
                    assert free_sets[frame] == free_filter(other,groups,sizes,1)[0]
                    budget[1] += time.process_time()-a
                    sets[frame]['free'] = rec
                    sets[frame]['shape'] = signature(wires,g)
                    print('free',frame,{k:t['support'] for k,t in rec.items()},flush=True)
                assert signature(wires,g) == sets[frame]['shape']
                rcell = dict(packet=packet,deck=d,frame=frame,retained_slot=g)
                for mode in MODES:
                    if mode == 'free' and 'free_replayed' in sets[frame]:
                        continue
                    traces = []
                    for r in range(2):
                        st = time.process_time()
                        res,trace = run_cell(wires,g,s,sizes,groups,free_sets[frame],mode,r)
                        budget[r] += time.process_time()-st
                        assert budget[r] < 1500, 'CPU cap'
                        if not r:
                            rcell[mode] = res
                        traces.append(trace)
                    assert traces[0] == traces[1]
                    if mode == 'free':
                        sets[frame]['free_replayed'] = True
                all_cells.append(rcell)
                print(packet,d,frame,[p['survive'] for p in rcell['pause'][0]['panels']],
                      rcell['pause'][0]['joint'],list(map(lambda x:round(x,3),budget)),flush=True)
    out.update(by_frame=sets,cells=all_cells,route_cpu=budget,wall=time.monotonic()-before)
    save('screen.json',out)


def signature(wires,g):
    # All relabellings and deck permutations are aliases for free choice.
    ids = {g:0}
    return [[ids.setdefault(v,len(ids)) for v in w] for w in wires]


if __name__ == '__main__':
    main()
