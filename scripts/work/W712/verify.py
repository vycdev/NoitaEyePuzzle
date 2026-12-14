"""Reconcile raw clocks, index sequences, and caller outputs across all receipts."""
import collections
import hashlib
import json
from pathlib import Path
import time
from history import R,G,save,NAMES
from deal import S,A,P,ref,compare,eyes


def get(name):
    return json.loads((R/(name+'.json')).read_text())


def independent(tr,seed,kind):
    # Replay PM states by exponent, CRT via affine powers, without advancing a generator.
    m=1<<32
    for d,(s,*entry) in enumerate(tr,1):
        if kind=='PM':
            assert s==seed*pow(A,d,P)%P
        else:
            power=214013**d
            assert s==(power*seed+2531011*((power-1)//214012))%m
            assert entry[0]==(s//65536)%32768


def extra(marker,seed,kind,controls):
    count,s,xs=marker
    for k,t in enumerate([s]+xs,count):
        if kind=='PM':
            assert t==seed*pow(A,k,P)%P
        else:
            h=214013**k
            assert t==(h*seed+((h-1)//214012)*2531011)%(1<<32)
    return [int(n) for n,row in controls['R'].items() if [s]+xs==[row['stop']]+[x[0] for x in row['next10']]]


def run():
    data=get('viewer')
    controls=get('deal')['controls']
    c0,_=eyes()
    allrows={}
    def sample(name,indices,values,marker,seed):
        row=dict(choices=indices,returned=values,match=compare(values[:9],c0),
                 matches_stop=extra(marker,seed,'PM',controls))
        for law,ctrl in controls.items():
            row[law]=compare(indices,[j for x,j in ctrl['83']['draws']][:len(indices)])
        allrows[name]=row
    for num,row in enumerate(data['rows']):
        seed=row['argument']
        pm=data['pm_traces'][row['pm']]
        crt=data['crt_traces'][row['crt']]
        independent(pm,seed,'PM')
        independent(crt,seed,'CRT')
        kind='CRT' if crt else 'PM'
        for call,run in enumerate(row['runs']):
            deck=list(range(83))
            for stage,part in enumerate(run['passes']):
                start=part['start'][0]
                finish=part['finish'][0]
                tr=(crt or pm)[start:finish]
                extra(part['start'],seed,kind,controls)
                extra(part['finish'],seed,kind,controls)
                assert [z[-1] for z in tr if z[-1] is not None]==part['indices']
                # Reconstruct the physical permutation using insertion into a new active sequence.
                if row['direction']=='down':
                    pool=deck.copy()
                    pile=[]
                    for j in part['indices']:
                        x=pool[j]
                        pool[j]=pool[-1]
                        pool.pop()
                        pile.insert(0,x)
                    deck=pool+pile
                else:
                    prefix=deck[:1]
                    for x,j in zip(deck[1:],part['indices']):
                        if j<len(prefix):
                            prefix.append(prefix[j])
                            prefix[j]=x
                        else:
                            prefix.append(x)
                    deck=prefix
                assert deck==part['deck']
            assert deck==run['residual']+run['pop'][::-1]
            assert deck[74:]!=c0 and run['pop']!=c0
            clocks={key:extra(run[key],seed,'PM',controls)
                    for key in ('loaded','nine','after_undo') if key in run}
            allrows[f'viewer_{num}_{call}']=clocks
    for i,coin in enumerate(data['coins']):
        tr=coin['trace']
        independent(tr,coin['argument'],'PM')
        sample(f'coin_{i}',[z[-1] for z in tr[2::2]],coin['clicks'],coin['finish'],coin['argument'])
    palette=get('palette')
    for i,room in enumerate(palette['rooms']):
        independent(room['draws'],S,'PM')
        sample(f'room_{i}',[z[-1] for z in room['draws']],room['visible'],room['end'],S)
    for i,r in enumerate(palette['stripes']):
        seed=S*pow(A,-r['undo'],P)%P
        independent(r['trace'],seed,'PM')
        for k in ('first','second'):
            q=r[k]
            choices=[z[-1]-z[1] for z in r['trace'][q['start'][0]:q['finish'][0]] if type(z[1])==int]
            sample(f'stripe_{i}_{k}',choices,q['visible'],q['finish'],seed)
    assert not any(v.get('matches_stop') or v.get('nine') for v in allrows.values())
    save(R/'verification.json',allrows)
    apps=[get(name) for name in NAMES]
    blobs=set().union(*(set(d['blobs']) for d in apps))
    linked=[row for r in get('linked')['records'].values() for row in r.values()]
    print('app blobs',len(blobs),sum((G/b).stat().st_size for b in blobs))
    print('with linked',len(blobs|{r[0] for r in linked}),'linked',len(linked))
    print('comparisons',len(allrows))
    print('total',sum(len(r['rows']) for r in apps))
    # No staging. Check actual files in the exact owned output directory.
    sizes=[p.stat().st_size for p in R.iterdir() if p.is_file()]
    print('results',len(sizes),max(sizes),sum(sizes))
    assert max(sizes)<1024**2 and sum(sizes)<5*1024**2


if __name__=='__main__':
    start=time.monotonic()
    run()
    print('elapsed',time.monotonic()-start)
