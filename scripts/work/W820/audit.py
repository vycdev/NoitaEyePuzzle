"""Cross-check compact receipts and independently reconstruct local conflicts."""
import csv
from collections import Counter
import itertools as it
import json
from pathlib import Path
import math
import time
from functools import lru_cache

ROOT=Path('results/work/W820')
P=2147483647
A=(27,30,37)


@lru_cache(None)
def load(name):
    return json.loads((ROOT/(name+'.json')).read_text())


def messages():
    names='east1 west1 east2 west2 east3 west3 east4 west4 east5'.split()
    by={k:[] for k in names}
    with Path('data/derived/trigrams.csv').open() as f:
        for record in csv.DictReader(f):
            v=0
            for z in record['digits_base5']:v=5*v+int(z)
            row=by[record['message']]
            assert int(record['index'])==len(row) and int(record['value'])==v
            row.append(v)
    src=json.loads(Path('data/derived/messages.json').read_text())['messages']
    assert all(src[k]['values']==row for k,row in by.items())
    return list(by.values())


def unpack(key,rows):
    deck,reader,frame,mode=key.split('-')
    order=list(range(83))
    for k in range(1,min(82,int(deck[1:]))+1):
        s=234899046*pow(16807,k,P)%P
        r=83-k
        j=sum(2*r*s>=(2*i-1)*P for i in range(1,r+1))
        order[j],order[r]=order[r],order[j]
    assert order[74:]==[r[0] for r in rows]
    start=3 if frame.startswith(('c3','F2')) else 1
    states=[234899046*pow(16807,int(deck[1:])+t+1,P)%P for t in range(136)]
    out=[]
    for msg in rows:
        prev=order[0] if start==1 else 5
        bank=list(order[1:])
        if prev!=order[0]:bank[bank.index(prev)]=order[0]
        events=[]
        for t,g in enumerate(msg[start:]):
            if reader=='SD':
                y=sum(v!=prev for v in order[:order.index(g)])
            else:
                y=bank.index(g)
                bank[y]=prev
                if frame.endswith('U1'):
                    bank=[bank[(j+y+1)%82] for j in range(82)]
            events.append((y,order.index(prev),states[t]))
            prev=g
        out.append(events)
    return out,mode=='R'


def ordinal(s,m,rounded):
    q,v=divmod((m-int(rounded))*s,P)
    return q+int(rounded and 2*v>=P)


