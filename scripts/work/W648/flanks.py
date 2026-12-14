"""Extend verified joint cores. Offsets in working paths are zero-based payload inclusive."""
import json,time
from itertools import product
from collections import Counter
from functools import lru_cache
from joint import options
from replay import load,lines,flag
from screen import OUT,code,pair
from gaps import WORDS


@lru_cache(None)
def flank(s,reset):
    return [t[0].lower()+t[1:] if s=='ITSE' and not reset else t for t in options(s)]


def extend(row,core,before,reset=False):
    path,words=core
    x=''.join(words)
    y=[r for a,b in path for r in row[a:b+1]]
    assert code(x)==code(y)
    group=['SAI','ITSE','SANELEMAHAN'] if before else ['MUTT','EI','MUISTA','MUUTAMIA']
    left,right=(0,path[0][0]) if before else (path[-1][1]+1,len(row))
    hits=[]
    def visit(i,start,strings,p):
        if i==len(group):
            text=(strings+list(words)) if before else (list(words)+strings)
            locations=(p+list(path)) if before else (list(path)+p)
            xx=''.join(text)
            yy=[r for a,b in locations for r in row[a:b+1]]
            expected=flag(xx.upper())
            if reset:
                expected=expected[:len(text[0])]+'I'+expected[len(text[0])+1:]
            assert expected==xx
            assert code(xx)==code(yy) and pair(xx,yy)[0]==len(xx)
            cut=sum(map(len,text[:3 if before else 4]))
            hits.append((text,locations,sum(t in xx[:cut] for t in xx[cut:])))
            return
        w=group[i]
        end=right-2*(len(group)-1-i)
        partial=x+''.join(strings)
        tape=y+[r for a,b in p for r in row[a:b+1]]
        # Filter candidate starts by the first token if bound.
        initial=flank(w,reset)[0][0]
        for a in range(start,end-1):
            if initial in partial and row[a]!=tape[partial.index(initial)]:
                continue
            for t in flank(w,reset):
                b=a+len(t)
                if b<=end and code(partial+t)==code(tape+row[a:b]):
                    visit(i+1,b,strings+[t],p+[(a,b-1)])
    visit(0,left,[],[])
    return hits


def necessary(row,core,before):
    # Independent relaxation. Check only first/last positions of the
    # flank words against each other and against every core letter.
    path,words=core
    ends=([('SI',3),('iE',4),('SN',11)] if before
          else [('MT',4),('EI',2),('MA',6),('MA',8)])
    lo,hi=(0,path[0][0]) if before else (path[-1][1]+1,len(row))
    base=[(c,row[a+i]) for (a,b),t in zip(path,words) for i,c in enumerate(t)]
    def walk(k,end,known):
        if k<0:
            return True
        chars,width=ends[k]
        for j in range(end-1,lo+2*k,-1):
            for i in range(max(lo+2*k,j-width+1),j):
                tails = chars[1]
                if width in (4,8,11) and chars!='iE' and j-i>=2:
                    tails += chars[1].lower()
                for first,last in product('iI' if chars=='iE' else chars[0],tails):
                    new=[(first,row[i]),(last,row[j])]
                    if all((t==u)==(a==b) for t,a in new for u,b in known+new):
                        if walk(k-1,i,known+new):
                            return True
        return False
    return walk(len(ends)-1,hi,base)


def plant(before):
    ws=(['SAI','ITSE','SANELEMAHAN']+WORDS if before else
        WORDS+['MUTT','EI','MUISTA','MUUTAMIA'])
    x=flag(''.join(ws))
    tape=list(code(x))
    row=[]
    p=[]
    strings=[]
    for i,w in enumerate(ws):
        row.append(70+i)
        p.append((len(row),len(row)+len(w)-1))
        row.extend(tape[:len(w)])
        strings.append(x[:len(w)])
        tape=tape[len(w):]
        x=x[len(w):]
    core=(p[-7:],strings[-7:]) if before else (p[:7],strings[:7])
    assert necessary(row,core,before)
    assert any(q==p and f>=4 for t,q,f in extend(row,core,before))
    row[p[0][0] if before else p[-1][0]]=82
    assert not any(q==p for t,q,f in extend(row,core,before))


def main():
    start=time.perf_counter()
    src=lines()
    assert src[2984]==['SAI','ITSE','SANELEMAHAN']
    assert src[2987]==['MUTT','EI','MUISTA','MUUTAMIA']
    assert [len(w) for w in src[2984]+src[2987]]==[3,4,11,4,2,6,8]
    for w in ('SNN','MAA','MTT'):
        assert flag(w)[-1].islower()
    assert 'SNn' in flank('SANELEMAHAN',False) and 'MAa' in flank('MUUTAMIA',False)
    cores=json.loads((OUT/'joint.json').read_text())
    out={}
    for before in (True,False):
        plant(before)
        for name,row in load().items():
            stats=Counter()
            witness=None
            for core in cores[name]['hits']:
                stats['cores']+=1
                possible=necessary(row,core,before)
                hits=extend(row,core,before)
                alt=extend(row,core,before,True) if before else []
                stats['reset_exact']+=len(alt)
                assert possible or not (hits or alt)
                stats['endpoint_pass']+=possible
                stats['exact']+=len(hits)
                for t,p,f in hits:
                    if f>=4:
                        stats['eligible']+=1
                        if not witness:
                            witness=[t,p,f]
            key=str(2984 if before else 2985)+name
            print(key,stats,flush=True)
            out[key]=dict(stats=stats,witness=witness)
    out['seconds']=time.perf_counter()-start
    (OUT/'flanks.json').write_text(json.dumps(out,ensure_ascii=False)+'\n')


if __name__=='__main__':
    main()
