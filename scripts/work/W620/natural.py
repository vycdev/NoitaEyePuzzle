"""Rejection draws exactly as originally specified, and conditionally pooled draws."""
from check import *
import subprocess


def all_starts(book,rows):
    args=[]
    for row in rows:
        mode,i=row['mode'],row['i']
        b=book[i]
        for n,c in zip(SIZES,row['legal']):
            args.extend(map(str,[n,c,len(b)]))
            args.extend(str(x) for pair in plan(n,(mode,1,0)) for x in pair)
            args.append(b.hex())
    out=subprocess.check_output([BULK/'census','emit'],input=' '.join(args),text=True)
    starts={}
    lines=iter(out.splitlines())
    for row in rows:
        key=row['mode'],row['i']
        starts[key]=[list(map(int,next(lines).split())) for n in SIZES]
        assert list(map(len,starts[key]))==row['legal']
    assert next(lines,None) is None
    return starts


def evaluate(selected,mode,book,tab,independent):
    a=mode,1,0
    exclude={i for i,j in selected}
    bit=sum(1<<i for i in exclude)
    wires=[]
    for n,(i,j) in zip(SIZES,selected):
        p=book[i][j:j+n]
        w=encode(p,a)
        assert legal(list(w)) and other(w,a)==p
        wires.append(w)
    scores=recount(wires)
    vals=[]
    for arm in MENU:
        ps=[decode(w,arm) for w in wires]
        vals.append(hits(ps,tab,bit))
        check=0
        for p in ps:
            s=render(p).upper()
            for j in range(len(s)-5):
                if independent.get(s[j:j+6],set())-exclude:
                    check+=1
        assert vals[-1]==check
        assert scores[MENU.index(arm)]==max(map(score,ps))
    truth=vals.pop(MENU.index(a))
    return [scores.count(135),truth,max(vals)]


def main():
    before=time.monotonic()
    t=json.loads((OUT/'plants.json').read_text())
    out={}
    for lang,book in audit_books().items():
        starts=all_starts(book,t[lang]['rows'])
        tab={}
        independent={}
        for i,b in book.items():
            for gram in words6(b):
                tab[gram]=tab.get(gram,0)|(1<<i)
            s=render(b)
            for x in range(len(b)-5):
                independent.setdefault(s[x:x+6],set()).add(i)
        for mode in ('len','sum'):
            direct=[]
            for i,b in book.items():
                legal_at=starts[mode,i]
                if not all(legal_at) and not (i==1 and lang=='EN' and mode=='len'):
                    continue
                g=rng(lang+'-'+mode,i)
                draws=[]
                chosen=[]
                for n,available in zip(SIZES,legal_at):
                    for step in range(1,100001):
                        j=g.randrange(len(b)-n+1)
                        if j in available:
                            chosen.append((i,j))
                            draws.append(step)
                            break
                    else:
                        draws.append(-1)
                        break
                values=evaluate(chosen,mode,book,tab,independent) if len(chosen)==9 else []
                direct.append([i,draws,values])
            pools=[[(i,j) for i in book for j in starts[mode,i][p]] for p in range(9)]
            samples=[]
            if all(pools):
                for rep in range(24):
                    g=rng('pool-'+lang+'-'+mode,rep)
                    selected=[g.choice(pool) for pool in pools]
                    samples.append(evaluate(selected,mode,book,tab,independent))
            sizes=list(map(len,pools))
            out[lang+mode]=dict(sizes=sizes,direct=direct,samples=samples)
            print(lang,mode,sizes,len(direct),len(samples),time.monotonic()-before)
    out['seconds']=time.monotonic()-before
    (OUT/'natural.json').write_text(json.dumps(out)+'\n')


if __name__=='__main__':
    main()
