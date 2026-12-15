"""Small explicit alternative spelling books with the correction table unchanged."""
from collections import Counter
import json

from common import OUT, cpu, frames, verify, write
from grouping import group
from practice import english, planted
from terminal import cases


def exceptions():
    bykey={}
    for b in (0,1):
        info=json.loads((OUT/f'terminal_natural_{b}.json').read_text())
        for data in info['cases']:
            for t in data['trials']:
                if t['status']!='EMPTY':
                    key=data['seed'],t['panel'],t['sign']
                    bykey.setdefault(key,[]).append(t['status'])
    return bykey


def variations(book, alt, last, d, g):
    letters,tags,profiles=book
    t,a,s,o,h=last
    b=profiles[letters[s]][0]
    use=sum(profiles[letters[q]][0]==b and letters[r]==letters[o] for _,_,q,r,_ in alt)
    if use==1:
        changed=list(profiles)
        replacement=list(profiles[letters[o]])
        replacement[1+b]=(tags[a]-d[t]-g[h])%3
        changed[letters[o]]=tuple(replacement)
        yield 'letter_H', (letters,tags,changed)
    fixed={j:(profiles[letters[j]],tags[j]) for e in alt for j in e[1:4]}
    for mode in ('final_tag','rank_H','flip_and_H'):
        partial=fixed.copy()
        if mode=='final_tag':
            v=(d[t]+g[h]+profiles[letters[o]][1+b])%3
            partial[a]=(partial[a][0],v)
        else:
            bit=b
            if mode=='flip_and_H':
                bit^=1
                profile,v=partial[s]
                partial[s]=((bit,profile[1],profile[2]),v)
            profile,v=partial[o]
            replacement=list(profile)
            replacement[1+bit]=(tags[a]-d[t]-g[h])%3
            partial[o]=(tuple(replacement),v)
        if all((partial[i][1]-d[k]-g[x]-partial[r][0][1+partial[q][0][0]])%3==0
               for k,i,q,r,x in alt):
            candidate=group(partial,82)
            if candidate:
                yield mode,candidate


def main():
    start=cpu()
    books,bases=english(),frames.decks()
    check=exceptions()
    results=[]
    for seed in sorted({k[0] for k in check}):
        info,packet,ev,d,book=planted(seed-792000,books,bases)
        letters,tags,profiles=book
        g={}
        for t,a,s,o,h in ev:
            b=profiles[letters[s]][0]
            value=(tags[a]-d[t]-profiles[letters[o]][1+b])%3
            assert g.setdefault(h,value)==value
        assert len(g)==83
        for row,variant,alt,_ in cases(*packet,ev,book,d):
            key=seed,row['panel'],row['sign']
            if key not in check:
                continue
            assert len(check[key])==2
            last,=[e for old,e in zip(ev,alt) if old!=e]
            reason='unexplained'
            for mode,new in variations(book,alt,last,d,g):
                assert verify(new,alt,d,variant,g)==83
                reason=mode
                break
            results.append(dict(seed=seed,walks=check[key],witness=reason,**row))
        assert cpu()-start<12
    assert len(results)==len(check)
    print(Counter((z['witness'],z['walks'][0]) for z in results))
    write('explain.json',dict(cpu=cpu()-start,cases=results))


if __name__=='__main__':
    main()
