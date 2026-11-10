"""Fresh public prose, physical puzzle round trips, and edited-copy power."""
from cb1252_exact import *

def corpus(lang):
    return [26 if c==' 'else ord(c)-97 for c in (G/f'{lang}.normalized.txt').read_text().strip()]
def source(ws,base,lang,seed):
    rng=random.Random(seed);c=corpus(lang);d=source_partition(ws,base)
    tree=[(i,j,24 if i<3 and j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in (4,6,7,8)and j in (4,6,7,8)else 5)for i in range(9)for j in range(i+1,9)]
    assert all(d.find(OFF[i]+k)!=d.find(OFF[j]+k)for i,j,k in tree)
    # Condition only the declared source forks, before drawing any puzzle key.
    # No ciphertext, copy detector, or extension outcome selects a source.
    for attempt in range(10000):
        raw=[];offsets=[]
        for n in L:
            s=rng.randrange(len(c)-n);offsets.append(s);raw.extend(c[s:s+n])
        z=[raw[d.find(i)]for i in range(sum(L))];text=[z[o:o+n]for o,n in zip(OFF,L)]
        if all(text[i][:k]==text[j][:k]and text[i][k]!=text[j][k]for i,j,k in tree):
            return text,dict(offsets=offsets,source_draws=attempt+1,exact_opening_forks=36)
    raise RuntimeError('SOURCE_FORK_DRAW_CAP')
def key(kind,seed):
    rng=random.Random(seed);deck=rng.sample(range(N),N);us=[];gen=None
    if kind=='cyclic':gen=rng.sample(range(N),N);oo=order(gen);ee=[rng.randrange(oo)for _ in range(27)];us=[power(gen,e)for e in ee]
    elif kind=='free':us=[rng.sample(range(N),N)for _ in range(27)]
    elif kind=='abelian':
        # A random conjugate of a faithful C2^2 x C3^2 action, repeated
        # on eight4-card and five9-card orbits, plus six fixed sites.
        naming=rng.sample(range(N),N);inv=permutation_inverse(naming)
        for a in range(27):
            shifts=[rng.randrange(2),rng.randrange(2),rng.randrange(3),rng.randrange(3)];p=list(range(N));off=0
            for radix,count in [(2,8),(3,5)]:
                dx,dy=shifts[:2]if radix==2 else shifts[2:]
                for _ in range(count):
                    for x in range(radix):
                        for y in range(radix):p[off+radix*x+y]=off+radix*((x+dx)%radix)+(y+dy)%radix
                    off+=radix*radix
            us.append([naming[p[inv[x]]]for x in range(N)])
        assert commuting(us)
        ee=None
    else:raise ValueError(kind)
    return deck,us,gen,ee if kind=='cyclic'else None
def encode(z,deck,us):
    out=[];states=[]
    for row in z:
        d=deck[:];ct=[];dd=[d[:]]
        for a in row:ct.append(d[3*a]);d=[d[x]for x in us[a]];dd.append(d[:])
        out.append(ct);states.append(dd)
    return out,states
def physical(z,deck,us):
    pushes=[permutation_inverse(u)for u in us];out=[]
    for row in z:
        loc=permutation_inverse(deck);ct=[]
        for a in row:ct.append(loc.index(3*a));loc=[pushes[a][x]for x in loc]
        out.append(ct)
    return out
def glyph_generator(deck,gen):
    inv=permutation_inverse(deck)
    return [deck[gen[inv[x]]]for x in range(N)]
def actual_maps(closed,states):
    ps=[]
    for c in closed['classes']:
        d=states[c['i']][c['s']];e=states[c['j']][c['t']];inv=permutation_inverse(d);p=[e[inv[x]]for x in range(N)]
        for x,y in c['arrows']:assert p[x]==y,'FALSE_CLOSED_ARROW'
        for k in range(c['n']+1):
            d=states[c['i']][c['s']+k];e=states[c['j']][c['t']+k];iv=permutation_inverse(d)
            assert p==[e[iv[x]]for x in range(N)],'MAP_NOT_CONSTANT'
        ps.append(p)
    return ps
def exponent_of(h,p):
    a,m=0,1
    for cy in shape(dict(enumerate(h)))['cycles']:
        loc={x:k for k,x in enumerate(cy)};assert p[cy[0]]in loc
        b=loc[p[cy[0]]];l=len(cy);g=math.gcd(m,l);assert (b-a)%g==0
        z=0 if l//g==1 else ((b-a)//g*pow(m//g,-1,l//g))%(l//g)
        a+=m*z;m=math.lcm(m,l);a%=m
    assert power(h,a)==p
    return a
