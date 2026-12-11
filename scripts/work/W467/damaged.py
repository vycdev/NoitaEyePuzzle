"""Supply W445 omissions with a paired, genuine ordinary-letter negative."""
from score import send,hold,sha
from draw import *
from verify import check_fit,counts
import subprocess

def cases():
    source=m.load(G/'key.json')
    k=m.load(G/'placements.json')
    previous=dict(zip(map(tuple,k['index']),m.load(G/'natural.json')))
    cards=[]
    missing=[]
    names={}
    for book in ('EN','FI','GR'):
        w,_=m.load_words(book) if book!='GR' else (sources(book)[0],None)
        for tag,witness in k['witness'].items():
            if tag[:2]!=book:continue
            roots=source['records'][tag]['roots']
            envs=[w[r][lo:hi] for r,lo,hi in roots]
            tapes,rec=attempt(envs,'natural',tag,witness['trial'])
            assert rec['names']==witness['names']
            names[tag]=rec['names']
            banks=witness['fresh']['banks']
            alias=witness['fresh']['assignment']
            decode={z:c for c,bank in banks.items() for z in bank}
            decode.update({rec['names'][x]:c for x,c in alias.items()})
            for mode in ('reset','stagger'):
                old=previous[tag,'fresh',mode,'natural']
                assert tapes[mode,'clean','plant']==previous[tag,'fresh',mode,'plant']
                natural=[t[:] for t in old]
                plant=tapes[mode,'omit','plant']
                ok=True
                for i,kth in rec['damage'].items():
                    draw=rng('damaged',tag,mode,i)
                    t=natural[i]
                    x=rec['plans'][i]['marks'][kth//2][2+kth%2]
                    z=rec['names'][x]
                    p=draw.choice([j for j,v in enumerate(t) if v==z])
                    bank=banks[alias[x]]
                    allowed=[v for v in bank if v not in t[p-1:p+2]]
                    if not allowed:
                        missing.append((tag,mode,i,x))
                        ok=False
                        break
                    t[p]=draw.choice(allowed)
                if not ok:continue
                for i,t in enumerate(natural):
                    assert t[0]==66 and [decode[z] for z in t[1:]]==list(''.join(envs[i])[:len(t)-1])
                    assert all(t.count(z)==plant[i].count(z) for z in rec['names'].values())
                    assert t[:24]==old[i][:24] and sum(a!=b for a,b in zip(t,old[i]))==int(i in rec['damage'])
                    assert all(a!=b for a,b in zip(t,t[1:]))
                assert set(chain.from_iterable(natural))==set(range(83))
                cards.extend([((tag,mode,'natural'),natural),((tag,mode,'plant'),plant)])
    rng('damaged','tickets').shuffle(cards)
    dump(G/'damaged.json',[t for label,t in cards])
    dump(G/'damaged_key.json',dict(index=[label for label,t in cards],missing=missing,names=names))
    print(len(cards),len(missing),flush=True)

def score(binary):
    start=time.monotonic()
    inp=G/'damaged.json'
    rows=[]
    with subprocess.Popen([G/binary],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
        for t in m.load(inp):
            x=send(proc,[t[i][24:] for i in TRAIN])
            assert len(x)==21
            row=hold([t[i][24:] for i in TEST],x[11:])
            check_fit(t,json.loads(json.dumps(row)))
            rows.append(row)
        proc.stdin.close()
        assert proc.wait()==0
    out=G/f'damaged_{binary}.json'
    dump(out,rows)
    dump(R/f'damaged_{binary}.json',dict(input=sha(inp),out=sha(out),seconds=time.monotonic()-start))

def grade():
    assert sha(G/'damaged_fit.json')==sha(G/'damaged_check.json')
    key=m.load(G/'damaged_key.json')
    stats={}
    compact=[]
    for (tag,mode,arm),fit in zip(key['index'],m.load(G/'damaged_fit.json')):
        row=stats.setdefault(tag[:2]+'.'+mode+'.'+arm,Counter())
        row['total']+=1
        row['calls']+=fit['call']
        compact.append([tag,mode,arm,fit['roles'],fit['admit'],fit['menu'],fit['fr'],fit['p'],fit['g']])
        if arm=='plant':
            labels=key['names'][tag]
            exact=[set(fit['roles'][:3]),set(fit['roles'][3:])]==[{labels[x] for x in role} for role in (m.A,m.B)]
            row['exact']+=exact
            row['supported']+=exact and fit['call']
    print(stats)
    dump(R/'damaged.json',dict(stats=stats,missing=key['missing'],tickets=compact))
if __name__=='__main__':
    cmd=sys.argv[1]
    if cmd=='cases':cases()
    elif cmd=='grade':grade()
    else:score(cmd)
