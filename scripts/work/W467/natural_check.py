"""Reparse true-homophone sources and audit spectra and Hall cuts."""
from verify import *
from math import comb

def admissible_positions(env,width):
    result=[]
    cursor=0
    for word in env:
        kinds=[None]*len(word) if cursor<24 else ['internal']*(len(word)-1)+['end']
        result.extend(zip(word,kinds))
        cursor+=len(word)
    return result[:width-1]

def check_hall(cert,rows,names,bodies):
    letters=set(c for row in rows for c,_ in row)
    neighbors=set()
    for x in cert['hall']:
        edge='end' if x[0]=='B' else 'internal'
        need=[t.count(names[x]) for t in bodies]
        for c in letters:
            if sum(need)>=sum(z==c for row in rows for z,_ in row):continue
            for n,row in zip(need,rows):
                opt=[0,0]
                for z,kind in row:opt.append(max(opt[-1],opt[-2]+int(z==c and kind==edge)))
                if opt[-1]<n:break
            else:neighbors.add(c)
    assert sorted(neighbors)==cert['letters'] and len(neighbors)<len(cert['hall'])

def main():
    start=time.monotonic()
    key=load(G/'placements.json')
    spec=load(G/'key.json')
    old=dict(zip(map(tuple,spec['index']),load(G/'flat.json')))
    flat=load(G/'natural.json')
    rows=load(G/'natural_fits.json')
    seal=load(R/'natural_seal.json')
    assert seal['flat']==sha(G/'natural.json') and seal['scores']==sha(G/'natural_fits.json')
    tapes=dict(zip(map(tuple,key['index']),flat))
    witnesses=Counter()
    for book in ['EN','FI','GR']:
        w,roots=read(book)
        for tag,rec in key['witness'].items():
            if tag[:2]!=book:continue
            base=spec['records'][tag]
            src=[admissible_positions(w[r][lo:hi],n) for (r,lo,hi),n in zip(base['roots'],WIDTH)]
            for cohort in ['base','fresh']:
                if cohort not in rec:continue
                info=rec[cohort]
                names=base['names'] if cohort=='base' else rec['names']
                if 'hall' in info:
                    check_hall(info,src,names,old[tag,'reset','clean','plant'])
                    witnesses[book+'.hall']+=1
                    continue
                assert 'assignment' in info
                for mode in ('reset','stagger'):
                    plant=old[tag,mode,'clean','plant'] if cohort=='base' else tapes[tag,cohort,mode,'plant']
                    natural=tapes[tag,cohort,mode,'natural']
                    decode={v:c for c,values in info['banks'].items() for v in values}
                    special={names[x]:x for x in names}
                    decode.update({v:info['assignment'][x] for v,x in special.items()})
                    assert len(decode)==82 and set(chain.from_iterable(natural))==set(range(83))
                    for body,source,positive in zip(natural,src,plant):
                        assert body[0]==66 and len(body)==len(source)+1
                        assert all(a!=b for a,b in zip(body,body[1:]))
                        assert all(body.count(z)==positive.count(z) for z in special)
                        for v,(c,kind) in zip(body[1:],source):
                            assert decode[v]==c
                            if v in special:assert kind==('end' if special[v][0]=='B' else 'internal')
                        witnesses[book+'.decoded']+=1
    caps=[]
    for label,t,(comparisons,f) in zip(key['index'],flat,rows):
        if f is None:
            margin=[Counter(t[i][24:]) for i in TRAIN]
            vectors=[sum(row[x]*1000**i for i,row in enumerate(margin)) for x in set().union(*margin)]
            h=Counter(sum(g) for g in combinations(vectors,3))
            assert comparisons==sum(comb(z,2) for z in h.values())>100000000
            caps.append([label,comparisons])
        else:check_fit(t,f)
    out=dict(verified=witnesses,caps=caps,seconds=time.monotonic()-start)
    print(out)
    (R/'natural_check.json').write_text(json.dumps(out)+'\n')
if __name__=='__main__':main()
