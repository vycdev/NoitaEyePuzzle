"""Ciphertext-only evidence for repeated passages in the Noita puzzle.

A forward test sees at least one old glyph. Reverse tests supply the same
check from the other end. A new/new pair supplies no bijection test.
"""
from ce1312_pipeline import *

CONTROL_REPS=256

def walk(x,y,reverse=False):
    f={};g={};tested=[False]*len(x);passed=[False]*len(x);failed=[False]*len(x)
    for k in (range(len(x)-1,-1,-1) if reverse else range(len(x))):
        a,b=x[k],y[k];tested[k]=a in f or b in g
        ok=(a not in f or f[a]==b) and (b not in g or g[b]==a)
        passed[k]=tested[k] and ok;failed[k]=not ok
        # First-observed arrows remain anchors even in a random alignment
        # that fails; never erase a failure by overwriting an old arrow.
        if a not in f:f[a]=b
        if b not in g:g[b]=a
    return tested,passed,failed

def window_feature(ct,w,seed,controls=True):
    n=w['n'];x=ct[w['i']][w['s']:w['s']+n];y=ct[w['j']][w['t']:w['t']+n]
    ft,fp,ff=walk(x,y);rt,rp,rf=walk(x,y,True)
    assert not any(ff) and not any(rf),'DETECTOR_NOT_BIJECTIVE'
    left=min((k for k,v in enumerate(rt) if v),default=n)
    right=max((k+1 for k,v in enumerate(ft) if v),default=0)
    # Fewer than two occurrences gives no tested interval.
    if left>=right:left=right=0
    used=[a or b for a,b in zip(ft,rt)]
    out=dict(id=w['id'],window=w,forward_tested=ft,reverse_tested=rt,tested_either=used,
        forward_passed_tests=sum(fp),reverse_passed_tests=sum(rp),left_untested_tail=left,
        right_untested_tail=n-right if right else n,keep_start=left,keep_stop=right,
        distance_to_test=[min((abs(k-j) for j,v in enumerate(used) if v),default=n) for k in range(n)])
    if controls:
        rng=random.Random(seed);counts=collections.Counter();fpasses=[];rpasses=[];tails=[]
        for _ in range(CONTROL_REPS):
            s=rng.randrange(len(ct[w['i']])-n+1);t=rng.randrange(len(ct[w['j']])-n+1)
            # Same bodies and length. Original alignment is excluded; other
            # real copies remain possible, a conservative descriptive control.
            if (s,t)==(w['s'],w['t']):
                t=(t+1)%(len(ct[w['j']])-n+1)
            xx=ct[w['i']][s:s+n];yy=ct[w['j']][t:t+n]
            a,b,c=walk(xx,yy);d,e,f=walk(xx,yy,True)
            counts.update(cells=n,forward_tested=sum(a),reverse_tested=sum(d),tested_either=sum(v or z for v,z in zip(a,d)),
                forward_passed=sum(b),reverse_passed=sum(e),failed=sum(c),whole_pass=int(not any(c)))
            fpasses.append(sum(b));rpasses.append(sum(e))
            tails.append([min((k for k,v in enumerate(d) if v),default=n),n-max((k+1 for k,v in enumerate(a) if v),default=0)])
            counts['as_many_passes_and_bijective']+=int(not any(c) and sum(b)>=sum(fp) and sum(e)>=sum(rp))
        out['control']=dict(replicates=CONTROL_REPS,counts=dict(counts),
            chance_pass_likelihood=(counts['as_many_passes_and_bijective']+1)/(CONTROL_REPS+1),
            forward_passed_mean=sum(fpasses)/CONTROL_REPS,reverse_passed_mean=sum(rpasses)/CONTROL_REPS,
            left_tail_mean=sum(v[0] for v in tails)/CONTROL_REPS,right_tail_mean=sum(v[1] for v in tails)/CONTROL_REPS)
    return out

def features(ct,ws,case_id,controls=True):
    return [window_feature(ct,w,131200000000+case_id*1000+w['id'],controls) for w in ws]

def candidates(row,fs,rule):
    if row.get('historical_unresolved') or row.get('unresolved'):return []
    edges=[];core=row['core_labels']
    for f in fs:
        w=f['window'];n=w['n']
        if f['forward_passed_tests']<rule.get('min_tests',0):continue
        if rule.get('max_chance') is not None and f['control']['chance_pass_likelihood']>rule['max_chance']:continue
        lo=max(0,f['keep_start']-rule.get('keep_untested',0));hi=min(n,f['keep_stop']+rule.get('keep_untested',0))
        if f['keep_start']>=f['keep_stop']:continue
        group=(w['i'],w['j'],w['t']-w['s'])
        for k in range(lo,hi):
            a=(w['i'],w['s']+k);b=(w['j'],w['t']+k)
            if core[OFF[a[0]]+a[1]]==core[OFF[b[0]]+b[1]]:edges.append((a,b,group,w['id'],k))
    return edges

def apply(row,fs,rule):
    base=geometry()['S3']['fixed_background'];edges=candidates(row,fs,rule)
    groups=partition(L,base+[[a,b] for a,b,_,_,_ in edges])
    if rule.get('redundant_alignment'):
        v=labels(groups)
        for excluded in sorted({g for a,b,g,wi,k in edges}):
            other=partition(L,base+[[a,b] for a,b,g,wi,k in edges if g!=excluded])
            v=meet(v,labels(other))
        groups=from_labels(v)
    return groups

def atom_features(row,fs,rule,groups):
    """Direct retained atoms; dependent duplicates are separate retraction units."""
    lv=labels(groups);es=candidates(row,fs,rule);bywindow={f['id']:f for f in fs}
    bg=labels(partition(L,geometry()['S3']['fixed_background']))
    support=collections.Counter()
    pairs={tuple(sorted((a,b))) for a,b,g,wi,k in es if lv[OFF[a[0]]+a[1]]==lv[OFF[b[0]]+b[1]]}
    for group in sorted({g for a,b,g,wi,k in es}):
        alone=labels(partition(L,geometry()['S3']['fixed_background']+[[a,b] for a,b,g,wi,k in es if g==group]))
        for a,b in pairs:
            if alone[OFF[a[0]]+a[1]]==alone[OFF[b[0]]+b[1]]:support[a,b]+=1
    atoms=[]
    for a,b,g,wi,k in es:
        if lv[OFF[a[0]]+a[1]]!=lv[OFF[b[0]]+b[1]]:continue
        f=bywindow[wi];nt=f['forward_passed_tests'];d=f['distance_to_test'][k]
        atoms.append(dict(a=list(a),b=list(b),window=wi,k=k,is_background=bg[OFF[a[0]]+a[1]]==bg[OFF[b[0]]+b[1]],tested=f['tested_either'][k],
            forward_tested=f['forward_tested'][k],reverse_tested=f['reverse_tested'][k],distance=d,
            distance_bin='0' if d==0 else '1-2' if d<=2 else '3-4' if d<=4 else '5+',
            tests=nt,tests_bin='0-3' if nt<4 else '4-7' if nt<8 else '8-15' if nt<16 else '16+',
            support=support[tuple(sorted((a,b)))]))
    return atoms

def feature_keys(a):
    return {'tested':str(a['tested']), 'distance':a['distance_bin'], 'passed_tests':a['tests_bin'],
        'support':str(min(a['support'],3))+'+' if a['support']>=3 else str(a['support']),
        'joint':f"{int(a['tested'])}|{a['distance_bin']}|{a['tests_bin']}|{min(a['support'],3)}"}
