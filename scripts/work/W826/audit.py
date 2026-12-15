"""Cross-tabulate exactly the saved decisions and check all coverage arithmetic."""
from collections import Counter
import json
from itertools import product
from math import gcd
from model import L, I, OUT, base, save, DEPTHS


def read(stem):
    return json.loads((OUT/(stem+'.json')).read_text())


def aliases():
    out = {}
    for lang in base.LANGS:
        A = len(base.ALPHA[lang])
        choices = []
        for key in L.KEYS:
            alpha = base.keyed(key,lang)
            for group in (key,'AEIOU' if A==27 else 'AEIOUYÅÄÖ'):
                choices.append((alpha,tuple(int(ch in group) for ch in alpha)))
        routes = {(v,u,u*2%A,u*4%A if m>2 else 0,u*8%A if m>3 else 0)
                  for v,u,m in product(range(A),range(1,A),DEPTHS)}
        out[lang]=dict(literal=len(set(choices)),bit_patterns=len({b for a,b in choices}),
                       formulas=len(routes),syntactic=3*A*(A-1))
    return out


def summarize(target):
    which = 'eyes' if target else 'compare'
    tags = ['eyes'] if target else [k+str(i) for k in ('R','H') for i in range(8)]
    def report(name): return read(name+'_'+which)
    def data(name): return report(name)['records']
    costs = {}
    out = dict(cpu=costs)
    packets = {t:read(t) for t in tags}
    alive = {t:[q['id'] for q in r['decisions']] for t,r in packets.items()}
    survivors = sum(map(len,alive.values()))
    split = Counter()
    longest = Counter()
    max_cut = Counter()
    sizes = Counter()
    base_cpu = [0.,0.]
    for tag,q in packets.items():
        assert q['literal']['distinct']==2304 and not q['literal']['complete']
        assert sum(q['literal']['lens'].values())==20736
        longest.update({int(k):n for k,n in q['literal']['lens'].items()})
        assert [x['id'] for x in q['splits']]==list(range(48))
        assert alive[tag]==[x['id'] for x in q['splits'] if x['status']=='pass']
        for x in q['splits']:
            split[str(x['fail']+L.CELLS[x['id']][-1]) if x['status']=='split' else x['status']] += 1
        for side,route in enumerate(('Back','Forward')):
            base_cpu[side] += q['common_cpu']
            for x in q['decisions']:
                A = len(base.ALPHA[L.CELLS[x['id']][2]])
                n = A*(A-1)
                r = x[route]
                base_cpu[side] += r['cpu']
                assert len(r['rows'])==3
                for m,entry in zip(DEPTHS,r['rows']):
                    assert m==entry['m'] and not entry['cap'] and entry['splits']==0
                    assert entry['counts'].get('no')==n
                    assert sum(entry['first_cut'].values())==n
                    if side:
                        assert entry['counts']['panel0']==n
                        max_cut[m] = max(max_cut[m],max(map(int,entry['first_cut'])))
                        sizes['groups'] += n
                        sizes['resets'] += n*(A+1)
                        sizes['first_legal'] += n*r['starts']
    costs['main'] = base_cpu
    out.update(survivors=survivors,split=dict(split),lengths=dict(longest),last_by_m=dict(max_cut),
               sizes=dict(sizes),per_packet={t:len(ids) for t,ids in alive.items()})
    for name in ('free','strict','forced','lookup','weight','long','joint','recent'):
        x = report(name)
        costs[name]=[x['driver']+s for s in x['cpu']]
    w = read('width_eyes' if target else 'width_R0')
    wc = list(q for v in w['records'].values() for q in v['cells'])
    assert len(wc)==survivors and not any(sum(q['viable']) for q in wc)
    costs['width']=[w['cpu'][s]+sum(x['common'] for x in w['records'].values())
                    for s in ('unbounded','forward')]
    out['width'] = dict(checks=sum(q['checks'] for q in wc),max_t=max(max(q['max_t']) for q in wc))
    subset = read('subset')
    costs['subset']=[0,sum(subset[tag]['cpu'] for tag in tags)]
    out['certificates'] = dict(Counter(str((subset[t]['n'],subset[t]['end'],subset[t]['all_end'])) for t in tags))
    lin = data('weight')
    table = data('lookup')
    wide = [read('pair_'+which+str(i)) for i in (0,1)]
    costs['pairs'] = [x['cpu']+x['driver'] for x in wide]
    paired = Counter()
    branches = [0,0]
    three = [0,0]
    for t in tags:
        for obj in [lin,table,*[x['records'] for x in wide]]:
            assert [q['id'] for q in obj[t]]==alive[t]
        for x in lin[t]: assert x['remaining']==[0]*9
        for x in table[t]:
            for i,phase in enumerate(x['checks']):
                assert len(phase)==1 and phase[0][0]==0
                three[i]+=phase[0][1]
        for x,y in zip(*[d['records'][t] for d in wide]):
            verdicts = []
            for i,row in enumerate((x,y)):
                phase = row['checks']
                assert len(phase)==1 and phase[0][0] in (0,-1)
                assert phase[0][1]<=2000000
                branches[i]+=phase[0][1]
                verdicts.append(phase[0][0])
            paired[str(tuple(verdicts))]+=1
    out.update(linear=sum(x['total'] for v in lin.values() for x in v),three=three,
               four=branches,pair_status=dict(paired))
    primary,strict,forced,long,joint,recent = map(data,('free','strict','forced','long','joint','recent'))
    summary = Counter()
    for t in tags:
        assert [q['id'] for q in primary[t]]==alive[t]
        ids = [q['id'] for q in primary[t] if 'cases' in q]
        for r in (forced,long,joint): assert [x['id'] for x in r[t]]==ids
        before = {q['id']:q for q in primary[t] if 'cases' in q}
        summary['unique']+=len(ids)
        summary['aliases']+=len(alive[t])-len(ids)
        def keyed(r):
            return {(c['id'],m,u):(a,b) for c in r[t] for m,u,a,b in c.get('cases',[])}
        saved,pinned,perm,big = map(keyed,(primary,strict,forced,long))
        assert set(pinned)=={k for k,(a,b) in saved.items() if a[0]==b[0]==1}
        assert set(perm)=={k for k,(a,b) in saved.items() if not a[0]==b[0]==0}
        for c in ids:
            A = len(base.ALPHA[L.CELLS[c][2]])
            for side in (0,1):
                for family in ((saved,pinned),(perm,),(big,)):
                    assert sum(rows[side][1] for vals in family for k,rows in vals.items() if k[0]==c)<=2000000
            assert all((c,m,u) in big for m in (0,5) for u in range(1,A//2+1))
            for m,u in product(DEPTHS,range(1,A//2+1)):
                k = c,m,u
                a,b = saved[k]
                if a[0]==b[0]==0:
                    summary['upper_no'+str(m)]+=1
                elif a[0]==b[0]==1:
                    summary['upper_yes'+str(m)]+=1
                    x,y = pinned[k]
                    status = 'yes' if x[0]==y[0]==1 else 'no' if x[0]==y[0]==0 else 'unknown'
                    summary['strict_'+status+str(m)] += 1
                else:
                    summary['upper_unknown'+str(m)]+=1
                if k in perm:
                    x,y = perm[k]
                    assert x[0]==y[0]==0
                    summary['permanent_reject'+str(m)]+=1
        for (c,m,u),(a,b) in big.items():
            summary['long_'+('no' if a[0]==b[0]==0 else 'unknown')+str(m)]+=1
        for item in joint[t]:
            pair = item['checks']
            n = min(x[0] for x in pair)
            assert all(x[1]==0 and x[2]<=2000000 for x in pair)
            summary['joint_total']+=item['total']
            summary['joint_proved']+=n
            summary['joint_complete']+=n==item['total']
        assert [q['id'] for q in recent[t]]==alive[t]
        for item in recent[t]:
            for u,(simple,extra) in enumerate(item['first'],1):
                summary['residue_total']+=1
                summary['basic']+=simple<item['end']
                summary['six']+=extra<item['end']
                if not target: continue
                cid=item['id']
                rep=next(q.get('alias',cid) for q in primary[t] if q['id']==cid)
                a,b=big[rep,0,min(u,30-u)]
                assert a[0]==b[0]==0
                # c1 has two common initial bits, c3 has no earlier body.
                minwidth=25+max(a[5],b[5])-3
                summary['maxmin']=max(summary['maxmin'],minwidth)
                if extra==item['end']:
                    summary['unresolved']+=max(0,minwidth-6)
    out['clock']=dict(summary)
    out['total_cpu']=[sum(entry[i] for entry in costs.values()) for i in (0,1)]
    assert max(out['total_cpu'])<(1500 if target else 600)
    return out


if __name__=='__main__':
    out = dict(eyes=summarize(True),comparisons=summarize(False),aliases=aliases())
    print(json.dumps(out,indent=1))
    save('audit',out)
