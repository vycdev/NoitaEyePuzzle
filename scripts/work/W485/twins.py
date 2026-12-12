"""Unprojected measurements on the already sampled legal pairs."""
from clash import bands
from transfer import segments
from seal import rank
from evaluate import *

def cohort_books(lang):
    mid=book(('EN','FI')[lang])
    edge=segments()
    last=bands()
    return dict(rep=[mid]*2,keys=[mid]*2,transfer=[edge[lang],edge[lang+2]],
                clash=[last[lang],last[lang+2]])

def masters(name,lang):
    if name=='rep':
        return [(BASE+1000+i,None) for i in range(lang,1200,2)]
    out=[]
    for shard in range(2):
        p=WORK/f'{name}{shard}.json'
        seal='key' if name=='keys' else name
        assert sha256(p.read_bytes()).hexdigest()==read(OUT/f'{seal}_seal{shard}.json')['rank']['sha256']
        for row in read(p)[lang::2]:
            if name=='keys':
                out.append((row['master'],row['attempts'][0]))
            else: out.append(tuple(row[:2]))
    return out

def generate(lang):
    start=time.monotonic()
    books=cohort_books(lang)
    det=s.Detector(WORK)
    s.WORK=WORK/f'shard{lang}'
    s.WORK.mkdir(exist_ok=True)
    alt=distance_detector()
    out={}
    for name in ('rep','keys','transfer','clash'):
        attempts=[]
        packets=[]
        for i,(master,attempt) in enumerate(masters(name,lang)):
            if time.monotonic()-start>1200: break
            book_i=books[name][i%2]
            if attempt==None:
                t,_,arms=s.twins(book_i,master)
                c=arms[1][0]
            else:
                t=attempt
                base,_=s.tree_source(book_i,s.derive(master,'source'),'P')
                key=s.key(master+100000*t)
                c=circular(base,key)
                assert s.legal(c) and s.legal(circular(s.project(base,s.FULL),key))
            attempts.append(t)
            raw=list(map(list,det(c)))
            assert raw==alt(c)
            if raw: packets.append(rank(c,raw,master,'twin'))
        out[name]=dict(attempts=attempts,hits=packets)
        print(lang,name,len(attempts),time.monotonic()-start,flush=True)
    digest=save(WORK/f'twins{lang}.json',out)
    save(OUT/f'twins_seal{lang}.json',dict(rank=digest,seconds=time.monotonic()-start))

def grade():
    start=time.monotonic()
    det=s.Detector(WORK)
    out={}
    for lang in (0,1):
        p=WORK/f'twins{lang}.json'
        assert sha256(p.read_bytes()).hexdigest()==read(OUT/f'twins_seal{lang}.json')['rank']['sha256']
    for lang in (0,1):
        books=cohort_books(lang)
        for name,data in read(WORK/f'twins{lang}.json').items():
            counts=Counter(packets=len(data['attempts']),hits=len(data['hits']))
            records=[]
            attempt={m:(i,t) for i,((m,_),t) in enumerate(zip(masters(name,lang),data['attempts']))}
            for rec in data['hits']:
                master=rec['master']
                i,t=attempt[master]
                book_i=books[name][i%2]
                base,offs=s.tree_source(book_i,s.derive(master,'source'),'P')
                assert base==restore(book_i,dict(master=master,offsets=offs),[])
                k=s.key(master+100000*t)
                c=s.encode(*k,base)
                assert base==s.decrypt(c,k[1],k[2],k[0])
                assert rank(c,list(map(list,det(c))),master,'twin')==rec
                kind=classify(base,[])
                row,A,G=evaluate(rec,kind,0)
                records.append(row)
                votes=[kind(tuple(r[1:5])) for r in rec['rows'] if r[5]]
                counts['with_paths']+=bool(votes)
                counts['with_false_paths']+='false' in votes
                counts['supported_edges']+=len(votes)
                counts['false_supported_edges']+=votes.count('false')
            out[name+str(lang)]=dict(counts=counts,summary=summarize(records))
    print({k:[v['counts'],v['summary']['counts']] for k,v in out.items()})
    save(OUT/'twins.json',dict(stats=out,seconds=time.monotonic()-start))

if __name__=='__main__':
    if sys.argv[1]=='grade': grade()
    else: generate(int(sys.argv[1]))
