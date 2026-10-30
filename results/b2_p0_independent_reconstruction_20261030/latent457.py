#!/usr/bin/env python3
"""Independent finite-state Markov marginal and exact enumeration controls.

This file does not import any producer implementation. The transition array at
order k is indexed by a base-3 context followed by the new symbol.
"""
import itertools
import json
import math
import random
from fractions import Fraction
from pathlib import Path


def forward(tables, emission):
    state = {(): 1.0}
    order = len(tables)
    for row in emission:
        nxt = {}
        for history, mass in state.items():
            index = 0
            for c in history:
                index = index * 3 + c
            for symbol in range(3):
                p = tables[len(history)][3 * index + symbol]
                tail = (history + (symbol,))[-(order - 1):] if order > 1 else ()
                nxt[tail] = nxt.get(tail, 0.0) + mass * p * row[symbol]
        state = nxt
    return sum(state.values())


def direct(tables, emission):
    terms = []
    for seq in itertools.product(range(3), repeat=len(emission)):
        p = 1.0
        for t, symbol in enumerate(seq):
            h = seq[max(0, t - len(tables) + 1):t]
            code = 0
            for c in h:
                code = 3 * code + c
            p *= tables[len(h)][3 * code + symbol] * emission[t][symbol]
        terms.append(p)
    return math.fsum(terms)


def normalise(weights):
    total = sum(weights, Fraction(0))
    if not total:
        return None, None
    probs = [v / total for v in weights]
    return probs, next(i for i, v in enumerate(weights) if v == max(weights))


def gain(a, b):
    return math.log2(float(b / a)) if a and b else None


def run_controls():
    r = random.Random(457000000)
    tables = []
    for n in range(1, 6):
        row = []
        for _ in range(3 ** (n - 1)):
            x = [r.random() + .1 for _ in range(3)]
            row.extend(v / sum(x) for v in x)
        tables.append(row)
    errors = []
    for n in range(1, 8):
        # Explicitly exercise every position as missing, alongside nonuniform observations.
        for missing in range(-1, n):
            e = [[1.0 if i == missing else r.random() for _ in range(3)] for i in range(n)]
            errors.append(abs(forward(tables, e) - direct(tables, e)))
        assert abs(forward(tables, [[1.0] * 3 for _ in range(n)]) - 1) < 1e-12
    # A tiny complete fork/noisy copy/motif/BE law, with a nonuniform shared
    # background and independently drawn motif and BE. Sum all output events.
    q = [Fraction(1, 2), Fraction(1, 3), Fraction(1, 6)]
    total = Fraction(0)
    outputs = {}
    for b, m, be in itertools.product(range(3), repeat=3):
        for fork in itertools.permutations(range(3), 2):
            for edit in range(3):
                ep = Fraction(22, 25) if edit == b else Fraction(3, 50)
                for naming in itertools.permutations(range(3)):
                    out = tuple(naming[x] for x in (edit, m, m, be, fork[0], fork[1]))
                    p = q[b] * q[m] * q[be] * ep / 36
                    outputs[out] = outputs.get(out, Fraction()) + p
                    total += p
    assert total == 1 and sum(outputs.values(), Fraction()) == 1
    assert normalise([]) == (None, None)
    assert normalise([Fraction(0), Fraction(0)]) == (None, None)
    assert normalise([Fraction(1), Fraction(1)])[1] == 0
    assert gain(Fraction(0), Fraction(0)) is None
    a, ai = normalise([Fraction(2), Fraction(1)])
    b, bi = normalise([Fraction(2, 10), Fraction(9, 10)])
    assert ai == 0 and bi == 1 and b[1] > a[1]
    assert max(errors) < 1e-12
    return {'status': 'PASS', 'lengths': list(range(1,8)), 'max_abs_error': max(errors),
            'cases': len(errors), 'tiny_exact_normalizer': str(total),
            'tiny_outputs': len(outputs), 'all_namings': 6,
            'empty_zero_tie_undefined_gain': 'PASS',
            'informative_prior': {'A_selection': ai, 'B_selection': bi,
                                  'A_posterior_class1': str(a[1]), 'B_posterior_class1': str(b[1])}}

if __name__ == '__main__':
    print(json.dumps(run_controls(), indent=2))

# Fixed N9 construction. Candidate labels are anonymous; each of six global
# permutations maps them to model symbols. Nothing here uses origin labels.
def opening_lengths(p):
    a = [0] * 9
    it = iter(p['prefix'])
    for i in range(9):
        for j in range(i+1, 9):
            x = next(it)
            a[i] = max(a[i], x)
            a[j] = max(a[j], x)
    return a


def prefix_tree(text):
    out = []
    for i in range(9):
        for j in range(i+1, 9):
            z = 0
            for x, y in zip(text[i], text[j]):
                if x != y:
                    break
                z += 1
            out.append(z)
    return out


