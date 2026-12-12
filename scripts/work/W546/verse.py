"""Finite calibration via bitsets of within-runo letter starts."""
import json
import re
import unicodedata
from pathlib import Path
from time import perf_counter
from trial import A, LABEL, LENGTHS, MENU, OUT, decode, encode, legal, replay, stream

LENS = [n-1 for n in LENGTHS]
OFFSET = sum(LENS[:4])
assert LENS[4]==135==max(LENS) and LENS.count(135)==1
READ = set(A[:30]+A[-15:])
BOOKS = [('english_pg5186',r'RUNE [IVXL]+\.',2,'EPILOGUE'),
         ('finnish_pg7000',r' +\S+ runo',1,'*** END OF THE PROJECT GUTENBERG EBOOK')]


def runos(book,pattern,skip,end):
    lines=unicodedata.normalize('NFC',Path('data/reference_texts/kalevala_'+book+'.txt').read_text()).splitlines()
    ix=[i for i,t in enumerate(lines) if re.fullmatch(pattern,t)]
    assert len(ix)==50
    ix.append(next(i for i,t in enumerate(lines) if i>ix[-1] and t.startswith(end)))
    for a,b in zip(ix,ix[1:]):
        if skip==2:
            assert lines[a+1].isupper()
        text=''.join(c for line in lines[a+skip:b] if line!='BOOK II'
                     for c in line.upper() if c.isalpha())
        assert set(text)<=set(A[:29]+'ÈÉ') and len(text)>=1018
        yield text


def bits(x):
    return bin(x).count('1')


def masks(text):
    # A set bit j means the runo has that rank or difference at j.
    chars=[0]*83
    diff=[0]*83
    prev=None
    for j,c in enumerate(text):
        v=A.find(c)
        if v>=0:
            chars[v]|=1<<j
            if prev is not None:
                diff[(v-prev)%83]|=1<<j
            prev=v
        else:
            prev=None
    return chars,diff


def valid(chars,n,size):
    ok=(1<<(size-n+1))-1
    bad=((1<<size)-1)^sum(chars)
    if bad:
        for i in range(n):
            ok&=~(bad>>i)
    return ok


def legal_starts(k,chars,diff,sizes,ok):
    start=0
    for n in sizes:
        ok&=~(chars[(66+k[0])%83]>>start)
        for t in range(1,n):
            ok&=~(diff[(k[t]-k[t-1])%83]>>(start+t))
        start+=n
    return ok


def replay_start(text,start,sizes,j,keys,wire_ok,ties):
    off=start
    flag=True
    for n in sizes:
        s=text[off:off+n]
        cipher=encode([50,66],s,keys[j])
        assert decode(cipher,keys[j])==s
        flag &= legal(cipher[2:])
        if n==135:
            for i,h in enumerate(keys):
                if i!=j:
                    assert (set(decode(cipher,h))<=READ)==bool(ties[i]&(1<<start))
        off+=n
    assert flag==bool(wire_ok&(1<<start))


def main():
    before=perf_counter()
    keys=[stream(m,135) for m in MENU]
    alt=[replay(m,135) for m in MENU]
    report={}
    for book in BOOKS:
        results={n:{l:[0]*5 for l in LABEL} for n in (135,1018)}
        nchecks=0
        total=0
        for text in runos(*book):
            total+=len(text)
            chars,diff=masks(text)
            ok={n:valid(chars,n,len(text)) for n in results}
            good=[sum(chars[x] for x in range(29) if A[(x+d)%83] in READ) for d in range(83)]
            for j,k in enumerate(keys):
                rivals={}
                for i,h in enumerate(keys):
                    if i==j:
                        continue
                    v=ok[135]
                    for t in range(135):
                        v&=good[(h[t]-k[t])%83]>>t
                        if not v:
                            break
                    rivals[i]=v
                for n,sizes,pad in [(135,[135],0),(1018,LENS,OFFSET)]:
                    clean=legal_starts(k,chars,diff,sizes,ok[n])
                    ties={i:(v>>pad)&ok[n] for i,v in rivals.items()}
                    any_tie=0
                    for v in ties.values():
                        any_tie|=v
                    row=results[n][LABEL[j]]
                    for col,num in enumerate([len(text)-n+1,bits(ok[n]),bits(clean),
                                              bits(any_tie),bits(clean&any_tie)]):
                        row[col]+=num
                    for v in set([ok[n],clean,any_tie,any_tie&clean]+list(ties.values()))-{0}:
                        for start in {(v&-v).bit_length()-1,v.bit_length()-1}:
                            replay_start(text,start,sizes,j,alt,clean,ties)
                            nchecks+=1
        report[book[0]]=dict(letters=total,checks=nchecks,counts=results)
        print(book[0],total,nchecks,results)
    (OUT/'verse.json').write_text(json.dumps(report,indent=2)+'\n')
    print(perf_counter()-before)


if __name__=='__main__':
    main()
