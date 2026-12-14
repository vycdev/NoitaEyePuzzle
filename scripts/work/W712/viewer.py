"""CardCreator operations. No RNG is passed to the actual standard shuffle.
Only the views and setup are literal here. All shuffle engines are diagnostic.
"""
import collections
import itertools
import json
import time
from history import R,save
from recording import args
from deal import LABELS,eyes,compare,positions,swap,more,S
from streams import PM,CRT,setup

SPEC=dict(viewer=['setup','expand CSV in input order','standard shuffle','standard shuffle',
                  'push in array order with 2 Randomf per sprite',
                  'Next: back, 2 Randomf, pop, append','Prev: inverse with 2 Randomf',
                  'reload: clear stacks, reread CSV, repeat without setup'],
          pile=['setup','9 clicks, each a Random(0,size-1) then Randomf rotation, no erase'],
          viewer_models=['CRT-mod','CRT-reject','PM-R','PM-T'],
          directions=['up','down'], align=['S before setup','S after setup'],
          markers=['count','state','next ten if continued'],
          pm_trace=['state','low','high','value'],crt_trace=['state','bits16..30','width','j or null for rejection'])


def audit_deck(n,pairs,deck):
    assert deck==positions(n,pairs)
    assert swap(deck.copy(),reversed(pairs))==list(range(n))
    # Reconstruct each slot by following its ancestry backwards.
    for slot,label in enumerate(deck):
        x=slot
        for a,b in reversed(pairs):
            if a==x:
                x=b
            elif x==b:
                x=a
        assert label==x


def display(deck,pm,undo):
    def jitter():
        # One pair, no assumption about x/y argument evaluation order.
        pm.real(-10.,10.)
        pm.real(-10.,10.)
    down=[]
    up=[]
    for card in deck:
        jitter()
        down.append(card)
    loaded=pm.marker()
    for _ in range(9):
        x=down[-1]
        jitter()
        down.pop()
        up.append(x)
    assert up==deck[:-10:-1] and down==deck[:-9]
    result=dict(loaded=loaded,nine=pm.marker(),pop=up.copy(),residual=down.copy())
    if undo:
        for i in range(10):
            if up:
                jitter()
                down.append(up.pop())
            assert down==deck[:min(len(deck),len(deck)-8+i)]
        assert not up and down==deck
        result['after_undo']=pm.marker()
    return result


def compare_reference(j,pairs,deck,pop,c0,controls):
    cmp={}
    for law in ('R','T'):
        w=controls[law]
        ref=w['82']
        # j-by-time is only a comparison, never equality of ranges for an upward pass.
        target=[v for x,v in ref['draws']]
        cmp[law]=dict(j_by_time=compare(j,target),
                      index_pairs=compare(pairs,[(82-i,v) for i,v in enumerate(target)]),
                      residual_vs_D9=compare(deck[:74],w['9']['deck'][:74]),
                      residual_vs_full=compare(deck[:74],ref['deck'][:74]),
                      full=compare(deck,ref['deck']))
    return dict(reference=cmp,slots=compare(deck[-9:],c0),pop=compare(pop,c0))


def viewer(arg,kind,direction,c0,controls):
    pm=PM(arg)
    crt=CRT(arg)
    timers=setup(pm)
    initial=pm.marker()
    assert arg%2147483647==S or pm.s==S
    engine=crt if kind.startswith('CRT') else pm
    runs=[]
    for call in range(2):
        deck=LABELS.copy()
        pairs=[]
        stages=[]
        for iteration in range(2):
            start=engine.marker()
            order=list(range(1,83))
            if direction=='down':
                order.reverse()
            tr=[]
            for i in order:
                j=crt.index(i+1,kind=='CRT-reject') if engine is crt else pm.integer(0,i,kind[-1])
                deck[i],deck[j]=deck[j],deck[i]
                tr.append((i,j))
            pairs.extend(tr)
            audit_deck(83,pairs,deck)
            js=[j for _,j in tr]
            cmp=compare_reference(js,tr,deck,deck[:-10:-1],c0,controls)
            stages.append(dict(start=start,finish=engine.marker(),indices=js,deck=deck.copy(),comparison=cmp))
        actual=display(deck,pm,call==0)
        assert actual['pop']==deck[74:][::-1]
        assert actual['residual']+actual['pop'][::-1]==deck
        assert actual['loaded'][0]==(2+202*call+166+(164*(call+1) if engine is pm else 0))
        assert actual['nine'][0]==actual['loaded'][0]+18
        runs.append(dict(passes=stages,**actual))
    return dict(model=kind,direction=direction,argument=arg,timers=timers,start=initial,runs=runs,
                crt=crt.trace,pm=pm.trace)


def pile(arg,n,c0):
    pm=PM(arg)
    timers=setup(pm)
    pack=list(range(n))
    hand=[]
    for _ in range(9):
        hand.append(pack[pm.integer(0,n-1)])
        pm.real(-3.141596,3.14145)
    assert pack==list(range(n)) and pm.n==20
    # Fixed schedule, every other output starting at the third.
    assert hand==[int(n*(x*4.656612875e-10)) for x in more(arg,20)[2::2]]
    return dict(size=n,argument=arg,timers=timers,clicks=hand,finish=pm.marker(),trace=pm.trace,
                returned=compare(hand,c0),identity_tail=compare(pack[-9:],c0) if n==83 else None)


def compact(rows,key):
    pool=[]
    for row in rows:
        t=row[key]
        if t not in pool:
            pool.append(t)
        row[key]=pool.index(t)
    return pool


def main():
    c0,_=eyes()
    controls=json.loads((R/'deal.json').read_text())['controls']
    rows=[]
    for n,kind,d in itertools.product((0,2),SPEC['viewer_models'],SPEC['directions']):
        for a in args(n)[:2 if kind.startswith('CRT') else 1]:
            row=viewer(a,kind,d,c0,controls)
            row['setup_to_undo']=n
            rows.append(row)
    pm=compact(rows,'pm')
    crt=compact(rows,'crt')
    aliases=collections.defaultdict(list)
    for k,row in enumerate(rows):
        tails=[r['pop'] for r in row['runs']]
        aliases[tuple(tails[0])].append(k)
        print(k,row['argument'],row['model'],row['direction'],tails[0],
              [r['passes'][-1]['finish'][0] for r in row['runs']])
    coins=[pile(args(n)[0],width,c0) for n in (0,2) for width in (5,83)]
    print('coin',[(p['clicks'],p['finish'][1]) for p in coins])
    print('distinct first hands',len(aliases),'traces',len(pm),len(crt))
    for stage in (0,1):
        for run in (0,1):
            print('run,pass',run,stage,[
                collections.Counter(r['runs'][run]['passes'][stage]['comparison'][view]['equal'] for r in rows)
                for view in ('slots','pop')])
    save(R/'viewer.json',dict(spec=SPEC,rows=rows,pm_traces=pm,crt_traces=crt,
                              first_hand_groups=list(aliases.values()),coins=coins))


if __name__=='__main__':
    start=time.monotonic()
    main()
    print('elapsed',time.monotonic()-start)
