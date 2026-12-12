"""Audit equality of the nine variable factors on the sealed tie only."""
from fractions import Fraction
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import once


def main():
    if not __debug__:
        raise RuntimeError('Assertions required')
    gate,counts,tables,info = once.preflight()
    out = once.OUT
    seal = out/'sealed.json'
    assert once.pin(seal)==gate.read(out/'seal.json')['output']
    before = gate.read(out/'start.json')['checks']
    assert all(before[k]==v for k,v in info.items())
    assert once.pin(Path(once.__file__))==before['driver']
    wire,_,_ = once.framing()
    assert gate.digest(gate.dumps(wire))==before['wire']
    result = gate.read(seal)
    assert result['offer'] is None
    keys = result['winners']
    assert len({s for s,h in keys})==1 and len(keys)==result['distinct']
    reference = None
    records = []
    for key in keys:
        text = gate.audit.invert(wire,key)
        tails = [b[1:] for b in text]
        if reference is None:
            reference = tails
        assert tails==reference
        row = dict(head=key[1],matches=[],products={})
        for lang,(size,freq,ctx) in tables.items():
            score = gate.audit.score(text,tables[lang])
            assert score<=result['best']
            if score==result['best']:
                row['matches'].append(lang)
            p = Fraction(1)
            for b in text:
                q = bytes(b[:4])
                if max(q)>=size:
                    p *= Fraction(1,10**9)
                else:
                    p *= Fraction(freq[q]+1,ctx[q[:3]]+size)
            row['products'][lang] = str(p)
        records.append(row)
    common = [lang for lang in tables if all(lang in r['matches'] for r in records)
              and len({r['products'][lang] for r in records})==1]
    receipt = dict(utc=gate.utc(),output=once.pin(seal),common_exact=common,rows=records)
    gate.write(out/'tie.json',receipt)
    print(receipt)


if __name__=='__main__':
    main()
