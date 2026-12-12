"""Integrity checks for the W485 regenerated files, source/key schedule and receipts."""
from twins import cohort_books
from challenge import queries
from common import *

def check(work,seal):
    a=read(OUT/(seal+'.json'))['rank']
    path=WORK/(work+'.json')
    assert a['bytes']==path.stat().st_size
    assert a['sha256']==sha256(path.read_bytes()).hexdigest()
    return read(path)

def cases(language):
    books=cohort_books(language)
    primary=read(OUT/'primary.json')['data']['plant']
    for r in primary[language::2]:
        yield books['rep'][0],r['master'],0,[r['attempt']],None
    for shard in range(2):
        data=read(OUT/f'challenge{shard}.json')['rows']
        for i,a,b,n,r,z,flags in data[language::2]:
            e=queries[i//12]
            mark=e[:2] if i//6%2==0 else e[2:]
            yield books['rep'][0],BASE+10000+i,a,[b],mark
    controls=check('twins'+str(language),'twins_seal'+str(language))
    for name in ('rep','keys','transfer','clash'):
        schedule=[]
        if name=='rep':
            full=check('rep','rep_seal')
            schedule=[(r['master'],None) for r in full[language::2]]
        else:
            for shard in range(2):
                seal='key' if name=='keys' else name
                full=check(name+str(shard),seal+'_seal'+str(shard))
                for r in full[language::2]:
                    schedule.append((r['master'],r['attempts']) if name=='keys' else (r[0],[r[1]]))
        assert len(schedule)==len(controls[name]['attempts'])
        for i,((master,t),u) in enumerate(zip(schedule,controls[name]['attempts'])):
            if t==None: t=[u]
            assert t[0]==u
            yield books[name][i%2],master,0,t,None

def verify(language):
    start=time.monotonic()
    sources=set()
    keys=set()
    rejected=0
    check('rank','seal')
    for corpus,master,a,attempts,mark in cases(language):
        assert (master-BASE)%2==language
        for offset in range(a+1):
            seed=master+100000*offset
            assert seed not in sources
            sources.add(seed)
            base,_=s.tree_source(corpus,s.derive(seed,'source'),'P')
            text=s.graph_copy(base,s.FULL)
            if mark:
                assert (text[mark[0]][mark[1]]!=26)==(offset==a)
        for h,t in enumerate(attempts):
            for retry in range(t+1):
                keymaster=master+3000*h+100000*retry
                assert keymaster not in keys
                keys.add(keymaster)
                key=s.key(keymaster)
                valid=s.legal(s.encode(*key,text)) and s.legal(s.encode(*key,base))
                assert valid==(retry==t)
                rejected+=int(not valid)
    assert len(keys)-rejected==13944
    info=dict(lang=language,sources_including_retries=len(sources),rejected_keys=rejected,
              accepted=len(keys)-rejected,seconds=time.monotonic()-start)
    save(OUT/f'verify{language}.json',info)
    print(info)

if __name__=='__main__': verify(int(sys.argv[1]))
