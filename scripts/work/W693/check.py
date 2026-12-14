"""Cross-check compact W693 counts. Compact the per-top table losslessly by program ID."""
from collections import Counter, defaultdict
import csv
import json
import trial as t


def entries(name):
    with (t.OUT/name).open() as f:
        return list(csv.DictReader(f))


def content(name):
    return json.loads((t.OUT/name).read_text())


def main_check():
    stats=content('main.json')['stats']
    raw=entries('panels.csv')
    assert len(raw)==3456
    for kind in ('label','rank'):
        panels=[r for r in raw if r['program'].startswith(kind)]
        assert len(panels)==1728
        assert sum(int(r['size']) for r in panels)==stats[kind]['events']
        assert all(not r['top'] and int(r['width'])>37 for r in panels)
        assert Counter(s['width'] for s in panels)==stats[kind]['panels_width']
        assert all(int(r['fail27'])<=int(r['fail30'])<=int(r['overflow']) for r in panels)
        for key in ('overflow','fail27','fail30'):
            print(kind,key,min(int(r[key]) for r in panels),max(int(r[key]) for r in panels))
        print(kind,'panels by move')
        for move in ('swap','extract','cut'):
            widths=[int(r['width']) for r in panels if '-'+move+'-' in r['program']]
            print(move,min(widths),max(widths))


def directories():
    import directory
    directory.verify()
    raw=entries('directory.csv')
    assert len(raw)==241 and raw[-1]['program']=='all'
    for field in ('programs','panels','events','top','panel_pass37','packet_pass37','full27','full30'):
        assert sum(int(r[field]) for r in raw[:-1])==int(raw[-1][field])
    for field in ('latest_overflow','prefix27','run27','prefix30','run30'):
        assert max(int(r[field]) for r in raw[:-1])==int(raw[-1][field])
    print(raw[-1])
    review=content('review.json')
    assert {r['program'] for r in raw[:-1] if int(r['run30'])>=20}=={s['program'] for s in review}
    hist=entries('widths.csv')
    for name in t.NAMES+['all']:
        counts={int(r['support']):int(r['count']) for r in hist if r['panel']==name}
        assert sum(counts.values())==240*6806-192
        print(name,min(counts),max(counts),'n_min',counts[min(counts)])
        if name=='all':
            print(counts)


def order():
    import order as o
    path=t.OUT/'order.csv'
    raw=entries(path.name)
    s=content('order.json')
    ids={k.tag():str(i) for i,k in enumerate(o.swaps())}
    if raw[0]['program'].startswith('label'):
        with (t.OUT/'programs.csv').open('w',newline='') as f:
            writer=csv.writer(f,lineterminator='\n')
            writer.writerow(['id','program'])
            writer.writerows((v,k) for k,v in ids.items())
        for r in raw:
            r['program']=ids[r['program']]
        with path.open('w',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=raw[0],lineterminator='\n')
            writer.writeheader()
            writer.writerows(raw)
    assert {r['program']:r['id'] for r in entries('programs.csv')}==ids
    assert raw==entries(path.name)
    bytop=defaultdict(list)
    assert Counter(row['verdict']+row['limit'] for row in raw)==s['by_top']
    for row in raw:
        bytop[row['program'],row['initial_top']].append(row)
    assert len(bytop)==64*83
    minima=defaultdict(list)
    for (p,z), seq in bytop.items():
        end=seq[-1]
        if end['verdict']=='top':
            continue
        assert [int(r['limit']) for r in seq]==[37,30,27][:len(seq)]
        assert all(row['verdict']!='reject' for row in seq[:-1])
        minima[p].append(int(end['limit']) if end['verdict']=='reject' else 0)
    assert Counter(str(min(w)) for w in minima.values())==s['all_tops']
    print(s)


