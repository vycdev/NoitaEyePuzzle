"""Exploit the all-letter seed theorem to isolate head scoring."""
import time
from collections import Counter
from draws import *


def trial(text,key,tables):
    u,v,h = key
    rows = running.ranks(emit(text,key))
    costs = [1]*6724
    costs[82*u+v] = 0
    return running.decide(rows,costs,tables)


def study(books,lang,tables,independent):
    start = time.process_time()
    pool = [samples.Starts(books[lang],band) for band in DEVELOPMENT]
    hist = Counter()
    cells = Counter()
    admissions = Counter()
    misses = []
    audit_count = 0
    for i in range(1024):
        seed = ['W497','head-stress',lang,i]
        rng = rng_for(*seed,'seeds')
        u,v = rng.randrange(82),rng.randrange(82)
        for sample in proposals(pool[i%2],seed):
            text = sample['plain']
            key = [u,v,text[0][0]]
            wire = emit(text,key)
            if samples.full(wire):
                break
        else:
            misses.append([i,u,v])
            continue
        admissions[sample['proposal']] += 1
        assert max(sum(text,[]))<29 and audit.forward(text,key)==wire
        for arm,source in [('natural',text),('shared',[text[0][:4]+b[4:] for b in text])]:
            result = trial(source,key,tables)
            if arm=='natural' and audit_count<4:
                out = running.solve(wire,tables)
                audit.verify(wire,out,independent)
                assert result['offer']==out['offer'] and result['winners']==out['winners']
                audit_count += 1
            o = result['offer']
            if o is None:
                status = 'abstain'
            else:
                status = 'exact' if o['key']==key else 'equivalent'
                assert hamming(source,o['text'])==(0 if status=='exact' else 9)
                assert audit.forward(o['text'],o['key'])==emit(source,key)
                hist[arm+'_'+o['language']] += 1
            hist[arm+'_'+status] += 1
            cells[f'{arm}_{key[2]}_{status}'] += 1
    print(lang,hist,misses,flush=True)
    return dict(hist=hist,heads=cells,admission=admissions,misses=misses,audited=audit_count,
                cpu=time.process_time()-start)


if __name__=='__main__':
    books,counts,replay = sources()
    tables = running.tables_for(counts)
    write(OUT/'heads.json',{l:study(books,l,tables,replay) for l in ['EN','FI']})
