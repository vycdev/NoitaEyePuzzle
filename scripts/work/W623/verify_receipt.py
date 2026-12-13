"""Read-only replay of the frozen receipt, comparing canonical JSON bytes."""
import gate
import certificate
import restrictions
from draws import *


def verify():
    books,counts,replay=sources()
    assert read(OUT/'freeze.json')['pins']==gate.freeze_data(counts)
    assert read(OUT/'start.json')['freeze']==pin(OUT/'freeze.json')
    flags=read(OUT/'reading.json')
    assert flags['seal']==pin(OUT/'seal.json')
    seal=read(OUT/'seal.json')
    assert seal['outputs']==pin(OUT/'sealed.json')
    assert seal['commitment']==pin(OUT/'commitment.json')
    commitment=read(OUT/'commitment.json')
    salt=read(OUT/'reveal.json')['salt']
    recreated=generate(books,salt,True)
    ids,wires=deck(recreated,salt)
    gate.checked(dict(salt=salt,cases=recreated,ids=ids),commitment['answers'])
    gate.checked(wires,commitment['wires'])
    outputs=read(OUT/'sealed.json')
    result=gate.grade(recreated,ids,wires,outputs,flags['flags'],books,replay)
    result['certificates']=certificate.certify(
        wires,outputs,[None if j else recreated[i] for i,j in ids],books)
    assert all(c['exact_agreement'] for c in result['certificates'])
    result['source_heads']=restrictions.check(recreated,books,True)
    result['aliases']=[[p for p in running.PAIRS if emit(c['plain'],(*p,c['key'][2]))==c['wire']]
                       for c in recreated]
    result['plants']=[{k:c[k] for k in ('language','key','proposal','windows')}
                       for c in recreated]
    result['twin_attempts']=[[t['proposal'] for t in c['twins']] for c in recreated]
    saved=read(OUT/'grade.json')
    diff=sorted(k for k in result if saved[k]!=result[k])
    print('Python equality differences',diff)
    assert diff==['aliases']
    assert saved['aliases']==[[list(p) for p in row] for row in result['aliases']]
    assert dumps(result)==(OUT/'grade.json').read_bytes()
    print('Byte-identical grade',digest(dumps(result)))
    return dict(utc=utc(),python_difference=diff,canonical_bytes_equal=True,
                grade=pin(OUT/'grade.json'),script=pin(running.Path(__file__)),
                passed=result['passed'],credit=result['credit'])


if __name__=='__main__':
    receipt=verify()
    if not (OUT/'verification.json').exists():
        write(OUT/'verification.json',receipt)
