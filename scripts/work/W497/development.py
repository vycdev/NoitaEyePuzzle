from draws import *
import time


def main():
    start = time.process_time()
    books,counts,tables = sources()
    trained = running.tables_for(counts)
    # A walk through every label, with the reset 66 also revisited internally.
    walk = [[(66+i)%83 for i in range(n)] for n in LENGTHS]
    packet_shape(walk)
    for k in ([0,0,0],[81,81,28],[41,0,17]):
        assert emit(audit.invert(walk,k),k)==walk
    checks = 0
    for p in range(83):
        for s in range(82):
            for x in range(82):
                r = (x+s)%82
                y = r+(r>=p)
                assert audit.CHART[p][r]==y and (y-(y>p)-s)%82==x
                checks += 1
    cases = generate(books,'development',False)
    summary = []
    for case in cases:
        lengths = verify_case(case,books)
        record = dict(key=case['key'],language=case['language'],proposal=case['proposal'],
                      distances=lengths,results=[])
        for w in [case['wire']]+[t['wire'] for t in case['twins']]:
            out = running.solve(w,trained)
            audit.verify(w,out,tables)
            if w==case['wire']:
                assert out['minimum']==0 and out['shortlisted']==29
            record['results'].append({k:out[k] for k in ['minimum','shortlisted','winners','cpu']})
        print(record,flush=True)
        summary.append(record)
    w = [b[:] for b in cases[0]['wire']]
    w[0][1] = 66
    try:
        running.solve(w,trained)
    except ValueError as ex:
        assert 'double' in str(ex)
    else:
        raise AssertionError('accepted double')
    w = [b[:] for b in cases[0]['wire']]
    for c in range(83):
        if c in w[0][:3]:
            continue
        w[0][1] = c
        if samples.full(w):
            break
    altered = running.solve(w,trained)
    audit.verify(w,altered,tables)
    assert altered['offer']['key'][:2]==cases[0]['key'][:2]
    assert altered['offer']['text'][0][1]!=cases[0]['plain'][0][1]
    # Flat tables tie 26 distinct EN heads on the natural English plant.
    tied = running.solve(cases[0]['wire'],running.tables_for({'EN':[],'FI':[]}))
    assert tied['offer'] is None and len(tied['winners'])==26
    write(OUT/'development.json',dict(cases=summary,checks=checks,tie=len(tied['winners']),
          mutation=c,changed_min=altered['minimum'],counts=digest(dumps(counts)),
          cpu=time.process_time()-start))


if __name__=='__main__':
    main()
