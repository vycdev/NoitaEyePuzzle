"""Audit compact outputs and query the per-placement bulk contradiction stream.

Usage: python3 -B scripts/work/W532/audit.py [EN V 9 E3 1 0]
"""
import csv, json, hashlib, sys, itertools
from collections import Counter
from pathlib import Path
from prepare import D,O,books,eyes,lens,names,witness,steps

def rows(name):
    with (O/(name+'.csv')).open() as f:
        return list(csv.DictReader(f))

def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda:f.read(1<<20),b''): h.update(block)
    return dict(bytes=path.stat().st_size,sha256=h.hexdigest())

def inspect(fp,offset,body,runs,t,m,r,s):
    n=len(body)
    assert 1<=r<=50 and 0<=s<=len(runs[r-1])-n
    row=sum(len(z)-n+1 for z in runs[:r-1])+s
    fp.seek(2*(offset+row))
    j,i=fp.read(2)
    x=runs[r-1][s:s+n]
    assert (j,i)==witness(x,body,t,m)
    if j==n: return {'complete':True}
    assert i<j<n and sum(steps(c,t) for c in x[i:j])%m==0
    return dict(later=j,earlier=i,letters=[x[i],x[j]],glyph_ranks=[body[i],body[j]])

def audit(query):
    k=dict(books())
    _,y=eyes()
    scan=rows('scan')
    total=0
    checks=0
    # Trace layout is exactly scan.csv order, with normalized runo/start nested.
    with (D/'first.bin').open('rb') as f:
        for row in scan:
            lang,t,m,b=row['lang'],row['trigger'],int(row['m']),int(row['panel'])
            n=lens[b]
            starts=sum(len(z)-n+1 for z in k[lang])
            assert starts==int(row['total'])
            if query:
                if [lang,t,str(m),names[b]]==query[:4]:
                    print(inspect(f,total,y[b],k[lang],t,m,*map(int,query[4:])))
                    return
            else:
                r,s=int(row['runo']),int(row['start'])
                best=inspect(f,total,y[b],k[lang],t,m,r,s)
                assert best['later']==int(row['longest']) and best['earlier']==int(row['earlier'])
                assert int(row['letter_repeat'])==(len(set(best['letters']))==1)
                for r,z in enumerate(k[lang],1):
                    for s in (0,len(z)-n):
                        inspect(f,total,y[b],k[lang],t,m,r,s)
                        checks+=1
                f.seek(2*total)
                lengths=f.read(2*starts)[::2]
                assert max(lengths)==int(row['longest']) and lengths.count(max(lengths))==int(row['ties'])
                assert lengths.count(n)==int(row['hits'])
            total+=starts
        if query: raise ValueError('unknown query')
        assert len(scan)==432 and f.seek(0,2)==2*total
    summary=dict(placements=total,boundary_checks=checks,letter_conflicts=sum(int(r['letter_conflicts']) for r in scan),
                 glyph_conflicts=sum(int(r['glyph_conflicts']) for r in scan))
    assert summary['letter_conflicts']+summary['glyph_conflicts']==total
    assert not rows('hits') and sum(int(r['null_hits']) for r in scan)==0
    cov=rows('coverage')
    assert len(cov)==48
    scores=[max(int(r[str(a)]) for r in cov) for a in range(1000)]
    summary['primary_score']=scores[0]
    summary['primary_hist']=Counter(scores[1:])
    summary['primary_tail']=sum(x>=scores[0] for x in scores)/1000
    degree=rows('degree')
    for u in degree:
        b=int(u['panel'])
        r=int(u['runo'])
        s=int(u['start'])
        x=k[u['lang']][r-1][s:s+lens[b]]
        edges=set(zip(x,y[b]))
        delta=max(max(Counter(side).values()) for side in zip(*edges))
        assert delta==int(u['minimum'])
    rob=rows('robust')
    assert len(rob)==432
    clocks={}
    for lang,t in itertools.product(k,'VCA'):
        label=lang+t
        tab=[r for r in scan if r['lang']==lang and r['trigger']==t]
        best=max(tab,key=lambda r:int(r['longest']))
        R=[r for r in rob if r['lang']==lang and r['t']==t]
        clocks[label]=dict(best=best,prefixes=[max(int(r['longest']) for r in tab if r['panel']==str(b)) for b in range(9)],
                           **{key:[sum(int(r[key]) for r in R if int(r['m'])==m) for m in range(2,10)]
                              for key in ('partner','cell','gap','combined')})
    summary['clocks']=clocks
    periods=rows('period')
    assert len(periods)==756
    joint=0
    for row in periods:
        lang,t,m=row['lang'],row['t'],int(row['m'])
        assert sum(int(row[f'hits{b}'])>0 for b in range(9))==int(row['covered'])
        if row['disjoint']=='1':
            joint+=1
            intervals=set()
            repeats=[]
            for b,n in enumerate(lens):
                r=int(row[f'runo{b}'])
                s=int(row[f'start{b}'])
                x=k[lang][r-1][s:s+n]
                assert len(x)==n and witness(x,y[b],t,m)==(n,255)
                cells={(r,j) for j in range(s,s+n)}
                assert intervals.isdisjoint(cells)
                intervals|=cells
                h=0
                tags=set()
                for c in x:
                    tags.add((h%m,c))
                    h+=steps(c,t)
                repeats.append(n-len(tags))
            clocks[lang+t].setdefault('first_disjoint',m)
            clocks[lang+t].setdefault('first_reused_positions',repeats)
        if row['covered']=='9':
            clocks[lang+t].setdefault('first_full',m)
    for label,record in clocks.items():
        tab=[r for r in periods if r['lang']+r['t']==label]
        record['full_periods']=sum(r['covered']=='9' for r in tab)
        record['disjoint_periods']=sum(r['disjoint']=='1' for r in tab)
    summary['disjoint_checks']=joint
    ext=[int(row['first']) for row in rows('first-vowel')]
    assert len(ext)==1000 and ext[0]==min(clocks[g+'V'].get('first_full',136) for g in k)
    summary['vowel_hist']=Counter(ext[1:])
    summary['vowel_tail']=sum(a<=ext[0] for a in ext)/1000
    summary['vowel_first']=ext[0]
    threshold=rows('threshold')
    assert len(threshold)==2000
    cut=json.loads((O/'conditional.json').read_text())['score']
    assert cut==max(min(int(r['longest']) for r in scan[i:i+9]) for i in range(0,432,9))
    summary['cut']=cut
    tails={'primary':summary['primary_tail'],'first_vowel':summary['vowel_tail']}
    for arm in ['N1','N']:
        v=[int(r['reached']) for r in threshold if r['arm']==arm]
        assert len(v)==1000 and v[0]==1
        tails['prefix_'+arm]=sum(v)/1000
    with (D/'lines').open() as f:
        ids={lang:[list(map(int,f.readline().split())) for _ in range(50)] for lang in k}
    line=rows('line')
    joint_line=rows('line-joint')
    reuse=rows('reuse')
    assert len(line)==432 and len(joint_line)==48
    R=max(v[i+134]-v[i]+1 for group in ids.values() for v in group for i in range(len(v)-134))
    assert len(reuse)==48*R
    summary['max_lines']=R
    summary['line_hist']=Counter(int(r['max']) for r in rows('line-score')[1:])
    summary['reuse']={}
    for lang,t in itertools.product(k,'VCA'):
        solutions=[r for r in reuse if r['lang']==lang and r['t']==t and r['coverage']=='9']
        summary['reuse'][lang+t]=dict(minimum=min(int(r['states']) for r in solutions),
                disjoint=min(int(r['states']) for r in solutions if r['disjoint']=='1'))
    for row in joint_line+reuse:
        lang,t,m=row['lang'],row['t'],int(row['m'])
        r=int(row.get('r',R))
        orig=[a for a in line if (a['lang'],a['t'],a['m'])==(lang,t,str(m))]
        if 'r' in row:
            counts=[int(row[f'hits{b}']) for b in range(9)]
            if r==1:assert sum(counts)==0
            if r==R:assert counts==[int(a['hits']) for a in orig]
            assert all(c<=int(a['hits']) for c,a in zip(counts,orig))
        else:
            counts=[int(a['hits']) for a in orig]
        assert sum(c>0 for c in counts)==int(row['coverage'])
        if row['disjoint']=='1':
            used=set()
            for b,n in enumerate(lens):
                run=int(row[f'runo{b}'])
                s=int(row[f'start{b}'])
                cells={(run,j) for j in range(s,s+n)}
                assert cells.isdisjoint(used)
                used|=cells
                h=0
                state={}
                for j,c in enumerate(k[lang][run-1][s:s+n]):
                    key=(ids[lang][run-1][s+j]%r,h%m)
                    for w,g in state.setdefault(key,[]):assert (w==c)==(g==y[b][j])
                    state[key].append((c,y[b][j]))
                    h+=steps(c,t)
    vals=[int(row['at_or_below']) for row in rows('reuse-tail')]
    assert len(vals)==1000 and vals[0]==1
    tails['reuse']=sum(vals)/1000
    gap=rows('gap')
    assert len(gap)==144
    for lang in k:
        v=[int(row['min']) for row in gap if row['lang']==lang]
        assert len(v)==72
        clocks[lang+'V']['gapped']=[sum(v[i:i+9]) for i in range(0,len(v),9)]
    for row in gap:
        orig=next(r for r in rob if r['t']=='V' and all(row[q]==r[q] for q in ('lang','m','panel')))
        assert int(row['min'])<=int(orig['cell'])
    predictions=rows('predict')
    assert len(predictions)==len(periods)
    forced={}
    for row,period in zip(predictions,periods):
        lang,t,m=row['lang'],row['t'],int(row['m'])
        assert all(row[field]==period[field] for field in ('lang','t','m'))
        score=int(row['score'])
        assert score==min(int(row[f'max{b}']) for b in range(9))
        assert (score>=0)==(period['covered']=='9')
        forced[lang+t]=max(forced.get(lang+t,-1),score)
        for b,n in enumerate(lens):
            assert row[f'total{b}']==period[f'hits{b}']
            if row['disjoint']=='0':continue
            if b==0:used=set()
            run=int(row[f'runo{b}'])
            s=int(row[f'start{b}'])
            cells={(run,j) for j in range(s,s+n)}
            assert cells.isdisjoint(used)
            used|=cells
            x=k[lang][run-1][s:s+n]
            assert len(x)==n and witness(x,y[b],t,m)==(n,255)
            h=0
            seen=set()
            for c in x:
                seen.add((c,h%m))
                h+=steps(c,t)
            assert score<=n-len(seen)<=int(row[f'max{b}'])
    summary['forced']=forced
    vals=[int(row['at_or_above']) for row in rows('predict-tail')]
    assert len(vals)==1000 and vals[0]==1
    tails['forced']=sum(vals)/1000
    one=rows('one')
    assert len(one)==3*432
    for row in gap:
        options=[r for r in one if r['t']=='V' and all(row[q]==r[q] for q in ('lang','m','panel'))]
        assert len(options)==3
        assert (int(row['min'])==1)==any(int(r['possible'])>0 for r in options)
    summary['one']={field:sum(int(r[field]) for r in one) for field in ('starts','splits','possible','checked','exact')}
    assert summary['one']['exact']==len(rows('one-hits'))
    summary['raw']=tails
    adjusted={}
    top=0
    for i,key in enumerate(sorted(tails,key=tails.get)):
        top=max(top,min(1,(len(tails)-i)*tails[key]))
        adjusted[key]=top
    summary['Holm']=adjusted
    summary['bulk']={name:sha(D/name) for name in ('input','plants','first.bin','N','cut','lines','lineplants')}
    summary['sources']={name:sha(Path(name)) for name in ('data/derived/messages.json','data/derived/trigrams.csv')}
    summary['timing_logs']={name:(D/(name+'.log')).read_text().splitlines()[-1]
                            for name in ('main','degree','robust','period','longnull','prefix','line','reuse','gap','predict','one')}
    (O/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps({a:b for a,b in summary.items() if a!='clocks'},indent=2))
    for label,record in clocks.items():
        print(label,{a:b for a,b in record.items() if a!='best'})
if __name__=='__main__': audit(sys.argv[1:])
