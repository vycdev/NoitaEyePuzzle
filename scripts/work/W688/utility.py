"""Find possible Poro callers in first-party utility source. Public text only."""
import time
from callers import REVS,listing,G,R,RAW,read,pin,json,re

pattern=re.compile(r'random|seed|shuffle|\b(?:s?rand|rand_r)\s*\(|LGM|VectorRemove|16807|2147483647|214013',re.I)


def main():
    start=time.monotonic()
    rows={}
    excluded=[]
    cache={r['text']['blob']:r['cache'] for r in json.loads((R/'callers.json').read_text())}
    for s in REVS:
        for path,obj in sorted(listing(s).items()):
            if not path.startswith(('source/utils/','source/game_utils/','source/poro/tests/')):
                continue
            if obj['size']>65536:
                excluded.append([s,path,obj['size']])
                continue
            h=obj['sha']
            if h not in rows:
                name=cache.get(h,h+'.public')
                url=f'{RAW}/{s}/{path}'
                if not (G/name).exists():
                    time.sleep(.25)
                data=read(name,url)
                assert pin(data)['blob']==h
                lines=data.decode('latin1').splitlines()
                where=[i for i,line in enumerate(lines,1) if pattern.search(line)]
                rows[h]=dict(bytes=len(data),cache=name,occurrences=[],matches=where)
                if where:
                    print(s[:8],path,len(where),flush=True)
            rows[h]['occurrences'].append([s,path])
    report=dict(blobs=rows,excluded=excluded,elapsed_s=time.monotonic()-start)
    print(len(rows),sum(len(r['occurrences']) for r in rows.values()),len(excluded),report['elapsed_s'])
    (R/'utility.json').write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':
    main()
