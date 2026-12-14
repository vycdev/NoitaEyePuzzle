"""Audit each maximal projection, using a separate book parser."""
from prepare import *
from replay import source
from itertools import groupby

def main():
    wire=read_eyes()
    records=[]
    sections=list(source())
    rows=(TMP/'log').read_text().splitlines()
    checks=(TMP/'recheck').read_text().splitlines()
    assert len(rows)==len(checks)==18
    for i,(line,check) in enumerate(zip(rows,checks)):
        direction,h,n,r,start,*s=line.split()
        d=int(direction)
        length=int(h)
        assert i%2==d and len(s)==length
        p,a,b=map(int,check.split())
        assert p==length and a and b
        words=sections[int(r)-1]
        tape=[]
        for w in words:
            for vowel,g in groupby(w,lambda c:c in V):
                if vowel:
                    tape.append(''.join(g))
        if d:
            tape=[s[::-1] for s in tape[::-1]]
        fragments=[(i,c) for i,t in enumerate(tape) for c in t]
        o=int(start)
        for t in s:
            part=fragments[o:o+len(t)]
            assert len(set(i for i,c in part))==1
            assert ''.join(c for i,c in part)==''.join(V[int(v)-1] for v in t)
            o+=len(t)
        y=wire[i//2][::-1 if d else 1]
        assert all(y[j]!=y[k] or s[j]==s[k] for j in range(length) for k in range(j))
        assert length<len(y)
        records.append(dict(name=NAMES[i//2],backward=d,runo=int(r),offset=int(start),
                            length=length,path=s,visits=int(n),opposite_yes=a,opposite_no=b))
    (OUT/'paths.json').write_text(json.dumps(records,indent=1)+'\n')
    print(sum(z['visits'] for z in records))

if __name__=='__main__':
    main()
