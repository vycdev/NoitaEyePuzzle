"""Rebuild relaxed inputs independently and verify CPU, coverage and arithmetic."""
from collections import Counter
import json
from time import process_time
from replay import OUT, ref, offsets, packet, read, commitment


def audit(w,configs,group):
    a,b = [read('free_'+group+'_'+x) for x in ref.ROUTES]
    label = 'null' if group=='null' else 'eyes'
    ids = read(label+'_inputs')
    flags = {k:v.get('failure') for k,v in ids.items()}
    for rt,v in zip(ref.ROUTES,(a,b)):
        cap = dict(null=20,third=550,
                   second=1740-read('eyes_'+rt)['cpu']-read('free_third_'+rt)['cpu'])[group]
        assert v['cap']==cap
        cost = 0
        for i,r in enumerate(v['records']):
            assert abs((cap-cost)/(len(v['records'])-i)-r['limit'])<1e-5
            assert r['sec']<=r['limit']+.001
            cost += r['sec']
        assert cost==v['cpu'] and cost<=cap
    assert len(a['records'])==len(b['records'])
    records = {r['tag']:(r,s) for r,s in zip(a['records'],b['records'])}
    assert len(records)==len(a['records'])
    levels = {3:['OV','O+','O-'],2:['ZV','Z+']}
    which = {'null':[3,2],'third':[3],'second':[2]}[group]
    summary = {}
    seen = set()
    for tag,why in flags.items():
        name,cell = tag.split('_')
        cid = int(cell)
        if why is not None:
            continue
        B,D,tape = configs[cid]
        B,obs = packet(name,B,w)
        f = 1+2*(cid%2)
        ys = ref.trace(B,obs,f)
        for level in which:
            for rule in levels[level]:
                key = tag+'_'+str(level)+'_'+rule
                r,s = records.pop(key)
                assert r['tag']==s['tag'] and (r['status']==s['status'] or 'CAP' in (r['status'],s['status']))
                ks = []
                for wire in obs:
                    z = wire[f:]
                    k = offsets(z,tape,rule)
                    for g in set(z):
                        # Each t = i+1 where the same card has occurred at
                        # least level times through i starts a free segment.
                        uses = [i+1 for i,c in enumerate(z[:-1]) if c==g]
                        for t in uses[level-1:]:
                            k[t] = 30
                    ks.append(k)
                h = commitment(D,ys,ks)
                assert h==r['sha']==s['sha']
                assert sum(k.count(30) for k in ks)==r['released']==s['released']
                seen.add(h)
                key = str(level)+'_'+rule
                summary.setdefault(key,Counter())[r['status']+'/'+s['status']] += 1
    assert not records
    summary['totals'] = dict(distinct=len(seen),cpu=[x['cpu'] for x in (a,b)],
                             nodes=[sum(r['nodes'] for r in x['records']) for x in (a,b)],
                             releases=sorted({r['released'] for r in a['records']}))
    return summary


def main():
    start = process_time()
    w = ref.wires()
    configs = {i:ref.setup(i) for i in ref.IDS}
    out = {group:audit(w,configs,group) for group in ('null','third','second')}
    for route in ref.ROUTES:
        eyes = sum(read(name+'_'+route)['cpu'] for name in ('eyes','free_third','free_second'))
        comparisons = (sum(read(name+'_'+route)['cpu'] for name in ('practice','null','free_null'))
                       + read('tiny')['cpu'][route]+read('free_tests')[route]
                       + read('joins')['decisions'][route]['cpu'])
        assert eyes<=1740.001 and comparisons<530
        out[route] = dict(eyes=eyes,comparisons=comparisons)
    for group in ('eyes','null'):
        lit = read(group+'_literal')['data']
        for k,r in lit.items():
            if k[-2]=='O':
                assert r==lit[k[:-2]+'A'+k[-1]]
    out['python'] = process_time()-start
    print(out)
    (OUT/'account.json').write_text(json.dumps(out,indent=2)+'\n')


if __name__=='__main__':
    main()
