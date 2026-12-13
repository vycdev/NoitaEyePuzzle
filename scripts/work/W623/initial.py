"""Initial-letter ambiguity with the coefficients certified by C."""
from windows import *
from collections import defaultdict, Counter
import certificate
from fractions import Fraction


def head_scores(plain,tables):
    out=[]
    tails=[b[1:] for b in plain]
    for lang,n in running.PALETTES.items():
        fixed=[running.term(q,n,tables[lang]) for b in tails
               for q in zip(b,b[1:],b[2:],b[3:])]
        for h in range(29):
            extra=[running.term((h,*b[:3]),n,tables[lang]) for b in tails]
            out.append((running.math.fsum(fixed+extra)/1000,h,lang))
    top=max(out)[0]
    return sorted({h for score,h,l in out if score==top})


def confirm(plain,pair,wire,tables,replay,args):
    choices=head_scores(plain,tables)
    scores=[]
    tails=[bytes(b[1:]) for b in plain]
    for table in args:
        num,den=certificate.likelihood(tails,table)
        for h in range(29):
            a,b=certificate.likelihood([bytes([h])+s[:3] for s in tails],table)
            scores.append((Fraction(num*a,den*b),h))
    top=max(scores)[0]
    exact=sorted({h for v,h in scores if v==top})
    out=running.solve(wire,tables)
    audit.verify(wire,out,replay)
    assert out['winners']==[[*pair,h] for h in choices]
    return dict(choices=choices,rational=exact,truth=plain[0][0],key=pair,
                agreement=exact==choices,wire=digest(dumps(wire)))


def adversary(starts,lang,tables,replay,args):
    groups=defaultdict(list)
    size=running.PALETTES[lang]
    for n in starts.band:
        s=starts.runos[n]
        for i in range(len(s)-97):
            groups[s[i:i+4]].append((n,i))
    tried=0
    for word,places in sorted(groups.items()):
        if len(places)<9: continue
        scores=[running.term((h,*word[1:]),size,tables[lang]) for h in range(29)]
        if scores.count(max(scores))<2:continue
        tried+=1
        windows=[]
        for l in sorted(LENGTHS,reverse=True):
            for n,i in places:
                if i+l>len(starts.runos[n]):continue
                if all(n!=m or j>=i+l or i>=k for m,j,k in windows):
                    windows.append((n,i,i+l))
                    break
            else:break
        if len(windows)!=9:continue
        windows.sort(key=lambda t:LENGTHS.index(t[2]-t[1]))
        plain=[list(starts.runos[n][i:j]) for n,i,j in windows]
        if len(head_scores(plain,tables))<2:continue
        for pair in KEYS:
            wire=emit(plain,(*pair,word[0]))
            if samples.full(wire):
                x=confirm(plain,pair,wire,tables,replay,args)
                return dict(tried=tried,witness=x,windows=windows)
    return dict(tried=tried,witness=None)


def main():
    start=time.process_time()
    books,counts,replay=sources()
    args=list(certificate.arguments(books))
    tables=running.tables_for(counts)
    report={}
    for lang in ['EN','FI']:
        for band in DEVELOPMENT:
            name=lang+str(band.start)
            starts=samples.Starts(books[lang],band)
            examples=[]
            totals=Counter()
            for rep in range(4096):
                seed=['W623','head-risk',name,rep]
                rng=rng_for(*seed,'seeds')
                pair=rng.choice(running.A),rng.randint(1,8)
                try:
                    for case in proposals(starts,seed):
                        plain=case['plain']
                        h=plain[0][0]
                        wire=emit(plain,(*pair,h))
                        if samples.full(wire):break
                    else:
                        totals['support']+=1
                        continue
                except samples.Exhausted:
                    totals['sampling']+=1
                    continue
                choices=head_scores(plain,tables)
                label='abstain' if len(choices)>1 else 'exact' if choices[0]==h else 'wrong'
                if label=='abstain' or not totals[label]:
                    checked=confirm(plain,pair,wire,tables,replay,args)
                    examples.append(dict(rep=rep,result=checked))
                totals[label]+=1
            adv=adversary(starts,lang,tables,replay,args)
            print(name,totals,adv,flush=True)
            report[name]=dict(totals=dict(totals),examples=examples,adversary=adv)
    write(OUT/'initial.json',dict(cpu=time.process_time()-start,results=report))


if __name__=='__main__':main()