def coordinates(ws):
    count=collections.Counter((w[b],w[t]+k)for w in ws for b,t in [('i','s'),('j','t')]for k in range(w['n']))
    return dict(inside=sorted(c for c,n in count.items()if n>=2),outside=sorted(c for c,n in count.items()if n==1))
def edit(z,cell,seed):
    rng=random.Random(seed);zz=[r[:]for r in z];b,t=cell;v=rng.randrange(26);v+=v>=zz[b][t];zz[b][t]=v;return zz
def roundtrips():
    clock('stage1_full_before');ws,contract=geometry();rows=[]
    for tag in ('S3','U'):
        q=contract[tag];ww=[w for w in ws if w['id']in q['literal_compatible_backbone']]
        for kind in ('free','abelian','cyclic'):
            for lang in ('en','fi'):
                seed=1252100000+10000*(tag=='U')+1000*['free','abelian','cyclic'].index(kind)+100*(lang=='fi')
                z,offsets=source(ww,q['background'],lang,seed);deck,us,h,ee=key(kind,seed+100000)
                ct,states=encode(z,deck,us);assert ct==physical(z,deck,us)
                closed=closed_maps(ct,ww,q['background']);assert closed['survives']
                true=actual_maps(closed,states);fs=canonical(closed['classes'])
                perms=[next(p for p in true if all(p[x]==y for x,y in f.items()))for f in fs]
                rec=dict(tag=tag,kind=kind,lang=lang,seed=seed,closed_arrows=sum(len(c['arrows'])for c in closed['classes']),roundtrip=True)
                if kind!='free':
                    assert commuting(true)
                    b=commute_cp(fs,N,20,witness=perms);assert b['status']=='FEASIBLE','FALSE_COMMUTING_INFEASIBLE'
                    rec['supplied_true_commuting']=b['status']
                if kind=='cyclic':
                    hh=glyph_generator(deck,h);ee=[exponent_of(hh,p)for p in perms]
                    c=cyclic_cp(fs,N,20,witness=(hh,ee));assert c['status']=='FEASIBLE','FALSE_CYCLIC_INFEASIBLE'
                    rec['supplied_true_cyclic']=c['status']
                rows.append(rec);print('roundtrip',tag,kind,lang,flush=True)
    dump('ROUNDTRIPS',dict(rows=rows,packets=len(rows),characters=1027*len(rows),false_infeasible=0,
        scope='Known full maps/H used only for correctness; pilot supplies neither. All closed arrows and all aligned before/after states independently checked against physical decks.'))
    clock('stage1_complete',full_packets=len(rows))

def compact_tests(result):
    out={}
    for k in ('b','c'):out[k]={x:v for x,v in result[k].items()if x not in ('permutations','H','exponents','trace')}
    out.update(seconds=result['seconds'],distinct_nonidentity_maps=result['distinct_nonidentity_maps']);return out
def square_summary(maps):
    s=squares(maps);return dict(defined=s['defined'],failed=s['failed'],first_failure=s['failures'][:1])
