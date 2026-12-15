"""Exact decisions on supplied letters. All card arguments are positions in B."""
from bisect import bisect_left
from inputs806 import I, W


def fill(sizes, marked, owners):
    """Match the missing places to free slots by earliest right endpoint.

    Every fixed card except possibly the retained card has an exact ordinal.
    owners includes that card. Subtract it in the gap where it actually lies.
    """
    n = sum(sizes)
    fixed = [[] for _ in sizes]
    for v,x in owners.items():
        fixed[x].append(v)
    work = []
    spare = [v for v in range(n) if v not in owners]
    for x,vs in enumerate(fixed):
        low, rank, reserved = -1, -1, 0
        for v in sorted(vs)+[n]:
            if v < n and v not in marked:
                reserved += 1
                continue
            j = sizes[x] if v == n else marked[v]
            count = j-rank-1-reserved
            if count < 0:
                return None, 'order'
            if count > v-low-1-reserved:
                return None, 'width'
            if count:
                work.extend([(v,low+1,x)] * count)
            low,rank,reserved = v,j,0
    assert len(work) == len(spare)
    answer = owners.copy()
    for right,left,x in sorted(work):
        i = bisect_left(spare,left)
        if i >= len(spare) or spare[i] >= right:
            return None,'matching'
        answer[spare.pop(i)] = x
    return bytes(answer[v] for v in range(n)), 'ok'


def primary(sizes, events, g, seed, mode, retained=None):
    """Return one completed owner vector or a reason. No vector is written to disk."""
    owners, used = {}, [0]*len(sizes)
    if retained is not None:  # Optional for the retained-owner checks.
        assert g>=0
        owners[g] = retained
        used[retained] = 1
    for cards,text in events:
        prev = g
        assert len(cards) == len(text) and cards
        for t,(v,x) in enumerate(zip(cards,text)):
            if v == prev:
                return None, 'barred'
            if v not in owners:
                owners[v] = x
                used[x] += 1
                if used[x] > sizes[x]:
                    return None,'capacity'
            elif owners[v] != x:
                return None,'owner'
            prev = v
    if mode == 'free':
        it = iter(x for x,m in enumerate(sizes) for _ in range(m-used[x]))
        return bytes(owners[v] if v in owners else next(it) for v in range(sum(sizes))), 'ok'

    # If g is unseen, only equality with a first letter matters to the draws.
    # Check every remaining owner at completion, reusing that draw trace.
    unknown = g >= 0 and g not in owners
    if unknown:
        starts = {s[0] for _,s in events}
        spare = [x for x,m in enumerate(sizes) if used[x] < m]
        branches = [[x] for x in spare if x in starts]
        outside = [x for x in spare if x not in starts]
        if outside:
            branches.append(outside)
    else:
        branches = [[owners.get(g,-1)]]
    why = 'capacity'
    for possible in branches:
        marked = {}
        fail = False
        for cards,text in events:
            s,prev,y = seed,g,possible[0]
            for v,x in zip(cards,text):
                same = x == y
                k = sizes[x] - same
                if k == 0:
                    fail,why = True,'empty'
                    break
                q = 0
                if k > 1 or mode == 'always':
                    s,q = W.draw_round(s,k)
                j = q + (same and prev < v)
                if marked.setdefault(v,j) != j:
                    fail,why = True,'ordinal'
                    break
                prev,y = v,x
            if fail:
                break
        if not fail:
            for a in possible:
                if unknown:
                    owners[g] = a
                answer,why = fill(sizes, marked, owners)
                if answer is not None:
                    return answer,why
    return None, why


