"""Export the four-class fit and verify serialized decisions against held-out scores."""
import hashlib
import json
import struct
import sys
import time
from collections import Counter
from packets import OUT, BULK, L, bins, parameters, rng, design, emit, save
from balanced import TYPES, apportion
from composite import sample
from five_means import evaluate, raw_model


def main(lang):
    start = time.perf_counter()
    name = 'composite-'+lang
    receipt = json.loads((OUT/(name+'.json')).read_text())
    target = receipt['results']['means']
    data = (BULK/(name+'-means.bin')).read_bytes()
    assert hashlib.sha256(data).hexdigest()==target['sha256']
    ref = iter(struct.unpack('<28672d',data)[12288:])
    texts,par = parameters(lang)
    train = {}
    for arm in TYPES:
        tag = f'{lang}-composite-fit-{arm}'
        values,cell = sample(tag,texts[:14],par,2048,False)
        assert cell==receipt['cells'][tag]
        train[arm] = values[0]
    params = raw_model(train,target['threshold'])
    model = json.loads(json.dumps(dict(lengths=L,arms=TYPES,**{lang:params})))
    errors = []
    calls = []
    for arm in TYPES:
        tag = f'{lang}-composite-test-{arm}'
        cell = receipt['cells'][tag]
        digest = hashlib.sha256()
        n = count = 0
        for i in range(cell['attempts']):
            r = rng(tag,i)
            words,banks = design(r,texts[14:],'scaled' if arm=='apportioned' else arm,par)
            if arm=='apportioned':
                freq = Counter(''.join(words))
                banks = [apportion(w,freq,sum(b.values())) for w,b in zip(words,banks)]
            wires = [emit(r,w,b) for w,b in zip(words,banks)]
            blob = b''.join(wires)
            digest.update(blob)
            if len(set(blob))==83:
                value,label = evaluate(model,lang,list(map(bins,wires)))
                known = next(ref)
                errors.append(abs(value-known))
                assert label==(known>target['threshold'])
                count += label
                n += 1
        assert digest.hexdigest()==cell['sha256'] and n==4096
        calls.append(count)
        print(lang,arm,count,flush=True)
    assert next(ref,None) is None and calls==target['calls'] and max(errors)<1e-7
    model['audit'] = dict(max_error=max(errors),calls=calls,seconds=time.perf_counter()-start)
    save(name+'-model',model)


if __name__=='__main__':
    main(sys.argv[1])
