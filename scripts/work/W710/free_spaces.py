"""Combine arbitrary space count with arbitrary transposition (counts only)."""
import json
from collections import Counter
from common import C,GEN,P,S,I,H,bind,OUT,book,panels,BOOKS,decks,digest,write,time
from counts import capacities,domains,has_matching

def candidates(text,n,sp):
    # The largest single-letter capacity across the tested cells is seven.
    # Check every source start under that bound, independently in two ways.
    size=64-n
    h=bytearray(sp+1)
    h[sp]=n
    for c in text[:size-1]: h[c]+=1
    counts=Counter()
    for i,c in enumerate(text[size-1:]):
        h[c]+=1
        if max(h)<=7: counts[bytes(h)]+=1
        h[text[i]]-=1
    other=Counter()
    for i in range(len(text)-size+1):
        segment=text[i:i+size]
        row=bytes([segment.count(a) for a in range(sp)]+[n])
        if max(row)<=7: other[row]+=1
    assert counts==other
    return counts

def local(by,r):
    # r[k] is the set of starts with capacity at least k. Nested row sets.
    peaks=[bin(v).count('1') for v in r]
    before=[]
    after=[]
    possible={}
    for s,values in enumerate(by[:len(r)]):
        total=kept=0
        for row,k in values.items():
            if max(row)>=len(r): continue
            total+=k
            fits=all(sum(x>=i for x in row)<=n for i,n in enumerate(peaks) if i)
            assert fits==has_matching(tuple(sorted(r[x] for x in row if x)))
            if fits:
                possible[row]=k
                kept+=k
        before.append(total)
        after.append(kept)
    return possible,dict(max_only=before,matching=after,distinct=len(possible))

supported=bind(C.CDLL(str(GEN/'count_blocks.dylib')),'supported',[I,S,I,S,I,S,I,I,P],H)

def expand(kept):
    return b''.join(h*m for h,m in kept.items())

def join(left,right,domain):
    a=expand(left)
    b=expand(right)
    size=len(next(iter(left or right),b''))
    raw=sum(left.values())*sum(right.values())
    if not raw: return dict(raw=0,nonempty=0,kept=0,cap=False)
    cap=2000000
    buf=(C.c_uint64*cap)()
    limits=bytes(max(j for j,v in enumerate(row) if v) for row in domain)
    n=supported(size,a,len(a)//size,b,len(b)//size,limits,len(limits),cap,buf)
    print('nonempty',n,flush=True)
    if n>cap: return dict(raw=raw,nonempty=n,cap=True)
    kept=0
    for v in buf[:n]:
        i,j=(v>>32)*size,(v&0xffffffff)*size
        options=tuple(sorted(domain[x][y] for x,y in zip(a[i:i+size],b[j:j+size]) if x or y))
        assert not options or options[0]
        kept+=int(has_matching(options))
    return dict(raw=raw,nonempty=n,kept=kept,cap=False)

def main():
    start=time.monotonic()
    prior=json.loads((OUT/'counts.json').read_text())
    assert max(max(int(k) for k in c) for rec in prior['eye'].values() for c in rec['caps'])==7
    ws,_=panels()
    report={}
    for lang in BOOKS:
        sp=len(BOOKS[lang][1])
        text=book(lang)[0].replace(bytes([sp]),b'')
        by=[candidates(text,s,sp) for s in range(8)]
        print(lang,[sum(q.values()) for q in by],flush=True)
        for name,d in decks().items():
            for f,both in ws.items():
                tag=f'{name}-c{f}'
                l,r=[capacities(d,w,-1 if f==1 else 5) for w in both]
                assert digest(l+r)==prior['eye'][tag]['capacity_sha']
                rows=domains(l,r)
                left,a=local(by,[v[0] for v in rows])
                right,b=local(by,rows[0])
                corners=[(i,j) for i,row in enumerate(rows) for j,y in enumerate(row)
                         if not y and (not i or rows[i-1][j]) and (not j or row[j-1])]
                print(tag,a,b,corners,flush=True)
                j=join(left,right,rows)
                report[lang+'-'+tag]=dict(letters=len(text),local=[a,b],forbidden=corners,joint=j)
                print(j,flush=True)
    write('free_spaces.json',dict(eye=report,seconds=time.monotonic()-start))

if __name__=='__main__':
    main()