def arrange(lists, forced):
    """Independent construction. Each list runs from high to low.

    One vertex per vacant list entry, edges to all physical slots between
    its two neighbours. Fix the retained card if not yet placed. Alternating
    paths supply a full matching. Re-sort each gap after matching.
    """
    n = sum(map(len,lists))
    free = set(range(n)).difference(forced)
    tasks = []
    for x,row in enumerate(lists):
        anchors = [slot for slot in row if slot is not None]
        if len(anchors) != len(set(anchors)) or anchors != sorted(anchors,reverse=True):
            return None
        if any(forced[v] != x for v in anchors):
            return None
        extra = {v for v in forced if forced[v] == x}.difference(anchors)
        upper, holes = n, 0
        for lo in row+[-1]:
            if lo is None:
                holes += 1
                continue
            need = holes - sum(lo < w < upper for w in extra)
            if need < 0:
                return None
            if need:
                domain = [i for i in range(upper-1,lo,-1) if i in free]
                if need > len(domain):
                    return None
                tasks.extend([(x,domain)] * need)
            upper,holes = lo,0
    assert len(tasks) == len(free)
    matched = {}

    def move(task,visited):
        for v in tasks[task][1]:
            if v in visited:
                continue
            visited.add(v)
            if v not in matched or move(matched[v],visited):
                matched[v] = task
                return True
        return False

    for j in sorted(range(len(tasks)),key=lambda i:len(tasks[i][1])):
        if not move(j,set()):
            return None
    own = dict(forced)
    for v,j in matched.items():
        own[v] = tasks[j][0]
    return bytes(own[i] for i in range(n))


def second(sizes,events,g,seed,mode,retained=None):
    """Build ordered lists independently. Delete the actual preceding list
    index at each repeated letter. At reset count from the upper end of B.
    """
    n = sum(sizes)
    forced = {}
    seen = [set() for _ in sizes]
    for wire,letters in reversed(events):
        if wire[0] == g or any(a == b for a,b in zip(wire,wire[1:])):
            return None
        for v,x in zip(wire,letters):
            seen[x].add(v)
            forced[v] = x
    if any(len(part) > m for part,m in zip(seen,sizes)) or sum(map(len,seen)) > len(forced):
        return None
    if mode == 'free':
        spares = [x for x,m in enumerate(sizes) for _ in range(m-len(seen[x]))]
        return bytes(forced[i] if i in forced else spares.pop() for i in range(n))
    if g < 0:
        choices = [-1]
    elif g in forced:
        choices = [forced[g]]
    else:
        choices = [x for x in range(len(sizes)) if len(seen[x]) < sizes[x]]
    for a in choices:
        if retained is not None and a != retained:
            continue
        if g >= 0:
            forced[g] = a
        lists = [[None]*m for m in sizes]
        ok = True
        for wire,letters in reversed(events):
            state = seed
            for i,v in enumerate(wire):
                x = letters[i]
                row = lists[x]
                indices = list(range(sizes[x]-1,-1,-1))
                if i and x == letters[i-1]:
                    indices.remove(row.index(wire[i-1]))
                if not i and x == a:
                    # g has no recorded index yet. For this one event, place
                    # the deletion at the extreme on the correct side of v.
                    indices.pop(-1 if g > v else 0)
                if not indices:
                    ok = False
                    break
                if mode == 'always' or len(indices) != 1:
                    state = I.step(state)
                j = indices[I.draw(len(indices),state)]
                if row[j] not in (v,None) or (v in row and row[j] != v):
                    ok = False
                    break
                row[j] = v
            if not ok:
                break
        if ok:
            result = arrange(lists,forced)
            if result is not None:
                return result
    return None


def replay(book,sizes,events,g,seed,mode):
    groups = [[i for i,y in enumerate(book) if y == x] for x in range(len(sizes))]
    assert tuple(map(len,groups)) == tuple(sizes)
    for cards,text in events:
        state,prev = seed,g
        for v,x in zip(cards,text):
            pool = groups[x].copy()
            if prev in pool:
                pool.remove(prev)
            assert pool and v in pool
            if mode != 'free':
                if mode == 'always' or len(pool)>1:
                    state = state*16807 % 2147483647
                rank,rem = divmod(state*(len(pool)-1),2147483647)
                assert pool[rank + (2*rem>2147483647)] == v
            prev = v


def decide(sizes, events, g, seed, mode, route):
    if route == 0:
        book,reason = primary(sizes,events,g,seed,mode)
    else:
        book = second(sizes,events,g,seed,mode)
        reason = 'ok' if book is not None else 'rejected'
    if book is not None:
        replay(book,sizes,events,g,seed,mode)
    return reason
