"""Language coverage diagnostic for the lossy arbitrary-replacement relaxation."""
from collections import Counter
import json
import subprocess
from time import monotonic
from main import OUT, TMP, ALPHABET, KEYS, books, eyes
from distance import BROAD


def alphabetic(n):
    return "".join(c for c in n if c.isalpha())


def code(w):
    a,b,c,d=[ALPHABET.index(x)+1 for x in w]
    return ((30*a+b)*30+c)*30+d


def grams(text):
    return [text[i:i+4] for i in range(len(text)-3)]


def coverage(all_books,lengths):
    tally=Counter()
    for book in all_books.values():
        for poem in book:
            tally.update(set(grams(alphabetic(poem))))
    report={}
    for lang,book in all_books.items():
        total=[0]*len(lengths)
        passed=[0]*len(lengths)
        for poem in book:
            s=alphabetic(poem)
            bad=[i for i,w in enumerate(grams(s)) if tally[w]==1]
            for j,width in enumerate(lengths):
                starts=len(s)-width+1
                total[j]+=starts
                blocked=reach=0
                for pos in bad:
                    # A forbidden word at pos rules out starts pos-width+4..pos.
                    stop=min(starts,pos+1)
                    blocked+=max(0,stop-max(reach,pos-width+4))
                    reach=stop
                good=starts-blocked
                # Independently sum lengths of gaps between forbidden starts.
                assert good==sum(max(0,b-a-width+3) for a,b in zip([-1]+bad,bad+[len(s)-3]))
                passed[j]+=good
        report[lang]=dict(total=total,passed=passed)
    return report,sorted(map(code,tally))


def encrypt(text):
    a,b=KEYS[0]
    p=q=prev=66
    y=[]
    for t,c in enumerate(text):
        x=ALPHABET.index(c)
        r=(x+p*(ord(a[t%16])-64)+q*(ord(b[t%14])-64))%83
        if r==prev:
            r=(prev+1)%83
        y.append(r)
        p,q,prev=q,x,r
    return y


def main():
    start=monotonic()
    rows=eyes()[2]
    all_books=dict(books())
    stats,g=coverage(all_books,list(map(len,rows)))
    print(stats,len(g),flush=True)
    codes=[ALPHABET.index(c.upper())+1 if c.isalpha() else 0 for c in ALPHABET]
    jobs=[codes+[len(g)]+g]
    for language in [0,1]:
        S=BROAD if language else [x for x in BROAD if x<68]
        assert len(S)==(54 if language else 39)
        for book in all_books.values():
            for s,row in zip(book,rows):
                jobs.append([language,len(row),len(S),0]+encrypt(s[:len(row)])+S)
        for y in rows:
            jobs.append([language,len(y),len(S),1]+y+S)
    data="".join(" ".join(map(str,row))+"\n" for row in jobs)
    raw=subprocess.check_output([str(TMP/"words")],text=True,input=data)
    result=[list(map(int,r.split())) for r in raw.splitlines()]
    assert len(result)==54
    for j in (0,27):
        assert all(r[:3]==[1,1,0] for r in result[j:j+18])
        print(result[j+18:j+27])
    stats.update(grams=len(g),results=result,seconds=monotonic()-start)
    print(stats["seconds"])
    (OUT/"words.json").write_text(json.dumps(stats)+"\n")


if __name__=="__main__":
    main()
