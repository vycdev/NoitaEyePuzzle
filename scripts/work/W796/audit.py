"""Audit compact outputs. Run after all subtests, from repository root with -B."""
import bisect
import csv
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import statistics
import sys
import time
import core as c

OUT = c.OUT


def obj(name):
    return json.loads((OUT/(name+'.json')).read_text())


def data(name):
    with (OUT/(name+'.tsv')).open() as f:
        return list(csv.DictReader(f,delimiter='\t'))


def delays():
    # Rebuild all supplied moves by the W721 scalar identity shuffler.
    offsets = {9+i:1 for i in range(65536)}
    for t in (82,83):
        for i in range(65536):
            offsets[t+i]=offsets.get(t+i,0)|2
    assert len(offsets)==65610
    assert sum((m&1)+(m>>1) for m in offsets.values())==131073
    aliases = set()
    for t in sorted(offsets):
        state = c.m.START*pow(c.m.M,t,c.m.P)%c.m.P
        S,_ = c.m.scalar.shuffle(82,state)
        inv = c.m.H.inv(S)
        assert S!=inv
        aliases.add(bytes(min(S,inv)))
    assert len(aliases)==65610
    # Across deck choices a non-involution would need the same sign map
    # up to complement. This also checks the two within-deck partitions.
    masks = set()
    for B in c.BASE:
        for part in (B[::2],B[:41]):
            masks.add(frozenset(part))
            masks.add(frozenset(set(B)-set(part)))
    assert len(masks)==8


