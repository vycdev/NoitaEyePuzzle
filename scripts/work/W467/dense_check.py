"""Fresh packet audit and attribution by density."""
from evaluate import *

def replay(book):
    w,original=read(book)
    rest=original[216:]
    draw('density',book,'roots').shuffle(rest)
    extra=[]
    for r in range(1,17):
        first=0
        acc=0
        for i,word in enumerate(w.get(r,[])):
            acc+=len(word)
            if acc>=136:
                extra.append([r,first,i+1]);first=i+1;acc=0
    draw('density',book,'extra').shuffle(extra)
    roots=(rest+extra)[:216]
    assert roots==load(R/'rates.json')['roots'][book]
    used={(r,j) for r,l,h in original[:216] for j in range(l,h)}
    for r,l,h in roots:
        for i in range(l,h):
            assert (r,i) not in used
            used.add((r,i))
    return w,roots

def law_for_group(fr,signs):
    # Literal flips of actual pair tokens at fixed test sites.
    assert list(map(list,(pair[0] for pair in signs)))==fr
    return sum(passes([s[bits[i//2]] for i,s in enumerate(signs)]) for bits in product([0,1],repeat=3))

def main():
    start=time.monotonic()
    for binary in ['fit','check']:
        seal=load(R/f'dense_{binary}.json')
        assert sha(G/'dense.json')==seal['input'] and sha(G/f'dense_{binary}.json')==seal['sha']
    assert sha(G/'dense_fit.json')==sha(G/'dense_check.json')
    fits=load(G/'dense_fit.json')
    key=load(G/'dense_key.json')
    flat=load(G/'dense.json')
    tapes=dict(zip(map(tuple,key['index']),flat))
    assert len(tapes)==len(fits)==2880
    for book in ['EN','FI','GR']:
        w,roots=replay(book)
        for tag,rec in key['records'].items():
            if tag[:2]==book:check_packet(tag,rec,w,roots,tapes,int(tag.split('.')[1]))
        print(book,time.monotonic()-start,flush=True)
    stats=defaultdict(Counter)
    details=[]
    for (tag,mode,profile,arm),seq,record in zip(key['index'],flat,fits):
        rec=key['records'][tag]
        assert set(chain.from_iterable(seq))==set(range(83))
        for f in record[1:]:
            if f:check_fit(seq,f)
        fit=record[1 if profile=='clean' else 2]
        s=stats['.'.join([tag[:2],tag.split('.')[1],mode,profile])]
        if not fit:
            s['unknown_'+arm]+=1
            continue
        s[arm]+=fit['call']
        details.append([tag,mode,profile,arm,record[0],fit['menu'],fit['admit'],fit['roles'],fit['fr'],fit['p'],fit['g'],int(fit['call'])])
        if arm!='plant':continue
        if profile=='omit' and record[1]:s['intact_fit']+=record[1]['call']
        true=[[rec['names'][c+str(i)] for i in range(3)] for c in 'AB']
        roles=[fit['roles'][:3],fit['roles'][3:]]
        exact=list(map(set,true))==list(map(set,roles))
        visible=set(chain.from_iterable(true))<=set(x for i in TRAIN for x in seq[i][24:])
        oracle=passes(support(seq,true))
        s['visible']+=visible
        s['oracle']+=oracle
        s['ceiling']+=visible and oracle
        s['exact']+=exact
        s['supported']+=exact and fit['call']
        s['unique']+=fit['admit']==1
        signs=[]
        for i in TEST:
            loc=[p for p,x,k in rec['plans'][i]['sites']['plant'] if k>=0]
            t=seq[i][:]
            for x,y in zip(loc[::2],loc[1::2]):t[x],t[y]=t[y],t[x]
            signs.append([counts(seq[i][24:],*roles),counts(t[24:],*roles)])
        s['paired_calls_of_192']+=law_for_group(fit['fr'],signs)
    print(time.monotonic()-start)
    for k,v in sorted(stats.items()):print(k,dict(v))
    (R/'dense_summary.json').write_text(json.dumps(dict(seconds=time.monotonic()-start,stats=stats),sort_keys=True)+'\n')
    (R/'dense_tickets.json').write_text(json.dumps(sorted(details),separators=(',',':'))+'\n')
if __name__=='__main__':main()
