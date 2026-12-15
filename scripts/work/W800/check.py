"""Cross-check compact receipts and the final compiled implementations."""
from report import *
from fractions import Fraction
import hashlib

def same(a,b,fields):
    for k in fields:assert a[k]==b[k],k

def paired(name):
    return [read(name+'_'+r) for r in ('events','forward')]

def compact():
    counts=load()
    clocks=read('constant')['packets']
    assert len(clocks)==17 and all('0' not in x['failed_hist'] for x in clocks)
    target=read('report')['constant']
    assert target['subsets']['smallest']==[[14],[15]]
    assert target['bars_clean']==53 and target['total_bars']==350
    assert sum(r['fails'] for r in target['by_stretch'])==2118
    for v in target['by_stretch']:
        assert sum(v['cut'])==180 and not v['pairs'][0] and not v['pairs'][4]
    assert all(z==[0,0] for p in read('certificate')['expanded'] for z in p['counts'])
    p=read('four')
    assert all(sum(x['failed_at'].values())==x['paths']==881645746 for x in p['cells'])
    assert len(p['cells'])==12
    c=read('calibration_forward')
    assert c['complete']==4095 and c['first32']==read('calibration_reverse')['first32']
    assert max(a for a,_,_ in counts.values())==362960855228592
    assert Fraction(c['target'])==Fraction(362960855228592,paths(136))
    assert c['ge']==sum(Fraction(n,d)>=Fraction(c['target']) for _,n,d in c['positive'])
    assert c['passed']==len(c['positive'])==124
    for x,y in zip(*paired('core_sets')):
        assert x['tag']==y['tag'] and x['cases']==y['cases']
        assert all(v>=0 for row in x['cases'] for v in row)
        a,b=x['profile'],y['profile']
        same(a,b,('checked','rejected','minimal','states'))
        assert a['checked']==512
        if x['tag']=='eyes':
            assert a['minimal']==[[9,11,14]]
            assert all((v=='0')==all(i>>(j-6)&1 for j in (9,11,14)) for i,v in enumerate(a['states']))
    for name in ('late_subsets','consumption','delay'):
        x,y=paired(name)
        for a,b in zip(x['packets'],y['packets']):
            assert a['tag']==b['tag']
            if name=='late_subsets':
                assert all(u['states']==v['states']=='1'*512 for u,v in zip(a['profiles'],b['profiles']))
            elif name=='consumption':
                assert a['cases']==b['cases']==[[0,0]]*36
            else:
                same(a,b,('finished','sha256','late','copy','legal'))
                assert a['finished']==8668
    a,b=paired('late_unit')
    assert len(a)==len(b)==12
    for l,r in zip(a,b):
        same(l,r,('tag','index','results'))
        assert l['results']==[0]
    for u,v in zip(*[x['packets'] for x in paired('breaks')]):
        if 'alias' in u:assert u==v
        else:
            assert u['results']==v['results']
            assert all(not unknown for mask,unknown in u['results'])
    assert len(read('projection')['packets'])==2
    assert all(sum(x['states'].values())>0 for x in read('orbits')['runs'][0]['records'])
    return counts

def smallest():
    # The three direct links restoring a path occur in three disjoint
    # index rows. By monotonicity no smaller collection can reject
    # unless it contains all three rows.
    passes=read('report')['breaks'][0]['passes']
    rows=[]
    for kind,coords,bits in passes:
        if kind!='pair':continue
        (p,i),(q,j)=coords
        matching=[k for k,(a,c,b,d,m) in enumerate(w.SPANS,1)
                  if p==a and q==b and 0<=i-c==j-d<m]
        assert len(matching)==1 and bits
        rows.extend(matching)
    assert sorted(rows)==[9,11,14]
    fourths=read('fourths')
    assert {q['extra'] for q in fourths}==set(range(16))-set(rows)
    assert all(q['status']==int(q['extra'] not in (1,4)) for q in fourths)
    for code,extra in [('four',4),('four_alt',1)]:
        check=read(code)
        assert sorted(check['given'])==sorted([list(w.SPANS[i-1]) for i in rows+[extra]])
        assert len(check['cells'])==12
        for c in check['cells']:
            assert c['paths']==sum(c['failed_at'].values())==sum(x[2] for x in c['first_by_run_cut'])
    a,b=paired('lattice')
    for p,q in zip(a['packets'],b['packets']):
        assert p['tag']==q['tag']
        for obj in [p,q]:
            assert obj['passed']+obj['failed']+obj['unknown']==32768
    finish=read('finish_sets')
    assert finish['passed']+finish['rejected']+finish['unknown']==32768
    # Rebuild the monotonicity bounds by ordinary set inclusion. Keep only
    # extremes proved by both initial traversals, then apply checked additions.
    families=[]
    for field in ('maximal_passes','smallest_rejections'):
        families.append(set(map(frozenset,a['packets'][0][field])) &
                        set(map(frozenset,b['packets'][0][field])))
    yes,no=families
    for members,status in finish['checked']:
        if status==1:yes.add(frozenset(members))
        if status==0:no.add(frozenset(members))
    buckets=Counter()
    for mask in range(1<<15):
        subset={j+1 for j in range(15) if mask>>j&1}
        good=any(subset<=z for z in yes)
        bad=any(subset>=z for z in no)
        assert not (good and bad)
        buckets['passed' if good else 'rejected' if bad else 'unknown']+=1
    assert all(finish[k]==v for k,v in buckets.items())
    return [finish[k] for k in ('passed','rejected','unknown')]