def pilot():
    clock('stage2_before');assert read(R/'ROUNDTRIPS.json')['false_infeasible']==0
    ws,contract=geometry();rows=[];bulk=[]
    for tag in ('S3','U'):
        q=contract[tag];ww=[w for w in ws if w['id']in q['literal_compatible_backbone']];cells=coordinates(ww)
        for lang in ('en','fi'):
            for case in range(10):
                seed=1252200000+100000*(tag=='U')+10000*(lang=='fi')+case
                z,offsets=source(ww,q['background'],lang,seed)
                for kind in ('free','abelian','cyclic'):
                    deck,us,h,ee=key(kind,seed+1000000*(1+['free','abelian','cyclic'].index(kind)))
                    ct,states=encode(z,deck,us);closed=closed_maps(ct,ww,q['background']);assert closed['survives']
                    true=actual_maps(closed,states);result=tests(closed['classes'],cap=8)
                    if kind in ('abelian','cyclic'):assert result['b']['status']!='INFEASIBLE','FALSE_INFEASIBLE'
                    if kind=='cyclic':assert result['c']['status']!='INFEASIBLE','FALSE_INFEASIBLE'
                    base=dict(tag=tag,lang=lang,case=case,kind=kind,seed=seed,source_offsets=offsets)
                    rows.append(dict(base,noise='literal',closure=True,squares=square_summary(closed['classes']),tests=compact_tests(result)))
                    bulk.append(dict(base,noise='literal',text=z,deck=deck,moves=us,closed=closed,tests=result))
                    # Strong contamination challenge: retain a known edit only
                    # when1251's closure misses it. Source/key are never redrawn.
                    # The ordinary first edit is separately recorded unbiased.
                    region='inside'if case%2==0 else'outside';cc=cells[region][:]
                    random.Random(seed+2000000).shuffle(cc);found=None;first=None
                    for attempt,cell in enumerate(cc[:128]):
                        zz=edit(z,cell,seed+3000000+attempt);mct,_=encode(zz,deck,us);mc=closed_maps(mct,ww,q['background'])
                        if first is None:first=dict(cell=cell,detected=not mc['survives'])
                        if mc['survives']:found=(cell,zz,mc,attempt+1);break
                    if found:
                        cell,zz,mc,attempts=found;rr=tests(mc['classes'],cap=8)
                        rows.append(dict(base,noise='undetected_edit',closure=True,edit=cell,attempts=attempts,first_random_edit=first,squares=square_summary(mc['classes']),tests=compact_tests(rr)))
                        bulk.append(dict(base,noise='undetected_edit',text=zz,deck=deck,moves=us,closed=mc,tests=rr))
                    else:rows.append(dict(base,noise='undetected_edit',closure=False,attempts=min(len(cc),128),first_random_edit=first,status='NO_UNDETECTED_EDIT_IN_BOUNDED_MENU'))
                    write(G/'pilot_rows.json',rows)
                    print('pilot',tag,lang,case,kind,[(r['noise'],r.get('tests',{}).get('b',{}).get('status'),r.get('tests',{}).get('c',{}).get('status'))for r in rows[-2:]],flush=True)
                clock('stage2_packet_checkpoint',tag=tag,lang=lang,case=case,rows=len(rows))
    write(G/'pilot_full.json',bulk)
    dump('PILOT',dict(rows=rows,scope='Paired fresh prose/source draws. No key/source redraw. The conditional undetected-edit cohort is a stronger contamination challenge, deliberately selected on closure survival, never on the extension test. Unbiased first-edit detection is separately retained. No held-out source/gate claim.'))
    summarize();clock('stage2_complete',rows=len(rows))
def summarize():
    rows=read(G/'pilot_rows.json');summary=[]
    for tag,lang,noise,test in itertools.product(('S3','U'),('en','fi'),('literal','undetected_edit'),('a','b','c')):
        counts={}
        for kind in ('free','abelian','cyclic'):
            cc=collections.Counter()
            for r in rows:
                if (r['tag'],r['lang'],r['noise'],r['kind'])!=(tag,lang,noise,kind):continue
                if not r['closure']:status='MISSING_EDIT'
                elif test=='a':status='INFEASIBLE'if r['squares']['failed']else'ACCEPTED_NO_FAILED_SQUARE'
                else:status=r['tests'][test]['status']
                cc[status]+=1
            counts[kind]=dict(cc)
        accepted=lambda k:counts[k].get('FEASIBLE',0)+counts[k].get('ACCEPTED_NO_FAILED_SQUARE',0)
        summary.append(dict(tag=tag,lang=lang,noise=noise,test=test,counts=counts,
            powered=counts['free'].get('INFEASIBLE',0)>=8 and accepted('cyclic')>=8))
    admission=[dict(tag=tag,test=test,powered_for_Eyes=all(r['powered']for r in summary if r['tag']==tag and r['test']==test),
        rule='All four language/noise rows must pass; no capped result counts as acceptance.')for tag,test in itertools.product(('S3','U'),('a','b','c'))]
    dump('POWER',dict(rows=summary,admission=admission,shape_test='(d) is descriptive, without a selected classifier or rejection rate.',
        weighting='1251 single-edit miss probabilities: S3 1/40=.025, U5/40=.125 (inside/outside pooled). Rates are inherited measurements under its full-window source/free-key prior, not estimates for each new group. Strict power uses the all-undetected-edit cohort; measured-rate mixture acceptance=(1-q)*literal_acceptance+q*undetected_acceptance is only descriptive.'))

if __name__=='__main__':globals()[sys.argv[1]]()
