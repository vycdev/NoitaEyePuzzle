"""Explain unequal XN coincidences without printing passages or offsets."""
from primary import *


def audit(route):
    cpu=time.process_time()
    packets=eye_a() if route=='a' else eye_b()
    rows=json.loads((OUT/('primary_'+route+'.json')).read_text())['rows']
    books=p.books() if route=='a' else books_b()
    report=[]
    for lang,text in enumerate(books):
        ix=indices(text,route)
        # Exact diagonal and off-diagonal identical-text accounting.
        freq=Counter(text[i:i+80] for i in ix)
        base=sum(x*x for x in freq.values())
        stats=Counter()
        cells=0
        for l,k,m,pref,vs,dependency,passed,*_ in rows:
            if l!=lang or dependency==base:
                continue
            assert dependency>base and not passed
            c=observed(packets[m])
            t=encode(text,keywords(lang,route)[k],route)
            tests,groups=grid(route,c,values=range(81) if vs=='*' else vs)
            pair=probe(route,t,ix,tests)
            pair=suffix_test(t,pair,tests)
            diff=[]
            for i,j in pair:
                d=((t[3*i:3*i+240].astype(int)-t[3*j:3*j+240])%3).reshape(20,12).T
                if d.any():
                    diff.append(d)
            for _,_,values in groups:
                cells+=len(values)
                for v in values:
                    y=(difference if route=='a' else diff_b)(c,v)[:,:20]
                    n=(kernel if route=='a' else dependencies)(y)
                    count=0
                    for d in diff:
                        if np.any((d @ n.T)%3):
                            continue
                        r=len(reduce_a(d)[1])
                        assert len(row_b(d))==20*r and flag_b(d,y)==1
                        unequal=np.any(d,axis=0)
                        clash=np.any(y,axis=0)&~unequal
                        stats[r,int(unequal.sum()),int(clash.sum())]+=2
                        count+=2
                    assert count==dependency-base
        report.append(dict(cells=cells,identical=base,hist=[[*k,v] for k,v in sorted(stats.items())]))
    print(route,report,time.process_time()-cpu)
    return report


if __name__=='__main__':
    start=time.process_time()
    x,y=audit('a'),audit('b')
    assert x==y
    save('excess',dict(rows=x,fields='rank unequal_blocks equal_text_unequal_output ordered_pairs',cpu=time.process_time()-start))
