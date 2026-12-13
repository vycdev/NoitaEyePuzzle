"""Independent check of every one-to-one token and legal position."""
from collections import Counter
import json,time,hashlib
from common import OUT,lit,rep

def verify(lang):
    tic=time.monotonic()
    poems,sizes=rep.corpus(lang)
    strings=list(poems)
    decode={c:c for c in sizes}
    while len(decode)<83:
        pairs=Counter()
        for row in strings[:16]:
            pairs.update(zip(row,row[1:]))
        _,a,b,x,y=min((-n,decode[x],decode[y],x,y) for (x,y),n in pairs.items()
                      if decode[x]+decode[y] not in decode.values())
        symbol=chr(0xe000+len(decode))
        decode[symbol]=a+b
        strings=[s.replace(x+y,symbol) for s in strings]
    rows,vocab,index=lit.dictionary(lang)
    assert sorted(decode.values())==vocab
    total=0
    for i,s in enumerate(strings[16:]):
        assert [decode[x] for x in s]==rows[i]
        # All windows lie between consecutive forbidden equal-token edges.
        cuts=[0]+[j for j in range(1,len(s)) if s[j]==s[j-1]]+[len(s)]
        for n in rep.L:
            starts=[k for a,b in zip(cuts,cuts[1:]) for k in range(a,b-n+2)]
            assert starts[::-1]==index[i,n-1]
            total+=len(starts)
    return dict(seconds=time.monotonic()-tic,starts=total,tokens=sum(map(len,rows)),vocab=vocab,
                runos=[len(s) for s in poems])
if __name__=='__main__':
    out={lang:verify(lang) for lang in ['EN','FI']}
    (OUT/'tokens.json').write_text(json.dumps(out,indent=1)+'\n')