def deletion():
    raw=entries('delete.csv')
    info=content('delete.json')
    assert Counter(row['status'] for row in raw)=={k:v for k,v in info['counts'].items()
                                                 if k in ['cap','open','reject']}
    byprogram=defaultdict(list)
    for row in raw:
        byprogram[row['program']].append(row)
        if row['status']=='reject':
            assert row['attempts']==row['attempts2'] and row['depth']==row['layers']
    assert len(byprogram)==64
    unresolved=[]
    for tag,group in byprogram.items():
        base=group[0]
        if base['status']!='reject':
            unresolved.append((tag,83))
            continue
        needed=set(base['groups'].split()[:int(base['depth'])])
        assert needed=={r['deleted'] for r in group[1:]}
        for row in group[1:]:
            assert row['deleted'] not in row['groups'].split()
        gaps=sum(r['status']!='reject' for r in group)
        if gaps:
            unresolved.append((tag,gaps))
    print(info)
    print('unresolved',unresolved)
    assert 64-len(unresolved)==info['counts']['all_tops']
    assert 64*83-sum(n for _,n in unresolved)==info['counts']['covered_tops']
    for field in ('attempts','peak','depth'):
        values=[int(r[field]) for r in raw]
        print(field,min(values),max(values),sum(values))


def extensions():
    extract=entries('extract.csv')
    assert len(extract)==96
    for row in extract:
        if row['limit']=='82':
            assert row['compatible_panels']=='1'*9 and 14<=int(row['disjoint'])<=19
        else:
            assert row['compatible_panels']=='0'*9
    refill=entries('refill.csv')
    assert len({r['program'] for r in refill})==len(refill)==1104
    assert all(int(r[name])>37 for r in refill for name in t.NAMES)
    assert all(int(r['width'])>=81 and r['full30']=='0' and int(r['run30'])<20 for r in refill)
    prefixes=entries('prefix.csv')
    assert len(prefixes)==96
    partial={r['program'] for r in prefixes if int(r['mandatory_width'])<=37}
    assert len(partial)==66 and all(int(r['largest_rank'])>30 for r in prefixes)
    assert all(r[name+'_status']=='reject' for name in t.NAMES for r in prefixes if r['program'] in partial)
    powers=entries('powers.csv')
    assert len(powers)==594 and {r['program'] for r in powers}==partial
    unresolved=partial-{r['program'] for r in powers if r['compatible']=='0'}
    assert len(unresolved)==37 and all(0<=int(r['compatible'])<=int(r['period']) for r in powers)
    assert sum(int(r['period'])*(int(r['through_c'])-int(r['first_return_c']))
               for r in powers)==content('powers.json')['counts']['rank_checks']
    common=entries('common.csv')
    assert len(common)==37 and {r['program'] for r in common}==unresolved
    assert sum(int(r['classes']) for r in common)==content('common.json')['counts']['classes']
    tail=unresolved-{r['program'] for r in common if r['status']=='reject'}
    local=entries('local.csv')
    assert {r['program'] for r in local}==tail
    assert len(local)==len(tail)
    for r in local:
        assert len(r['sizes'].split())==len(r['periods'].split())==9
        assert all(0<=int(m)<=int(n)<=1000000 for m,n in zip(r['sizes'].split(),r['periods'].split()))
    machine = entries('machine.csv')
    sizes={r['program']:list(map(int,r['sizes'].split())) for r in local}
    periods={r['program']:list(map(int,r['periods'].split())) for r in local}
    assert {r['program'] for r in machine}==tail and len(machine)==len(tail)
    for r in machine:
        tag=r['program']
        numbers=[int(r[panel]) for panel in t.NAMES]
        assert numbers==sizes[tag]
        if r['verdict']=='reject':
            assert r['forward']==r['reverse']=='1'
            assert r['first']==r['first_reverse'] and r['longer']==r['longer_reverse']
            n=3*2**31
            scale=min(range(9),key=lambda j:numbers[j]/periods[tag][j])
            blocks=n//periods[tag][scale]
            assert blocks*numbers[scale]<=int(r['first'])<=(blocks+1)*numbers[scale]
    print('Machine exponent check',Counter(r['verdict'] for r in machine))
    print('Common exponent check' ,Counter(r['status'] for r in common))
    print('Local period check',Counter(r['status'] for r in local))


if __name__=='__main__':
    main_check()
    directories()
    order()
    deletion()
    extensions()
    sizes=[p.stat().st_size for p in t.OUT.iterdir()]
    print('results',len(sizes),max(sizes),sum(sizes))
    assert max(sizes)<2**20 and sum(sizes)<5*2**20
