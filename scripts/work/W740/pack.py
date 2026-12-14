"""Generate compact fixed-row input for the native decision tests in W740."""
from core import construct, traces, GEN, OUT
from free_input import write
from random import Random
import hashlib, json


def pack():
    banks,cert = construct()
    assert cert['certificates']==json.loads((OUT/'audit.json').read_text())['certificates']
    messages, streams = traces()
    with (GEN/'tables.bin').open('wb') as fp:
        fp.write(bytes(map(len,messages)))
        for deck in ('D9','D'):
            for start in (1,3):
                fp.write(b''.join(streams[deck,start]))
        for bank in banks:
            fp.write(b''.join(bank))
    r = Random(740)
    with (GEN/'branch.txt').open('w') as fp:
        for i in range(32):
            a = [27,30][i%2]
            code = r.sample(range(82),a)
            sets = []
            for t in range(55):
                k = r.randrange(82)
                sets.append({(j+k)%82 for j in r.sample(code,min(9,55-t))})
            write(fp,str(a),sets)
    print(hashlib.sha256((GEN/'tables.bin').read_bytes()).hexdigest())


if __name__=='__main__':
    pack()
