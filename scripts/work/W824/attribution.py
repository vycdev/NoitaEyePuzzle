"""Recreate fixed groups from their labels and count nested threshold decisions."""
from collections import Counter
import itertools
import os
from pathlib import Path
import struct
import subprocess
import time
from study import c, state, effect, read, inputs, OUT, LO, END

exe = c.TMP/'attribution'
src = Path('scripts/work/W824/attribution.cpp')


def send(worker,lang,j,i):
    tag = f'warm-{lang}-{j}-{i}'
    tx,heads,key,skips = c.draw_packet(tag,lang,1,j,'N')
    offsets = c.rng(tag,'offsets').sample(range(LO,END-81),32)
    B = c.base(j)
    assert len(set(key[0]))==len(key[0])
    packet = bytes([j])+bytes(B)
    for col in (key[0], *zip(*key[1])):
        packet += bytes(col).ljust(30,b'\0')
    packet += b''.join(bytes(t[:48]) for t in tx)
    assert len(packet)==606
    worker.stdin.write(packet + struct.pack('<32I',*map(state,offsets)))
    worker.stdin.flush()
    scores = list(struct.iter_unpack('<4i',worker.stdout.read(32*16)))
    assert len(scores)==32
    counts = Counter(groups=1,redraws=skips,exact=0,same=0,accidental=0,miss=0)
    for k,(exact,same,all_equal,den) in enumerate(scores):
        assert 0<=exact<=same<=all_equal<=den
        outcome = next((name for name,x in [('exact',exact),('same',same),('accidental',all_equal)]
                        if x*50>=den),'miss')
        counts[outcome]+=1
        if k==0 or outcome=='miss':
            root = state(offsets[k]-c.CELLS[j][0])
            qs = c.moves(j,root,length=48)
            ops = c.ops(qs)
            rows = [c.encode(t[:48],B,h,key,ops) for t,h in zip(tx,heads)]
            assert effect.supplied(rows,B,j,qs,ops)==(all_equal,den)
            counts['python_checks']+=1
    counts['miss_mixed'] = int(0<counts['miss']<32)
    counts['miss_all'] = int(counts['miss']==32)
    return counts


def main():
    before = read(OUT/'warmup.json')
    assert before['complete'] and inputs()['inputs']==read(OUT/'checks.json')['inputs']
    subprocess.run(['clang++','-O3','-std=c++17','-Wall','-Wextra','-pedantic',src,'-o',exe],
                   env=dict(os.environ,TMPDIR=str(c.TMP),CLANG_MODULE_CACHE_PATH=str(c.TMP/'modules')),
                   check=True)
    t = time.monotonic()
    summary = {lang:Counter() for lang in ('EN','FI')}
    with subprocess.Popen([exe],stdin=subprocess.PIPE,stdout=subprocess.PIPE) as w:
        for i,j,lang in itertools.product(range(256),range(8),summary):
            summary[lang].update(send(w,lang,j,i))
        w.stdin.close()
        assert w.wait()==0
    for lang,counts in summary.items():
        prev = before['counts'][lang]
        for k in ('groups','redraws','miss','miss_mixed','miss_all'):
            assert counts[k]==prev[k]
        assert sum(counts[k] for k in ('exact','same','accidental','miss'))==prev['draws']
    result = dict(counts=summary,seconds=time.monotonic()-t)
    c.m.dump('attribution.json',result)
    print(result)


if __name__=='__main__':
    main()
