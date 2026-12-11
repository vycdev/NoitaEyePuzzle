"""Reconstruct the paired crossover. Check all fitted roles and suffix references."""
from verify import *

def third_bank(book):
    w,first=read(book)
    bank=first[216:]
    draw('density',book,'roots').shuffle(bank)
    extra=[]
    for r in range(1,17):
        cursor=0
        start=0
        for i,s in enumerate(w.get(r,[])):
            cursor+=len(s)
            if cursor>=136:
                extra.append([r,start,i+1]);cursor=0;start=i+1
    draw('density',book,'extra').shuffle(extra)
    bank.extend(extra)
    assert bank[:216]==load(R/'rates.json')['roots'][book]
    assert bank[216:432]==load(R/'cross_draw.json')['info'][book]['roots']
    occupied=set()
    for r,i,j in first[:216]+bank[:432]:
        for position in range(i,j):
            assert (r,position) not in occupied
            occupied.add((r,position))
    return w,bank[216:432]

def main():
    start=time.monotonic()
    for binary in ['fit','check']:
        seal=load(R/f'cross_{binary}.json')
        assert seal['input']==sha(G/'cross.json') and seal['sha']==sha(G/f'cross_{binary}.json')
    assert sha(G/'cross_fit.json')==sha(G/'cross_check.json')
    key=load(G/'cross_key.json')
    flat=load(G/'cross.json')
    fits=load(G/'cross_fit.json')
    tapes=dict(zip(map(tuple,key['index']),flat))
    predictions=dict(zip(map(tuple,key['index']),fits))
    assert len(tapes)==len(predictions)==5760
    for book in ('EN','FI','GR'):
        w,roots=third_bank(book)
        for rate in (6,11):
            diag={(tag,mode,profile,arm):t for (tag,a,b,mode,profile,arm),t in tapes.items() if a==b==rate}
            for tag,recs in key['records'].items():
                if tag[:2]!=book:continue
                for field in ('names','banks','trial','roots','signs'):
                    assert recs['6'][field]==recs['11'][field]
                check_packet(tag,recs[str(rate)],w,roots,diag,rate,'cross')
        print(book,time.monotonic()-start,flush=True)
    by_cell=defaultdict(Counter)
    paired=defaultdict(dict)
    for (tag,a,b,mode,profile,arm),t in tapes.items():
        fields=mode,profile,arm
        tr=tapes[(tag,a,a)+fields]
        te=tapes[(tag,b,b)+fields]
        assert all(t[i]==(tr[i] if i in TRAIN else te[i]) for i in range(9))
        assert all(x[:24]==y[:24] for x,y in zip(tr,te))
        assert set(chain.from_iterable(t))==set(range(83))
        pred=predictions[(tag,a,b)+fields]
        before=predictions[(tag,a,a)+fields]
        assert pred[0]==before[0]
        for x,y in zip(pred[1:],before[1:]):
            if x is None:
                assert y is None
            else:
                assert all(x[k]==y[k] for k in ['roles','menu','matched','unused','admit'])
                check_fit(t,x)
        fit=pred[1 if profile=='clean' else 2]
        group='.'.join([tag[:2],mode,profile,str(a),str(b)])
        s=by_cell[group]
        if fit is None:s['unknown_'+arm]+=1
        else:s[arm]+=fit['call']
        if arm!='plant':continue
        names=key['records'][tag][str(a)]['names']
        true=[{names[x+str(j)] for j in range(3)} for x in 'AB']
        visible=set.union(*true)<=set(x for i in TRAIN for x in t[i][24:])
        fr=[counts(t[i][24:],*true) for i in TEST]
        active=sum(f!=r for f,r in fr)
        rank=sum(sum((1-2*v)*(f-r) for (f,r),v in zip(fr,bits))>=sum(f-r for f,r in fr)
                 for bits in product([0,1],repeat=6))
        oracle=rank<=3 and sum(map(sum,fr))>=12 and sum(f>r for f,r in fr)>=2
        if profile=='clean':assert rank==2**(6-active)
        s['visible']+=visible
        s['oracle']+=oracle
        s['ceiling']+=visible and oracle
        ok=None if fit is None else [set(fit['roles'][:3]),set(fit['roles'][3:])]==true
        if ok:assert oracle==fit['call']
        s['exact']+=bool(ok)
        s['supported']+=bool(ok and oracle)
        paired[tag,mode,profile][a,b]=('?' if ok is None else str(int(ok and oracle)))
    patterns=defaultdict(Counter)
    rows={}
    for (tag,mode,profile),v in sorted(paired.items()):
        code=''.join(v[a,b] for a,b in [(6,6),(11,6),(6,11),(11,11)])
        rows['.'.join([tag,mode,profile])]=code
        patterns[mode+'.'+profile][code]+=1
    for name in sorted(patterns):
        mode,profile=name.split('.')
        print(name,patterns[name])
        for a,b in [(6,6),(11,6),(6,11),(11,11)]:
            v=[by_cell['.'.join([book,mode,profile,str(a),str(b)])] for book in ('EN','FI','GR')]
            print(a,b,[s['supported'] for s in v], [s['unknown_plant'] for s in v],
                  [sum(s[k] for s in v) for k in ['visible','oracle','ceiling','exact','cluster']])
    out=dict(seconds=time.monotonic()-start,stats=by_cell,patterns=patterns,rows=rows)
    (R/'cross_summary.json').write_text(json.dumps(out,separators=(',',':'),sort_keys=True)+'\n')

if __name__=='__main__':main()
