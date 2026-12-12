"""Generate W517 cases using the original W372 source and control routines."""
import running
import samples
import replay517 as audit
from model import (LENGTHS, DEVELOPMENT, FRESH, rng_for, packet_shape, hamming,
                   PACKET_DRAWS, ROOT, write, read, dumps, digest, utc, pin)
from running import emit

OUT = ROOT/'results/work/W517'
BULK = ROOT/'generated/work_W517'


def sources():
    books = samples.load_books()
    assert books == samples.audit_books()
    counts = samples.counts_for(books)
    return books,counts,audit.recount(books,counts)


def proposals(starts, seed):
    head = starts.head(rng_for(*seed,'first-letter'))
    rng = rng_for(*seed,'natural')
    for proposal in range(1,PACKET_DRAWS+1):
        windows,plain = [],[]
        for n in LENGTHS:
            interval,body = starts.window(head,n,windows,rng)
            windows.append(interval)
            plain.append(body)
        yield dict(windows=windows,plain=plain,proposal=proposal,band=list(starts.band))


def generate(books,salt,fresh):
    cases = []
    for language in ['EN','FI']:
        for band in FRESH if fresh else DEVELOPMENT:
            seed = ['W517',salt,language,band.start]
            starts = samples.Starts(books[language],band)
            rng = rng_for(*seed,'seeds')
            order = list(range(6))
            rng.shuffle(order)
            for case in proposals(starts,seed):
                key = [order,case['plain'][0][0]]
                wire = emit(case['plain'],key)
                if samples.full(wire):
                    break
            else:
                raise samples.Exhausted('Full-support cap')
            packet_shape(wire)
            twins = []
            for j in range(2):
                twin = samples.null_wire(wire,[x['wire'] for x in twins],(*seed,'twin',j))
                twins.append(twin)
            case.update(key=key,wire=wire,twins=twins,language=language)
            cases.append(case)
    return cases


def verify_case(case,books):
    lang = case['language']
    samples.check_source(case,books[lang],lang)
    wire,key = case['wire'],case['key']
    assert audit.forward(case['plain'],key)==wire
    assert audit.invert(wire,key)==case['plain']
    assert len(case['twins'])==2 and case['twins'][0]['wire']!=case['twins'][1]['wire']
    return [samples.check_null(wire,t['wire']) for t in case['twins']]


def deck(cases,salt):
    ids = [(i,j) for i in range(4) for j in range(3)]
    rng_for('W517',salt,'order').shuffle(ids)
    wires = [cases[i]['wire'] if j==0 else cases[i]['twins'][j-1]['wire'] for i,j in ids]
    assert len({digest(dumps(w)) for w in wires}) == 12
    return ids,wires
