"""One-letter changes. All start positions and replacement letters, with multiplicity."""
import subprocess
import time
from prepare import books, GEN, KEYWORDS, save, core


if __name__=='__main__':
    for a,text in books().items():
        (GEN/('EN' if a==27 else 'FI')).write_bytes(text)
    with (GEN/'named').open('wb') as f:
        for key in KEYWORDS:
            for n,abc in core.A_SET.items():
                order = core.alphabet(n,key)
                for spread in range(2):
                    for ch in abc:
                        j = order.index(ch)
                        f.write(bytes([1+(82*j//n if spread else j)]))
    start = time.monotonic()
    proc = subprocess.Popen(['./returns'],cwd=GEN,stdout=subprocess.PIPE,text=True)
    records,info = [],[]
    for line in proc.stdout:
        print(line.strip(),flush=True)
        typ,*values = line.split()
        if typ=='test':
            tests = list(map(int,values))
        elif typ=='book':
            info.append(list(map(int,values)))
        else:
            *fields,l,r = values
            a,k,s,n,*hist,distinct,settings,checks = map(int,fields)
            assert len(hist)==4 and checks==4*sum(hist)
            records.append(dict(language=a,key=KEYWORDS[k],spread=s,trials=n,first=hist,distinct=distinct,
                settings_with_hits=settings,checks=checks,cumulative=[float(l),float(r)]))
    assert proc.wait()==0 and len(records)==32
    save('returns',dict(controls=tests,books=info,cells=records,elapsed=time.monotonic()-start))