def extension():
    x,y=paired('wide')
    assert x['complete'] and y['complete'] and x['band_checked'] and y['band_checked']
    same(x,y,('heads','totals'))
    for i,j in zip(x['band'],y['band']):
        same(i,j,('tag','range','distinct','declared','hits','sha256'))
        assert i['declared']==2048*12
    assert len(x['band'])==9
    for i,j in zip(x['chunks'],y['chunks']):
        same(i,j,('range','distinct','declared','hits','sha256'))
    for d in [x,y]:
        h=-237
        for z in d['chunks']:
            assert h==z['range'][0] and z['distinct']==2*(z['range'][1]-h)
            h=z['range'][1]
        assert h==524289 and sum(z['declared'] for z in d['chunks'])==12*524288
        assert [d['totals'][str(i)] for i in range(3)]==[sum(z['hits'][i] for z in d['chunks']) for i in range(3)]
    a,b=paired('counterexamples')
    same(a,b,('eyes','nulls','range'))
    assert a['eyes']=={'compatible':10} and a['nulls']=={'compatible':30}
    print('Wide totals',x['totals'],[sum(c['cpu'] for c in r['chunks']) for r in (x,y)])

def slots():
    org=read('after_break')
    new=read('orbits')['runs']
    last=read('slot_check')['records']
    assert last[0]==new[1]['records'][-1]
    result=[]
    for arm in (0,1):
        merged=new[arm]['records']+(last[1:] if arm else [])
        assert len(merged)==len(org[arm]['records'])
        C=Counter()
        for a,b in zip(merged,org[arm]['records']):
            same(a,b,('tag','group','cell'))
            assert sum(a['multiplicities'].values())==b['ways']
            C.update(a['states'])
        result.append(dict(records=len(merged),states=C,classes=sum(x['classes'] for x in merged)))
    print('Slot checks',result)
    return result

def replay_profiles():
    # One physical extension per distinct copy-region path, plus every
    # edge on either side. An extension cannot change a copy comparison.
    observed={}
    for tag,rows,decks,cell,seen in passing():
        stop,fr,inv=cell
        g=body(rows,fr)
        h=max(map(len,g))
        b=bar(decks[stop],fr)
        Q=masks(stop,inv,h)
        pre,post,edges=seam(g,b,Q)
        parent={}
        for s,ends in enumerate(edges):
            if not pre[s]:continue
            for e in ends:
                parent[e]=s
                for row in g:
                    part=row[s:e]
                    z=[Q[s].index(x) for x in part]
                    assert [Q[s][x] for x in z]==part
                    if z:
                        assert (s or z[0]!=b) and all(x!=y for x,y in zip(z,z[1:]))
                        if e<len(row):assert z[-1]!=Q[e].index(row[e])
        checked=0
        for seq,weight in seen.items():
            first,last=seq[0],seq[-1]
            prefix=[]
            cur=first
            while cur:
                s=parent[cur]
                prefix.extend([s]*(cur-s))
                cur=s
            ends=[e for e in edges[last] if e>104-fr and post[e]]
            assert pre[first]*sum(post[e] for e in ends)==weight
            path=prefix[::-1]+[first]*(33-fr-first)+list(seq)
            e=ends[0]
            path.extend([last]*(e-len(path)))
            while e<h:
                nxt=next(k for k in edges[e] if post[k])
                path.extend([e]*(nxt-e))
                e=nxt
            check_path(path,h)
            sel=[Q[s] for s in path]
            z=w.undo(decks[stop],fr,g,83,sel)
            printed=w.print_cards(decks[stop],fr,z,83,sel)
            assert [r[:fr]+v for r,v in zip(rows,printed)]==rows
            assert positions.valid(positions.pairs(z,links(fr)),set()) and not failures(z,b)
            checked+=1
        observed[tag]=checked
    return observed

def repeat(counts):
    rows=w.inputs()
    # Check all twelve exact path counts in final builds and replay a
    # representative from each accepting search in the original frames.
    for cell in CELLS:
        for route in ['reverse','forward','events']:
            u=run_one(route,rows,w.DECKS,cell,15,count=True)
            assert u['ways']==counts['eyes',cell][0]
    # Check the final code paths used for the wide comparisons including
    # the largest pre-shuffle offset against direct modular exponentiation.
    for skip in [9,82,83,4178,524370]:
        for inv in [0,1]:
            q=masks(skip,inv,13)
            for s in range(13):
                assert len(set(q[s]))==83
            for route in ('events','forward'):
                z=[[j%83 for j in range(13)],[j%83 for j in range(13)]]
                wire=[[q[t][x] for t,x in enumerate(row)] for row in z]
                d,_=solve(route,wire,[(0,0,1,0,13)],skip,inv,82,1,1,count=True)
                assert d['ways']==1

if __name__=='__main__':
    tic=time.process_time()
    counts=compact()
    coverage=smallest()
    extension()
    checked=slots()
    repeat(counts)
    profiles=replay_profiles()
    assert profiles==dict(eyes=782,labels0=1220)
    receipts='''after_break calibration_forward calibration_reverse certificate constant consumption_controls
    controls count_forward count_reverse delay_pilot forward four four_alt fourths finish_sets joint more_controls orbits projection
    report reverse rhythm slot_check upper_controls'''.split()
    for prefix in 'breaks consumption core_sets delay groups counterexamples lattice late_subsets late_unit unit wide widths'.split():
        receipts.extend(prefix+'_'+r for r in ('events','forward'))
    paths_out=[OUT/(r+'.json') for r in sorted(receipts)]
    dump('checked.json',dict(replayed_profiles=profiles,slots=checked,subset_bounds=coverage,elapsed_cpu=time.process_time()-tic,
        inputs={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths_out}))
    blobs=[p.stat().st_size for p in paths_out+[OUT/'checked.json']]
    assert max(blobs)<2**20 and sum(blobs)<5*2**20
    print('Verified',len(blobs),'receipts, bytes total / largest',sum(blobs),max(blobs))
