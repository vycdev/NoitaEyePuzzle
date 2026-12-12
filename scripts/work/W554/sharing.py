"""Common wire vs common source openings, matched scattered and shuffled arms."""
from collections import Counter
import time
from draws import *

ARMS = ['natural','plain','wire','scattered','shuffle']


def group(starts,lang,index):
    seed = ['W554','sharing',lang,starts.band[0],index]
    s = rng_for(*seed,'seeds').randint(1,32)
    for proposal in proposals(starts,seed):
        p = proposal['plain']
        h = p[0][0]
        key = [s,h]
        original = emit(p,key)
        donor = original[0][:24]
        values = running.ranks([donor])[0]
        texts = [[b[:] for b in p] for _ in ARMS]
        rng = rng_for(*seed,'positions',proposal['proposal'])
        shuffle = rng_for(*seed,'shuffle',proposal['proposal'])
        for i,b in enumerate(p):
            tail = b[1:]
            shuffle.shuffle(tail)
            texts[4][i][1:] = tail
            if not i:
                continue
            texts[1][i][:24] = p[0][:24]
            # Extend by placeholders. Only the first 23 decisions are used.
            tags = list(running.route(donor+[0]*(len(b)-24),s))[:23]
            random_tags = rng.sample(range(len(b)-1),23)
            for x,j,k in zip(values,tags,random_tags):
                texts[2][i][1+j] = x
                texts[3][i][1+k] = x
        wires = [emit(t,key) for t in texts]
        if all(map(samples.full,wires)):
            assert all(b[:24]==donor for b in wires[2])
            assert all(b[:24]==p[0][:24] for b in texts[1])
            assert list(map(Counter,p))==list(map(Counter,texts[4]))
            assert all(audit.forward(t,key)==w for t,w in zip(texts,wires))
            return key,proposal['proposal'],texts,wires
    raise samples.Exhausted('support')


def measure(out,lang,key,p,t):
    steps = {k[0] for k in out['winners']}
    o = out['offer']
    errors = hamming(t,o['text']) if o else 1028
    return [int(steps=={key[0]}),int(bool(o)),int(errors==0),int(errors<=20),
            int(bool(o and o['key'][1]==key[1])),int(bool(o and o['language']==lang)),
            hamming(p,t),round(out['best']-out['runner_order'],8),len(out['winners'])]


def main():
    start = time.process_time()
    books,counts,replay = sources()
    tables = running.tables_for(counts)
    groups = []
    failed = []
    checked = []
    for lang in ['EN','FI']:
        for band in DEVELOPMENT:
            starts = samples.Starts(books[lang],band)
            misses = set()
            for index in range(128):
                identity = [lang,band.start,index]
                try:
                    key,proposal,texts,wires = group(starts,lang,index)
                except samples.Exhausted as e:
                    failed.append(identity+[str(e)])
                    continue
                rows = []
                for a,(t,w) in enumerate(zip(texts,wires)):
                    out = running.solve(w,tables)
                    row = measure(out,lang,key,texts[0],t)
                    if index==0 or (a<4 and not row[0] and a not in misses):
                        audit.verify(w,out,replay)
                        checked.append(identity+[a])
                    if not row[0]:
                        misses.add(a)
                    rows.append(row)
                groups.append(identity+[key,proposal,rows])
                if index%32==0:
                    print(identity,round(time.process_time()-start,1),flush=True)
    write(OUT/'sharing.json',dict(cpu=time.process_time()-start,groups=groups,
        arms=ARMS,failed=failed,checked=checked,fields=['step','offer','exact','within',
        'head','language','changed','margin','ties']))


if __name__=='__main__':
    main()
