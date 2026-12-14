"""W714 main decision and matched specificity packets."""
import hashlib
import time
from collections import Counter
from inputs import TMP,books,cells,packets,panels,save,sha,wires
from search import Index,test


def fingerprint(res):
    """Sufficient to audit the entire prefix and joint count vector."""
    return [res['visits'],res['joins'],*res['pairs'],*res['path_pairs'],
            *(x for r in res['local'] for k in ('paths','offset_paths') for x in r[k])]


def main():
    TMP.mkdir(parents=True,exist_ok=True)
    start = time.perf_counter()
    metadata,full,small = {},{},{}
    for lang,src,offsets,info in books():
        metadata[lang] = info
        full[lang] = Index(src,offsets)
        small[lang] = Index(src,offsets[:512])
        metadata[lang]['patterns'] = [len(set(p[:n] for p in full[lang].keys)) for n in (24,20)]
    rows,hashes = panels()
    metadata.update(hashes)
    metadata['decks_moves'] = {c.name:sha(c.deck+b''.join(c.q)) for c in cells()}
    metadata['index_seconds'] = time.perf_counter()-start
    save('inputs',metadata)
    for mode,indices,count in [('full',full,0),('restricted',small,199)]:
        t = time.perf_counter()
        hist = Counter()
        totals = Counter()
        reports,maxima,caps = {},[],[]
        digest = hashlib.sha256()
        bulk = TMP/(mode+'.txt')
        with bulk.open('w') as audit:
            for rep,order in packets(count):
                scores = []
                for cell in cells(order):
                    digest.update(cell.deck)
                    for lang,index in indices.items():
                        key = cell.name+'-'+lang
                        res = test(cell,index,wires(rows,cell))
                        if res['cap']:
                            caps.append((rep,key,res['cap']))
                        if not rep:
                            reports[key] = res
                        print(rep,key,*fingerprint(res),file=audit)
                        scores.append(res['score'])
                        tag = 'comparison' if rep else 'observed'
                        hist[f"{tag}_{res['score']}"] += 1
                        for metric in ('visits','joins'):
                            totals[tag+'_'+metric] += res[metric]
                            totals[tag+'_max_'+metric] = max(totals[tag+'_max_'+metric],res[metric])
                maxima.append(max(scores))
                if rep%25==0:
                    print(mode,rep,hist,totals,'caps',len(caps),flush=True)
        result = dict(eyes=reports,caps=caps,seconds=time.perf_counter()-t,
                      deck_sequence=digest.hexdigest(),maxima=maxima,scores=hist,
                      totals=totals,bulk_sha=sha(bulk.read_bytes()),bulk_bytes=bulk.stat().st_size)
        if count and not caps:
            result['p'] = (1+sum(v>=maxima[0] for v in maxima[1:]))/(1+count)
        save(mode,result)
        print(mode, result['seconds'], result.get('p'),flush=True)


if __name__=='__main__':
    main()
