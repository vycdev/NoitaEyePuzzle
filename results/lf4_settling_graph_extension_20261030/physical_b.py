"""Independent face->site engine and inverse reader; no engine-A import."""
from itertools import product
import time
import json


def key(n, a, mode="LF4", guard=True):
    # Independently form each complete pull permutation by cancelling one S pair.
    bank_swap = {j: j+a for j in range(a)} | {j+a: j for j in range(a)}
    actions = []
    for letter in range(a):
        excluded = (letter+1) % a
        actions.append([i if i in (excluded, excluded+a) else bank_swap.get(i, i)
                        for i in range(n)])
    return {"N": n, "A": a, "U": actions, "mode": mode, "guard": guard}


def from_deck(state):
    d, h, last = state
    locations = [0]*len(d)
    for site, face in enumerate(d):
        locations[face] = site
    return (tuple(locations), tuple(h), last)


def to_deck(state):
    loc, history, last = state
    d = [0]*len(loc)
    for face, site in enumerate(loc):
        d[site] = face
    return (tuple(d), tuple(history), last)


def reset(k):
    return (tuple(range(k["N"])), (), -1)


def tick(k, state, letter):
    loc, history, last = state
    readers, spare = k["A"], k["A"]
    blocked = loc[last] if last != -1 else -1
    reader = letter if k["mode"] == "K0" else (sum(history)-letter) % readers
    target = reader
    if k["guard"] and 0 <= blocked < readers:
        if target == blocked:
            target = spare
        elif target == spare:
            target = blocked
    face = loc.index(target)
    inv_action = [0]*k["N"]
    for new_site, old_site in enumerate(k["U"][letter]):
        inv_action[old_site] = new_site
    next_loc = tuple(inv_action[old_site] for old_site in loc)
    next_history = tuple(list(history)[-2:]+[letter])
    return (next_loc, next_history, face), face


def decode(k, state, face):
    loc, history, last = state
    site = loc[face]
    block = loc[last] if last >= 0 else -1
    if k["guard"] and 0 <= block < k["A"]:
        if site == k["A"]:
            site = block
        elif site == block:
            site = k["A"]
    if not 0 <= site < k["A"]:
        raise ValueError("face outside temporary bank")
    return site if k["mode"] == "K0" else (sum(history)-site) % k["A"]


def undo_locations(k, next_loc, letter):
    return tuple(k["U"][letter][site] for site in next_loc)


def prefix(k, word):
    s = reset(k)
    for letter in word:
        s, _ = tick(k, s, letter)
    return s


def roots(k):
    words = list(product(range(k["A"]), repeat=2))
    return [(u, v, (to_deck(prefix(k, u)), to_deck(prefix(k, v))))
            for u in words for v in words]


def compatible(pair):
    (d, h, p), (e, j, q) = pair
    if tuple(h) != tuple(j):
        return False
    if p == -1 or q == -1:
        return p == q
    return d.index(p) == e.index(q)


def construct(k, limit=None, max_states=1000000, max_seconds=5400,
              max_bytes=1073741824, root_rows=None):
    """Separate BFS: hash face-location states, emit complete deck serialization."""
    start = time.monotonic()
    descriptors = roots(k) if root_rows is None else root_rows
    pool, lookup, parents, root_ids = [], {}, [], []
    edges = []
    def put(loc_pair, parent):
        if loc_pair not in lookup:
            lookup[loc_pair] = len(pool)
            pool.append(loc_pair)
            parents.append(parent)
            edges.append([])
        return lookup[loc_pair]
    for left,right,pair in descriptors:
        i = put(tuple(from_deck(s) for s in pair),[-1,-1])
        root_ids.append(dict(left=list(left),right=list(right),node=i))
    cursor, reason = 0, None
    while cursor < len(pool):
        if limit is not None and cursor >= limit:
            reason = "pilot_expansion_limit"
            break
        if time.monotonic()-start >= max_seconds:
            reason = "construction_seconds"
            break
        pending = []
        for letter in range(k["A"]):
            left,x = tick(k,pool[cursor][0],letter)
            right,y = tick(k,pool[cursor][1],letter)
            pending.append((letter,(left,right),x,y))
        extra = len({p for _,p,_,_ in pending if p not in lookup})
        if len(pool)+extra > max_states:
            reason = "state_cap"
            break
        if (len(pool)+extra)*2048 > max_bytes:
            reason = "storage_cap"
            break
        for letter,pair,x,y in pending:
            edges[cursor].append([letter,put(pair,[cursor,letter]),x,y])
        cursor += 1
    nodes = []
    for i,pair in enumerate(pool):
        decks = tuple(to_deck(s) for s in pair)
        nodes.append(dict(state=decks,C=compatible(decks),edges=edges[i]))
    result = dict(format="step415.literal.v1",key=k,roots=root_ids,nodes=nodes,
                  parents=parents,expanded=cursor,complete=cursor==len(pool),
                  stop=None if cursor==len(pool) else reason)
    if len(json.dumps(result).encode()) > max_bytes:
        raise RuntimeError("FAILED_CONTROL: location BFS storage estimator")
    return result
