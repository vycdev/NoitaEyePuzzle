from common import *
from certify import OffsetOracle
from itertools import combinations

def roster_data():
    prior=ROOT/'results/work'
    b=physical_bodies()
    strict={tuple(reversed(list(labels(code)))) for code in menu(b,True,tickets=1)}
    assert len(strict)==35291
    certs=[read_json(prior/'W237/weights_eye.json')['strict'],
           *read_json(prior/'W237/relaxed_tight.json')['decisions']['3']['weight_cuts']]
    valid=set(range(83))
    for c in certs:
        w=c['weights']
        cap=c['max_strict']
        assert max(sum(w[x] for x in row) for row in strict)<=cap
        assert sum(w)==c['total']
    assert certs[0]['total']>37*certs[0]['max_strict']
    while True:
        old=valid.copy()
        for c in certs:
            w=c['weights']
            valid={x for x in valid if w[x]+sum(sorted((w[y] for y in valid if y!=x),reverse=True)[:13])
                   >=sum(w)-24*c['max_strict']}
        if valid==old:break
    assert sorted(valid)==read_json(prior/'W257/catalog_eye.json')['possible_loose']
    bases=read_json(prior/'W257/short_rule.json')['positive_cover_basis']
    for basis in bases:
        ss=[r for r in basis['strict'] if len(r)>1]
        assert all(tuple(sorted(row)) in strict for row in ss)
        assert sorted(set(sum(ss,[]))&valid)==basis['required_strict_eligible']
    return sorted(valid-{19,80}),strict,bases

def split(rows,eligible):
    # For each 5+5, a bitset contains just the disjoint four-sets.
    def mask(row):return sum(1<<x for x in row)
    four=[mask(row) for row in rows if len(row)==4]
    five=[mask(row) for row in rows if len(row)==5]
    flag=mask([40,43,59])
    ok={a:sum(1<<i for i,b in enumerate(four) if not a&b) for a in five}
    freq=Counter()
    witness=None
    for i,a in enumerate(five):
        for j in range(i):
            b=five[j]
            if a&b:continue
            bits=ok[a]&ok[b]
            while bits:
                one=bits&-bits
                bits-=one
                c=four[one.bit_length()-1]
                allmask=a|b|c
                if allmask&flag==flag:continue
                freq[allmask]+=1
                if not witness:witness=[[x for x in eligible if m>>x&1] for m in (c,b,a)]
    return freq,witness

def main():
    start=time.monotonic()
    eligible,strict,bases=roster_data()
    b=csv_bodies()
    o=OffsetOracle(b,83,time.process_time()+300)
    broad=[row for k in (4,5) for row in combinations(eligible,k) if row not in strict and o.fits(2,row)]
    print('broad',len(broad),flush=True)
    reduced=[[eligible.index(x) for x in w if x in eligible] for w in b]
    physical={tuple(eligible[x] for x in reversed(list(labels(c)))) for c in menu(reduced,1,len(eligible))
              if c>=128**3}
    real=sorted(physical-strict)
    assert set(real)<=set(broad)
    assert set(real)=={r for r in broad if all(pads(w,list(r),1) for w in b)}
    out={}
    for name,rows in [('double',real),('spread',broad)]:
        freq,w=split(rows,eligible)
        out[name]=dict(sizes=Counter(map(len,rows)),rosters=len(freq),splits=sum(freq.values()),
                       multiplicity=Counter(freq.values()))
        print(name,len(freq),sum(freq.values()),flush=True)
        if name=='spread':
            assert len(freq)==17140 and sum(freq.values())==327839
            continue
        if w:
            omitted=set(sum(w,[]))
            basis=next(a for a in bases if omitted.isdisjoint(a['required_strict_eligible']))
            s=[r for r in basis['strict'] if len(r)>1]
            s+=[[x] for x in sorted(set(range(83))-omitted-set(sum(s,[])))]
            assert len(s)==24
            out.update(cover=s+w,padded=verify(b,s+w,1),
                       single_pads=[[pads(body,row,1,1) for body in b] for row in s])
            assert all(all(p) for p in out['single_pads'])
        save('frontier_partial',out)
    out.update(seconds=time.monotonic()-start,eligible=eligible)
    save('frontier',out)
if __name__=='__main__':main()
