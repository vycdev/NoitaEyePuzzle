"""Fresh synthetic pairs only. Counterfactual draw policy with the book held fixed."""
from collections import Counter
import time
from inputs806 import I, L, STAGES, source, save, rng
from practice import emit, check
from ordered import primary, second, replay
from screen import group_data, index_filter, run_cell


def flip(sizes,events,g,seed,book):
    """Can any other feasible retained owner change the initial pause mask?"""
    if g<0:
        return False

    def mask(x):
        return tuple(sizes[t[0]]-(t[0]==x)==1 for _,t in events)
    original = mask(book[g])
    for y in range(len(sizes)):
        if mask(y) == original:
            continue
        a,_ = primary(sizes,events,g,seed,'pause',y)
        b = second(sizes,events,g,seed,'pause',y)
        assert (a is None) == (b is None)
        if a is not None:
            for answer in (a,b):
                assert answer[g]==y
                replay(answer,sizes,events,g,seed,'pause')
            return True
    return False


def dictionary(wires,texts,sizes,seed,g,law,groups):
    filtered = {}
    for pair in STAGES:
        for i,k in enumerate(pair):
            filtered[i,k],_ = index_filter(wires[i][:k],groups[k],sizes,0)
            assert filtered[i,k]==index_filter(wires[i][:k],groups[k],sizes,1)[0]
    rows = {}
    for test in ('pause','always'):
        stats,trace = run_cell(wires,g,seed,sizes,groups,filtered,test,0,join_always=True)
        assert run_cell(wires,g,seed,sizes,groups,filtered,test,1,join_always=True)[1] == trace
        features = []
        for pair,(sides,both) in zip(STAGES,trace):
            a,b = [t[:k] for t,k in zip(texts,pair)]
            if test==law:
                assert both[a,b] == groups[pair[0]][a]*groups[pair[1]][b]
            features.append([len(both),sum(both.values()),int((a,b) in both)])
        rows[test]=features
    return rows


def main():
    before,wall = time.process_time(),time.monotonic()
    data,starts,sizes,_ = source()
    groups = group_data(data,starts,0)
    reports = []
    coverage = []
    modes = ('pause','always')
    all_stats = [Counter() for _ in STAGES]
    for d,(B,s) in I.starts().items():
        for f in (1,3):
            r = rng('power/'+d+'/'+str(f))
            base = [x for x,m in enumerate(sizes) for _ in range(m)]
            g = -1 if f==1 else B.index(5)
            rejected = Counter()
            stats = [Counter() for _ in STAGES]
            i=0
            while i<512:
                texts = [data[j:j+64] for j in (r.choice(starts),r.choice(starts))]
                r.shuffle(base)
                book=bytes(base)
                wires = {law:tuple(emit(book,t,g,s,law) for t in texts) for law in modes}
                if None in wires['pause']:
                    assert None in wires['always']
                    cause = 'initial' if g>=0 and any(t[0]==book[g] and sizes[t[0]]==1 for t in texts) else 'double'
                    rejected[cause]+=1
                    continue
                groups_B = [[j for j,y in enumerate(book) if y==x] for x in range(30)]
                raw = L.encode_pause(B,groups_B,texts,s,'c'+str(f),[B[74],B[80]])
                assert [z[f:] for z in raw]==[[B[v] for v in w] for w in wires['pause']]
                if i<2:
                    for m in modes:
                        row = dictionary(wires[m],texts,sizes,s,g,m,groups)
                        coverage.append([d,f,i,m,row])
                for lengths,c in zip(STAGES,stats):
                    c['pairs']+=1
                    cut = {m:[(w[:n],t[:n]) for w,t,n in zip(wires[m],texts,lengths)] for m in modes}
                    eq = cut['pause']==cut['always']
                    c['identical']+=eq
                    q = Counter()
                    for _,txt in cut['pause']:
                        emit(book,txt,g,s,'pause',q)
                    c['singleton'] += q['single']
                    c['two'] += q['double_pause']
                    c['pairs_with_singleton'] += bool(q['single'])
                    c['pairs_with_two'] += bool(q['double_pause'])
                    c['no_pauses'] += not (q['single']+q['double_pause'])
                    c['initial_two_pause'] += g>=0 and any(sizes[t[0]]==2 and t[0]==book[g] for t in texts)
                    for m in modes:
                        opposite = 'always' if m=='pause' else 'pause'
                        assert check(sizes,cut[m],g,s,m,True)=='ok'
                        other = check(sizes,cut[m],g,s,opposite)=='ok'
                        assert not eq or other
                        c[m+'_also_fits_other'] += other
                        c[m+'_reassignment'] += other and not eq
                    c['changed_initial_pause_possible'] += flip(sizes,cut['pause'],g,s,book)
                i+=1
                if time.process_time()-before>1490:
                    raise TimeoutError('CPU')
            reports.append(dict(deck=d,frame=f,reject=rejected,stats=stats))
            for total,local in zip(all_stats,stats):
                total.update(local)
            print(d,f,rejected,stats[0],round(time.process_time()-before,3),flush=True)
    save('power.json',dict(cells=reports,stages=all_stats,coverage=coverage,
                           cpu=time.process_time()-before,wall=time.monotonic()-wall))


if __name__ == '__main__':
    main()
