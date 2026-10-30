"""Second ledger and lag consumer, intentionally separate from report implementation."""
from collections import Counter

def raw_again(S):
    h=[];o=[]
    for k in range(1,65):
        hits=op=0
        for i,a in enumerate(S):
            for b in S[i+1:]:
                n=min(len(a),len(b));f=next((x for x in range(n) if a[x]!=b[x]),n)
                if f and f<n and f+k<n:
                    op+=1;hits+=a[f+k]==b[f+k]
        h.append(hits);o.append(op)
    return h,o

def verify(rows,report):
    trials=sorted({r['trial'] for r in rows}); d={(r['trial'],r['arm']):r for r in rows};assert len(d)==len(rows)==2*len(trials)
    for key,g in report['groups'].items():
        arm,label=key.split('/',1)
        selected=[r for r in rows if r['arm']==arm and (label=='all' or label==r['language'] or label==f"book:{r['book']}")]
        n=len(selected);bad=[r for r in selected if r['status']=='FAIL'];good=[r for r in selected if r['status']=='OK'];assert [g['attempted'],g['completed'],g['failed']]==[n,len(good),len(bad)]
        for i,b in enumerate(g['bodywise']):
            assert b['reached']==sum(len(r['attempts'])>i for r in selected)
            assert b['failed']==sum(r['status']=='FAIL' and len(r['attempts'])==i+1 for r in selected)
        c=report['contrasts'][key]; transitions=Counter(f"{int(r['original_C5'])}{int(r['null_C5'])}" for r in good)
        assert c['transitions']=={v:transitions[v] for v in ('00','01','10','11')}
        net=sum(int(r['original_C5'])-int(r['null_C5']) for r in good);u=sum(r['original_C5'] for r in bad)
        assert c['bounds_numerators']==[net+u-len(bad),net+u] and c['attempted']==n
    for label,pair in report['paired_failure'].items():
        chosen=[t for t in trials if label=='all' or label==d[t,'DICE24']['language'] or label==f"book:{d[t,'DICE24']['book']}"]
        diff=sum(int(d[t,'DICE24']['status']=='FAIL')-int(d[t,'K0']['status']=='FAIL') for t in chosen)
        assert pair['n']==len(chosen) and pair['difference']==diff/len(chosen)
    return True
