"""Reproduce the two opening bounds and construct full-packet witnesses."""
import resource
import subprocess
import time
from draws import *

ARITY = [2,3,9]


def lines(command,data):
    raw = subprocess.check_output([BULK/command],input=' '.join(map(str,data)),text=True)
    return iter([list(map(int,row.split())) for row in raw.splitlines()])


def complete(books,lang,band,k,length,s,positions):
    book = books[lang]
    starts = samples.Starts(book,band)
    chosen = {}
    for j,p in enumerate(positions):
        if p<0:
            continue
        for r in band:
            if p<len(book[r]):
                chosen[j] = [r,p,p+LENGTHS[j]]
                break
            p -= len(book[r])
    assert len(chosen)==k
    def body(a):
        return list(book[a[0]][a[1]:a[2]])
    selected = [body(a) for a in chosen.values()]
    h = selected[0][0]
    key = [s,h]
    initial = audit.forward(selected,key)
    assert initial==emit(selected,key)
    assert len(set(bytes(b[:length]) for b in initial))==1
    rng = rng_for('W554','completion',lang,band.start,k)
    row = dict(k=k,length=length,key=key,selected=list(chosen),original=list(chosen.values()),
               prefix=initial[0][:length],proposal=None)
    for proposal in range(1,257):
        windows = chosen.copy()
        try:
            for j,n in enumerate(LENGTHS):
                if j not in chosen:
                    windows[j],_ = starts.window(h,n,list(windows.values()),rng)
        except samples.Exhausted:
            break
        intervals = [windows[j] for j in range(9)]
        p = list(map(body,intervals))
        samples.check_source(dict(windows=intervals,band=list(band),key=key,plain=p),book,lang)
        w = emit(p,key)
        assert w==audit.forward(p,key)
        if samples.full(w):
            packet_shape(w)
            row.update(proposal=proposal,windows=intervals)
            break
    return row


def main():
    start = time.process_time()
    books = samples.load_books()
    assert books==samples.audit_books()
    data = []
    strata = []
    for lang in ['EN','FI']:
        for band in DEVELOPMENT:
            seq = []
            for n in band:
                r = books[lang][n]
                seq.extend([len(r),*r])
            data.extend([len(band),*seq])
            strata.append((lang,band,seq))
    stream = lines('prefix',data)
    report = []
    second = []
    for lang,band,seq in strata:
        curve = [next(stream) for _ in running.ORDERS]
        sizes = curve[-1][1:]
        witnesses = []
        for k,length in zip(ARITY,sizes):
            s,*positions = next(stream)
            witnesses.append(complete(books,lang,band,k,length,s,positions))
        print(lang,band.start,sizes,flush=True)
        report.append(dict(lang=lang,start=band.start,curve=curve,witnesses=witnesses))
        second.extend([len(band),*[n+1 for n in sizes],*seq])
    assert next(stream,None) is None
    stream = lines('reverse',second)
    for r in report:
        for a in reversed(r['curve']):
            assert next(stream)==[a[0],0,0,0]
    assert next(stream,None) is None
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    write(OUT/'prefix.json',dict(cpu=time.process_time()-start,reverse=True,
        child_cpu=usage.ru_utime+usage.ru_stime,records=report))


if __name__=='__main__':
    main()
