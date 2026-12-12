"""Different rooted word allowed at each reset."""
import sys
from fold import folded
from screen import MENU, OUT, demands, eyes, it, json, piles, solve, time, verify


def primitive(w):
    return not any(w==w[:i]*(len(w)//i) for i in range(1,len(w)))


WORDS = [''.join(v) for n in range(1,5) for v in it.product('FB',repeat=n) if primitive(v)]
pop = getattr(int,'bit_count',lambda x:bin(x).count('1'))


def options(packet,words,method):
    choices = []
    for row in packet:
        panel = []
        for w in words:
            ds = method([row],w)
            mask = sum(1<<j for j in {lo for lo,hi,p,t,a in ds if a>=0})
            first = [(lo,hi) for lo,hi,p,t,a in ds if a<0]
            # Keep all inclusion-minimal intervals.
            minimal = [iv for iv in sorted(set(first))
                       if not any(iv!=(x,y) and iv[0]<=x and y<=iv[1] for x,y in first)]
            panel.append((mask,minimal,w))
        choices.append(panel)
    return choices


def cost(mask,intervals):
    for lo,hi in sorted(intervals,key=lambda r:r[1]):
        if not (mask>>lo)&((2<<(hi-lo))-1):
            mask |= 1<<hi
    return pop(mask)


def optimize(opts,complete):
    best = 84
    winner = None
    nodes = [0]*(len(opts)+1)
    order = sorted(range(len(opts)),key=lambda i:-min(pop(x[0]) for x in opts[i]))

    def visit(path,mask,ivs):
        nonlocal best,winner
        nodes[len(path)] += 1
        score = cost(mask,ivs) if complete else pop(mask)
        if score>=best:
            return
        if len(path)==len(opts):
            best,winner = score,[path[order.index(i)] for i in range(len(opts))]
            return
        moves = []
        for m,iv,w in opts[order[len(path)]]:
            if not path and w[0]=='B':
                continue
            c = pop(mask|m)
            if c<best:
                moves.append((c,w,mask|m,iv))
        for c,w,m,iv in sorted(moves):
            if c>=best:
                break
            visit(path+[w],m,ivs+iv)
    visit([],0,[])
    return best,winner,nodes


def refute(opts,bound,complete):
    # Dynamic choice of the panel with fewest feasible words. No reflection pruning.
    visited = 0

    def search(remaining,sites,intervals):
        nonlocal visited
        visited += 1
        if complete:
            left = 83
            extra = 0
            for lo,hi in sorted(intervals,reverse=True):
                if hi<left and sites.isdisjoint(range(lo,hi+1)):
                    left = lo
                    extra += 1
            if len(sites)+extra>bound:
                return False
        if not remaining:
            return True
        options = []
        for i in remaining:
            legal = [(sites|s,iv) for s,iv in panels[i] if len(sites|s)<=bound]
            if not legal:
                return False
            options.append((len(legal),-i,legal))
        _,neg_i,moves = min(options)
        return any(search(remaining-{-neg_i},s,intervals+iv) for s,iv in moves)

    panels = [[({i for i in range(83) if m>>i&1},iv) for m,iv,w in p] for p in opts]
    assert not search(set(range(len(opts))),set(),[])
    return visited


def oriented_piles(packet,w):
    out = []
    for a,b,i,t,j in piles(packet,w):
        sites = [r for r in range(42) if a<=r<=b or a<=82-r<=b]
        assert sites==list(range(min(sites),max(sites)+1))
        out.append((min(sites),max(sites),i,t,j))
    return out


def run(packet,words,mirror):
    method = (lambda x,w:folded(demands(x,w),83)) if mirror else demands
    check = oriented_piles if mirror else piles
    opts = options(packet,words,method)
    replay = options(packet,words,check)
    assert opts==replay
    out = dict(words=words,menu=len(words)**len(packet),
               panels=[[min(pop(m) for m,iv,w in panel),min(cost(m,iv) for m,iv,w in panel)]
                       for panel in opts])
    for key in ('returns','complete'):
        full = key=='complete'
        small = opts[:3]
        brute = min(cost(a|b|c,i+j+k if full else [])
                    for (a,i,_),(b,j,_),(c,k,_) in it.product(*small))
        assert brute==optimize(small,full)[0]
        best,winner,nodes = optimize(opts,full)
        print(len(words),key,best,winner,nodes,flush=True)
        checks = refute(replay,best-1,full)
        ds = [(lo,hi,p,t,a) for p,(row,w) in enumerate(zip(packet,winner))
              for lo,hi,_,t,a in check([row],w) if full or a>=0]
        sol = solve(ds)
        verify(ds,sol)
        assert sol['complete']==best
        out[key]=dict(best=best,words=winner,nodes=nodes,refutation_nodes=checks,
                      brute_three=brute,certificate=sol)
    print(out['panels'],flush=True)
    return out


if __name__=='__main__':
    start = time.perf_counter()
    x = eyes()
    mirror = "--fold" in sys.argv
    result = [run(x,w,mirror) for w in (MENU,WORDS)]
    (OUT/('private_folded.json' if mirror else 'private.json')).write_text(json.dumps(dict(seconds=time.perf_counter()-start,data=result))+'\n')