@lru_cache(None)
def allocation(lang,chart):
    alpha='ABCDEFGHIJKLMNOPQRSTUVWXYZ'+('ÅÄÖ' if lang else '')+' '
    path=('english_pg5186','finnish_pg7000')[lang]
    counts=Counter(Path(f'data/reference_texts/kalevala_{path}.txt').read_text().upper())
    if chart=='cycle':
        book=(alpha*4)[:82]
    else:
        total=sum(counts[c] for c in alpha)
        mass={c:counts[c]*(82-len(alpha)) for c in alpha}
        top=sorted(alpha,key=lambda c:-(mass[c]%total))
        size={c:1+mass[c]//total for c in alpha}
        for c in top[:82-sum(size.values())]:size[c]+=1
        order=sorted(alpha,key=lambda c:-counts[c])
        if chart=='group':
            book=''.join(c*size[c] for c in order)
        else:
            book=''.join(c for t in range(82) for c in order if size[c]>t)
    return [(alpha.index(c),[i for i,v in enumerate(book) if v==c]) for c in book]


def literals():
    literal=load('literal')
    main=load('main')
    rows=messages()
    out=literal['packets']['eyes']['first_bad_t_by_setting_book']
    local={}
    longest=[]
    maximum=max(map(max,out))
    for i,name in enumerate(literal['settings']):
        streams,rounded=unpack(name,rows)
        for j,(lang,chart,word) in enumerate(literal['books']):
            alloc=allocation(lang,chart)
            for k,events in enumerate(streams):
                stop=out[i*48+j][k]
                for t,(y,x,s) in enumerate(events):
                    letter,group=alloc[y]
                    m=len(group)
                    draw=ordinal(s,m,rounded)
                    shift=ord(word[(letter+x%8)%len(word)])%m
                    predicted=group[(draw+shift)%m]
                    if predicted!=y:
                        assert t==stop
                        if t==maximum:
                            longest.append([i,j,k,x,y,m,draw,shift,predicted])
                        break
                else:raise AssertionError('unexpected complete literal')
        record=main['packets']['eyes']['results'][name]
        for j,q in enumerate(main['q']):
            claims={}
            for y,x,s in it.chain(*streams):
                claims.setdefault((y,x%q),set()).add(s)
            # One conflict suffices to rule out a rank/size pair.
            byrank=[[] for _ in range(82)]
            for (r,h),states in claims.items():
                if len(states)>1:byrank[r].append((h,min(states),max(states)))
            def fails(r,m):
                return any(ordinal(a,m,rounded)!=ordinal(b,m,rounded) for h,a,b in byrank[r])
            min_size=[next((m for m in range(2,57) if not fails(r,m)),83) for r in range(82)]
            for a,result in zip(A,record['tests'][j]):
                assert sum(m>83-a for m in min_size)==result[0]>=a
            if q==16:
                local[name]=[r for r,m in enumerate(min_size) if m>56]
    return dict(longest=longest,singles_q16=local)


def all83():
    status={}
    for pid,entry in load('full')['packets'].items():
        v={key+'/'+str(a):r[3] for key,rows in entry['results'].items() if rows!='barred' for a,r in zip(A,rows)}
        for name in ('defer','tight','joint','price','steady','whole'):
            for key,row in load(name)['packets'].get(pid,{}).get('results',{}).items():
                assert v[key]==-1
                v[key]=row[4]
        if pid=='eyes':
            for key,steps in load('retry')['results'].items():
                assert v[key]==-1
                v[key]=steps[-1][1][4]
            assert len(v)==108 and -1 not in v.values()
        status[pid]=v
    return status


def edge():
    out={}
    for pid,row in load('moduli')['packets'].items():
        detail=load('edge1' if pid=='eyes' else 'edge2')['packets'][pid]
        results=[]
        for j,a in enumerate(A):
            q0,lo,hi=detail['ranges'][j]
            assert q0<=lo<=hi<=83
            stages=Counter()
            for q in range(1,hi+1):
                maybe=row['eligible'][q-1][j]
                if pid=='eyes':
                    assert maybe==[i for i,r in enumerate(row['bounds']) if r[q-1][j]<=a]
                if q<hi:stages['capacity']+=len(row['names'])-len(maybe)
                success=False
                for i in maybe:
                    key=f"{a}/{q}/"+row['names'][i]
                    evidence=detail['results'].get(key,[])
                    if q<lo:
                        assert evidence and evidence[-1][1][4]==0
                        stages[evidence[-1][0]]+=1
                    if q==hi and evidence and evidence[-1][1][4]==1:success=True
                if q==hi:assert success
            if pid=='eyes':
                assert lo==hi
                assert sum(stages.values())==(hi-1)*36
            results.append([lo,hi,stages])
        out[pid]=results
    return out


def phases():
    p=P
    # Certify the cycle independently.
    assert not any(p%i==0 for i in range(2,math.isqrt(P)+1))
    factors=[2,3,3,7,11,31,151,331]
    assert math.prod(factors)==p-1
    assert pow(16807,p-1,p)==1 and all(pow(16807,(p-1)//d,p)!=1 for d in factors)
    f,r=[load('orbit_'+d+'_eyes') for d in ('forward','reverse')]
    for key in ('traces','covered','pages','total','squares_mod_2_64','stages'):assert f[key]==r[key]
    assert f['covered']==p-1 and len(f['traces'])==12
    assert all(v[-1]==0 for rec in f['traces'].values() for v in rec['stages'].values())
    front,back=[load('mixed_'+d) for d in ('forward','reverse')]
    assert set(front)==set(back)==set(map(str,range(9,17)))
    summary={}
    for q,row in front.items():
        assert row['covered']==p-1 and set(row['traces'])==set(f['traces'])
        for key in ('traces','covered','total','sq'):assert row[key]==back[q][key]
        passed=sum(t[0] for t in row['traces'].values())
        lo=min(t[1] for t in row['traces'].values())
        unknown=sum(t[2] for t in row['traces'].values())
        if q=='16':assert passed==sum(sum(v['histogram'][:37]) for v in f['traces'].values())
        assert not unknown and lo>37
        summary[q]=[passed,lo,unknown]
    return summary


if __name__=='__main__':
    start=time.process_time()
    info=dict(local=literals(),full=all83(),edge=edge(),phases=phases())
    info['cpu']=time.process_time()-start
    print(info['cpu'],info['phases'],info['edge']['eyes'],info['local']['longest'][:1])
    (ROOT/'audit.json').write_text(json.dumps(info,separators=(',',':'))+'\n')
