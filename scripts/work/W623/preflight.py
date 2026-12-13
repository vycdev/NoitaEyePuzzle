"""Reconcile diagnostics and independently certify the known development deck."""
import gate
import check
from draws import *
import certificate


if __name__=='__main__':
    check.verify()
    assert gate.HERE==running.Path(__file__).resolve().parent
    books,counts,replay=sources()
    cases=generate(books,'development',False)
    dev=read(OUT/'development.json')
    ids,wires=deck(cases,'development')
    outputs=[dev['cases'][i]['results'][j] for i,j in ids]
    results=certificate.certify(wires,outputs,[None if j else cases[i] for i,j in ids],books)
    assert all(x['exact_agreement'] for x in results)
    print("Rational development replay passed")
    write(OUT/'preflight.json',dict(utc=utc(),checked=len(results),rational=True,
                                   exact_trail_counts=404,settings=407))