def acceptance_geometry(p):
    """Enumerate overwrite choices and test preservation of forced forks.

    A previous BE at t+1 may overwrite a child of the current fork. A
    partial overwrite is incompatible with a child's forced equality, and
    overwriting two or more fork children cannot guarantee their inequality.
    """
    forks = {t: children for t, _, children in p['forks']}
    allowed = {}
    for t, _, children in p['forks']:
        next_fork = forks.get(t+1)
        valid = []
        for child in children:
            changed = set(child)
            if next_fork:
                touched = [set(c) & changed for c in next_fork]
                if any(s and s != set(c) for s, c in zip(touched, next_fork)):
                    continue
                if sum(bool(s) for s in touched) >= 2:
                    # One common BE token would make distinct children equal.
                    continue
                if sum(bool(s) for s in touched) == 1:
                    raise ValueError('token-dependent acceptance outside fixed N9 geometry')
            valid.append(child)
        allowed[t+1] = valid
    probability = math.prod(len(allowed[t+1]) / len(children) for t, _, children in p['forks'])
    return allowed, probability


def source_scores(p, text, model):
    """Return six named log2 probabilities under the frozen surrogate."""
    import numpy as np
    if len(text) != 9 or list(map(len, text)) != p['lengths'] or prefix_tree(text) != p['prefix']:
        return [None] * 6
    tables = [np.exp2(np.array(t, dtype=float)) for t in model['log2_tables']]
    perms = list(itertools.permutations(range(3)))
    lengths = p['lengths']; opening = opening_lengths(p)
    forks = {t: children for t, _, children in p['forks']}
    choices, accept = acceptance_geometry(p)
    assert abs(accept - 1/6) < 1e-15
    assignments = {t: list(itertools.permutations(range(3), len(ch))) for t, ch in forks.items()}

    def emissions(t, excluded):
        children = forks.get(t, [])
        assignment_list = assignments.get(t, [()])
        parent = {b: k for k, group in enumerate(children) for b in group}
        val = [0., 0., 0.]
        for base in range(3):
            for assignment in assignment_list:
                term = 1.
                for b in range(9):
                    if t >= lengths[b] or b in excluded:
                        continue
                    x = assignment[parent[b]] if b in parent else base
                    y = text[b][t]
                    term *= (float(x == y) if t <= opening[b] else (.88 if x == y else .06))
                val[base] += term / len(assignment_list)
        # named model state z corresponds to candidate base inverse_perm[z].
        return np.array([[val[perm.index(z)] for z in range(3)] for perm in perms])

    early = np.empty((6, 6, 3))
    for t in range(6):
        if t not in choices:
            early[:, t, :] = emissions(t, set())
        else:
            e = np.zeros((6, 3))
            for child in choices[t]:
                symbols = {text[b][t] for b in child}
                if len(symbols) != 1:
                    continue
                x = next(iter(symbols))
                e += emissions(t, set(child)) * np.array([tables[0][perm[x]] for perm in perms])[:,None] / len(choices[t])
            early[:, t, :] = e
    tail = {}
    for t in range(6,max(lengths)):
        for mask in range(4):
            for child in (range(3) if t == 6 else [-1]):
                skip = ({1} if mask & 1 else set()) | ({2} if mask & 2 else set())
                if child >= 0: skip.add(child)
                tail[t,mask,child] = emissions(t, skip)

    geometry = []
    for m in range(p['motif_min'], p['motif_max']+1):
        starts = [range(opening[b]+1, lengths[b]-m-offset+1)
                  for b,offset in zip((1,2),p['motif_offsets'])]
        denominator = len(starts[0])*len(starts[1])*3*(p['motif_max']-p['motif_min']+1)
        for s1,s2 in itertools.product(*starts):
            cells = [[] for _ in range(m)]; covered = set()
            for b,s,offset in zip((1,2),(s1,s2),p['motif_offsets']):
                for start in (s,s+offset):
                    for k in range(m):
                        cells[k].append((b,start+k)); covered.add((b,start+k))
            for child in range(3):
                motif = []
                for group in cells:
                    vals = {text[b][t] for b,t in group if (b,t) != (child,6)}
                    if len(vals) != 1: break
                    motif.append(next(iter(vals)))
                if len(motif) != m: continue
                weights = []
                for perm in perms:
                    context = 0; w = tables[0][perm[text[child][6]]] / denominator
                    for j,x in enumerate(motif):
                        idx = context*3+perm[x]; w *= tables[min(j,len(tables)-1)][idx]
                        context = idx % (3 ** min(j+1,len(tables)-1))
                    weights.append(w)
                masks = [int((1,t) in covered) + 2*int((2,t) in covered) for t in range(6,max(lengths))]
                geometry.append((child,masks,weights))
    if not geometry: return [None]*6
    batch = np.empty((len(geometry),6,max(lengths),3)); batch[:,:,:6,:] = early
    for i,(child,masks,_) in enumerate(geometry):
        for t,mask in enumerate(masks,6): batch[i,:,t,:] = tail[t,mask,child if t==6 else -1]
    alpha = np.ones((len(geometry)*6,1)); e = batch.reshape(-1,max(lengths),3)
    logscale = np.zeros(len(alpha))
    alive = np.ones(len(alpha),dtype=bool)
    for t in range(max(lengths)):
        n = min(t,len(tables)-1)
        joint = alpha[:,:,None] * tables[n].reshape(-1,3)[None,:,:] * e[:,t,None,:]
        alpha = joint.reshape(len(alpha),-1) if t < len(tables)-1 else joint.reshape(len(alpha),3,-1).sum(axis=1)
        scale = alpha.sum(axis=1)
        alive &= scale > 0
        logscale[alive] += np.log2(scale[alive])
        alpha[alive] /= scale[alive,None]
    w = np.array([g[2] for g in geometry]).reshape(-1)
    named=[]
    for name in range(6):
        inds=np.arange(name,len(alpha),6)
        terms=[logscale[i]+math.log2(w[i]) for i in inds if alive[i] and w[i]>0]
        if not terms: named.append(None); continue
        top=max(terms); named.append(float(top+math.log2(math.fsum(2**(x-top) for x in terms))))
    return named



