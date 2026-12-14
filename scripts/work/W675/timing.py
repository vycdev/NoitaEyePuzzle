"""Generate table input for the two timing and site-order decoders."""
from itertools import product
import screen as s
import replay as r

DIR=s.ROOT/'generated/work_W675'
FREQ=['ETAOINSHRDLCUMWFGYPBVKJXQZ','AINTESLOKÄUMVRJHYPDÖGFBWCÅQXZ']

def ranks(book, mapped):
    letters = book.strip()
    other = FREQ[len(book)==30]
    assert sorted(other)==sorted(letters)
    for x,y in product((False,True),repeat=2):
        u = ' '+letters if x else letters+' '
        v = ' '+other if y else other+' '
        for a,b in [(u,v),(v,u)]:
            p = bytes(b.index(c) for c in a)
            for start in range(2):
                for src in (s.I,s.D,mapped):
                    yield bytes(src[j+start] for j in p)

def variants(src,audit):
    qs = list(map(bytes,src))
    yield 'raw',qs
    invs = [bytes(q.index(j) for j in range(83)) if audit else s.inverse(q) for q in qs]
    yield 'scatter',invs
    for name,d in [('cumI',s.I),('cumD',s.D)]:
        row = []
        for q,iv in zip(qs,invs):
            if audit:
                d = bytes(v for j,v in sorted(zip(iv,d)))
            else:
                d = bytes(d[i] for i in q)
            row.append(d)
        yield name,row

def frequency_classes(sched,book,kind,qs,audit):
    order = FREQ[len(book)==30]
    newbook = order+' ' if book[0]!=' ' else ' '+order
    if audit:
        return [qs[book.index(c)] for c in newbook]
    groups = s.class_xgak.PARTITIONS[kind]
    rows = [qs[book.index(c)] for c in 'MAS']
    return [rows[x] for x in s.class_xgak.class_map(newbook,groups[:2]+[groups[2]+' ÅÄÖ'])]

def timing(audit):
    source = r.banks if audit else s.primary
    for (sched,book,kind),slots,qs in source():
        tag = sched+'_'+str(len(book))+'_'+('first' if book.startswith(' ') else 'last')
        if kind=='rankNext' and book[0]!=' ':
            for name,acts in variants(qs,audit):
                # Full next shuffle needed to map one-based frequency ranks.
                if audit:
                    length=len(book)
                    for key,state in r.schedules():
                        if key==sched:
                            src=r.shuffled(state(length,82*length))
                            break
                else:
                    src=list(s.rows(sched,[s.I]*(len(book)+1)))[-1]
                assert bytes(slots)==bytes(src[:len(book)])
                yield tag+'_'+name,2,acts,list(ranks(book,src))
        if kind=='raw':
            continue
        if kind in ('held','tail','distinct'):
            yield tag+'_'+kind,0,qs,[bytes(len(book))]
        else:
            yield tag+'_'+kind,1,qs,[bytes(slots)]
            if kind.startswith('Q_'):
                new = frequency_classes(sched,book,kind,qs,audit)
                for after in range(2):
                    yield tag+'_'+kind+'_freq'+str(after),after,new,[bytes(slots)]

def write(path,factory,audit):
    data = r.inputs()[0] if audit else s.messages()[0]
    with path.open('w') as f:
        print(*s.D,file=f)
        for msg in data:
            print(len(msg),*msg,file=f)
        for tag,mode,acts,readers in factory(audit):
            print(tag,mode,len(acts),len(readers),file=f)
            for q in acts:
                print(*q,file=f)
            for row in readers:
                print(*row,file=f)

def generate(name,factory):
    for audit in (False,True):
        write(DIR/(name+str(int(audit))+'.in'),factory,audit)
    one=(DIR/(name+'0.in')).read_bytes()
    assert one==(DIR/(name+'1.in')).read_bytes()
    print(name,len(one),s.sha(one))

if __name__=='__main__':
    generate('timing',timing)