def wider(name):
    o = obj(name)
    if name=='delay':
        r = o['results']
        n = o['samples']
        assert len(r)==17 and n in (199,499,999,1999)
        assert o['scans']==17+sum(len(a['draws']) for t in r.values() for a in t['arms'])
        assert all(t['real'][6]==65610 for t in r.values())
    else:
        n = 999
        r = o
    control_hits = []
    draws = 0
    target = Fraction(*r['eyes']['real'][:2])
    for tag,x in r.items():
        obs = Fraction(*x['real'][:2])
        flags = []
        for j,arm in enumerate(x['arms']):
            full = n if tag=='eyes' else 199 if name=='delay' else 999
            hist = sorted(Fraction(*v[:2]) for v in arm['draws'])
            draws += len(hist)
            ge = len(hist)-bisect.bisect_left(hist,obs)
            assert ge==arm['ge']
            assert len(hist)==full or (tag!='eyes' and ge*100>=full+1)
            flags.append((ge+1)*100<=full+1)
            if tag=='eyes':
                print(name,j,'max',float(obs),'ge',ge,'ties',hist.count(obs),'median',float(statistics.median(hist)),
                      'cut',float(hist[full-(full+1)//100]),'tail',(1+ge)/(full+1))
        if all(flags):
            control_hits.append(tag)
    actual = draws + (51 if name=='affine' else 17)
    info = dict(complete_menus=actual,cells=actual*(40836 if name=='affine' else 1048584),
                flags=control_hits,over_floor=sum(t['real'][3] for t in r.values()) if name=='delay' else None)
    print(info)
    tab = data(name+'_plants')
    for lang,q in c.STRATA:
        sub = [v for v in tab if v['lang']==lang and int(v['q'])==q]
        vals = [Fraction(int(v['num']),int(v['den'])) for v in sub]
        assert len(vals)==999
        assert all(v>Fraction(1,50) for v in vals)
        print(name,lang,q,'lower rank',1+sum(v<=target for v in vals),'min',float(min(vals)))
    return info


def conditional():
    laws = obj('conditional')['rows']
    assert len(laws)==96
    target = max(obj('eyes')['scaled'][:24])
    assert all(r[6]>target and sorted(r[-1])==r[-1] and r[7]==r[-1][-1] for r in laws)
    assert sum(r[5] for r in laws)==201 and sum(r[4] for r in laws)==1877
    z = [int(x['num'])*50918*56134//int(x['den']) for x in data('power')+data('batch')
         if x['tag'][0]!='T']
    assert len(z)==516 and max(z)<min(r[7] for r in laws)


def gap_checks():
    r = obj('return_summary')
    assert sum(r['hist'][::2])-sum(r['hist'][1::2])==r['stat']==7
    assert len(r['groups'])==43
    laws = obj('returns')['laws']
    assert len(laws)==432
    for report,t in zip(data('return_laws'),laws):
        l,q,j,f,d,ref,valid=t
        assert sum(v for x,v in ref)==4999 and sum(v for x,v in valid)==500
        assert int(report['rank'])==1+sum(v for x,v in ref if x<=r['stat'])
        cut = int(report['cut'])
        assert sum(v for x,v in ref if x<cut)<50<=sum(v for x,v in ref if x<=cut)
    raw = obj('spread')['laws']
    s = obj('spread_summary')
    assert len(raw)==32 and len(s['rows'])==4
    for k,worst,low,hi,a,b,u,v in s['rows']:
        group = [r for r in raw if r[2]==k]
        assert max(sum(n for x,n in g[4] if x<=s['stat'])+1 for g in group)==worst
        assert u==sum(n for g in group for x,n in g[5] if x<low)
        assert v==sum(n for g in group for x,n in g[6] if x<low)


def bounds():
    tab = data('bounds')
    assert len(tab)==816
    proof = obj('proof')
    stats = {}
    packets = {tag:(rows,bases) for tag,rows,bases in c.batch()}
    packets['eyes']=(c.W.EYES,c.BASE)
    for x in tab:
        tag = x['tag']
        rows,bases = packets[tag]
        j,d,f = c.CELLS[c.LABELS.index(x['cell'])]
        loc = {bases[j!=0].index(r[f]) for r in rows}
        assert (x['endpoints']=='reset')==any(c.MOVES[j][p] in loc for p in loc)
        if tag=='eyes':
            p = proof[x['cell']]
            if x['events']=='48':
                assert len(p['disjoint'])==int(x['endpoints'])
            else:
                assert p['height'][0]==int(x['free_S'])
    for h in ('48','full'):
        group = [r for r in tab if r['events']==h and r['tag']=='eyes']
        stats[h] = {k:min(int(r[k]) for r in group) for k in ('endpoints','free_S')}
    return stats


def mean():
    o = obj('average')
    den,counts = o['den'],o['nums']
    v = [max(counts[j]*den[1],counts[j+1]*den[0]) for j in range(0,12,3)],counts[2::3]
    for i,arm in enumerate(o['nulls']):
        for j,hist in enumerate(arm):
            assert len(hist)==1999
            assert [1+sum(q>=x for q in hist) for x in v[j]]==o['ranks'][i][j]
    records = data('average')
    assert len(records)==1316
    for r in records:
        pass_arms = [{label for label in o['labels'] if all(int(r[a+'.'+key+'.'+label])<=2 for a in 'HL')}
                     for key in ('full','late')]
        assert (int(r['hit_full']),int(r['hit_late']),int(r['hit_both']))==tuple(
            int(bool(v)) for v in pass_arms+[set.intersection(*pass_arms)])
    print('mean retries',sum(int(r['retries']) for r in records[:1300]))


def paired_and_mixture():
    orig = data('power')[:800]
    paired = data('paired')
    assert len(paired)==1600
    expected = []
    for arm,tab in enumerate((orig,paired[::2],paired[1::2])):
        assert [x['tag'] for x in tab]==[x['tag'] for x in orig]
        for r,v in zip(tab,orig):
            assert r['active']==v['active']
            if arm:
                j,d,f=c.CELLS[int(v['given'])]
                assert c.CELLS[int(r['generated'])]==(j,3+arm,f)
            gap=int(r['num'])*int(r['fixed_den'])-int(r['fixed_num'])*int(r['den'])
            assert (gap>0 if arm==0 else gap<0)
        expected.append([sum(int(r[key]) for r in tab) for key in ('hit','fixed_hit')])
    assert expected==[[800,275],[315,800],[302,800]]
    controls = data('average')[800:]
    fields = obj('average')['labels']
    raw = data('mixture')
    assert len(controls)==516 and len(raw)==64
    for row in obj('mixture')['summary']:
        k = row[0]
        part = [r for r in raw if int(r['k'])==k]
        assert len(part)==16
        ranks = [max(int(r[h+'_rank']) for r in part) for h in ('full','late')]
        own = [sum(int(r[h+'_reject']) for r in part) for h in ('full','late')]
        cut = min(Fraction(int(r['full_cut']),417695 if r['frame']=='1' else 415862) for r in part)
        late = min(int(r['late_cut']) for r in part)
        passed = [all(int(x[g+'.late'])<late and
                      Fraction(int(x[g+'.c1']),417695)<cut and
                      Fraction(int(x[g+'.c3']),415862)<cut for g in fields) for x in controls]
        assert row==[k,*ranks,*own,sum(passed[:500]),sum(passed[500:])]
    return expected


if __name__=='__main__':
    tic = time.monotonic()
    delays()
    conditional()
    gap_checks()
    mean()
    summary = dict(affine=wider('affine'),delay=wider('delay'),bounds=bounds(),
                   paired_hits=paired_and_mixture())
    paths = sorted(p for p in OUT.iterdir() if p.name!='audit.json')
    summary['sha256'] = {p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
    c.m.dump('audit.json',summary)
    sizes = [p.stat().st_size for p in OUT.iterdir()]
    assert max(sizes)<1<<20 and sum(sizes)<5<<20
    print('files',len(sizes),'total',sum(sizes),'largest',max(sizes),'elapsed',time.monotonic()-tic)