def uniform_reference(p, text):
    """Rational 349 law, evaluated by independent column enumeration."""
    if prefix_tree(text) != p['prefix']: return Fraction(0)
    lengths = p['lengths']; opening = opening_lengths(p)
    forks = {t: c for t,_,c in p['forks']}
    accepted,_ = acceptance_geometry(p)
    cache = {}
    def col(t, excluded):
        k = t, tuple(sorted(excluded))
        if k in cache: return cache[k]
        children = forks.get(t, [])
        assignments = list(itertools.permutations(range(3),len(children))) if children else [()]
        parent = {b:i for i,c in enumerate(children) for b in c}
        total = Fraction(0)
        for base in range(3):
            for assignment in assignments:
                term = Fraction(1)
                for b in range(9):
                    if b in excluded or t >= lengths[b]: continue
                    x = assignment[parent[b]] if b in parent else base
                    y = text[b][t]
                    term *= (int(x == y) if t <= opening[b] else (Fraction(22,25) if x == y else Fraction(3,50)))
                total += term
        cache[k] = total / (3 * len(assignments))
        return cache[k]
    head = Fraction(1)
    for t in range(6):
        if t not in accepted: head *= col(t,set()); continue
        head *= sum((col(t,set(c))/3 for c in accepted[t] if len({text[b][t] for b in c}) == 1),Fraction()) / len(accepted[t])
    result = Fraction(0)
    for m in range(p['motif_min'],p['motif_max']+1):
        starts = [range(opening[b]+1,lengths[b]-m-off+1) for b,off in zip((1,2),p['motif_offsets'])]
        for s1,s2 in itertools.product(*starts):
            cells=[[] for _ in range(m)]; cover=set()
            for b,s,off in zip((1,2),(s1,s2),p['motif_offsets']):
                for at in (s,s+off):
                    for j in range(m): cells[j].append((b,at+j)); cover.add((b,at+j))
            for child in range(3):
                if any(len({text[b][t] for b,t in group if (b,t)!=(child,6)}) != 1 for group in cells): continue
                v = Fraction(1,3**(m+1)*3*len(starts[0])*len(starts[1])*(p['motif_max']-p['motif_min']+1))
                for t in range(6,max(lengths)):
                    excluded={b for b in (1,2) if (b,t) in cover}
                    if t==6: excluded.add(child)
                    v *= col(t,excluded)
                result += v
    return head*result


def synthetic_text(p, seed):
    r=random.Random(seed); op=opening_lengths(p); lengths=p['lengths']
    while True:
        base=[r.randrange(3) for _ in range(max(lengths))]
        text=[base[:n] for n in lengths]
        for t,_,children in p['forks']:
            for child,x in zip(children,r.sample(range(3),len(children))):
                for b in child: text[b][t]=x
        for b in range(9):
            for t in range(op[b]+1,lengths[b]):
                if r.random()<.12:
                    z=r.randrange(2); text[b][t]=z+(z>=text[b][t])
        m=r.randint(p['motif_min'],p['motif_max']); motif=[r.randrange(3) for _ in range(m)]
        for b,off in zip((1,2),p['motif_offsets']):
            s=r.randint(op[b]+1,lengths[b]-m-off)
            for at in (s,s+off): text[b][at:at+m]=motif
        for t,_,children in p['forks']:
            group=r.choice(children); z=r.randrange(3)
            for b in group: text[b][t+1]=z
        if prefix_tree(text)==p['prefix']: return text
