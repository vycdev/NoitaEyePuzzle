"""Reconcile the records and emit one contradiction per tied best placement."""
from prepare639 import prior,D,O,parse,tokens
import csv, hashlib, json, time, itertools
from pathlib import Path
from collections import Counter,defaultdict

def lines(f):
    return [l.split() for l in (O/(f+'.tsv')).read_text().splitlines()[1:]]

def main():
    start=time.perf_counter()
    meta=json.loads((O/'inputs.json').read_text())
    assert hashlib.sha256((D/'inputs').read_bytes()).hexdigest()==meta['sha256']
    payload=defaultdict(list)
    with open('data/derived/trigrams.csv') as f:
        for x in csv.DictReader(f):
            if int(x['index'])>=2:
                payload[x['message'][0].upper()+x['message'][-1]].append(int(x['digits_base5'],5))
    assert list(payload)==prior.names and list(map(len,payload.values()))==prior.lens
    den={}
    summary={}
    totals=Counter()
    witnesses=['lang arm panel aligned runo start previous failed same_on']
    for row in json.loads(Path('data/reference_texts/kalevala_manifest.json').read_text()):
        lang=row['language'][:2].upper()
        book=parse(row)
        breaks=[set(itertools.accumulate(map(len,w),initial=0)) for w in book]
        for name,y in payload.items():
            n=len(y)
            den[lang,name,0]=sum(max(b)-n+1 for b in breaks)
            den[lang,name,1]=sum(sum(j+n in b for j in b) for b in breaks)
        for arm in 'IFif':
            tt=[tokens(w,arm) for w in book]
            for l,a,name,align,n,h,m,c,*coords in lines('screen'):
                if (l,a)!=(lang,arm):continue
                y=payload[name];align,n,h,m,c=map(int,(align,n,h,m,c))
                assert n==den[lang,name,align] and h==0 and m<len(y)
                if len(coords)==1:coords=coords[0].split(",")
                assert len(set(coords))==len(coords)==c
                totals['aligned' if align else 'windows']+=n
                for loc in coords:
                    r,s=map(int,loc.split(':'))
                    if align:assert s in breaks[r-1] and s+len(y) in breaks[r-1]
                    x=tt[r-1][s:s+len(y)]
                    assert len(x)==len(y)
                    # Compare partitions as sets of bit masks without constructing a key.
                    def masks(seq):
                        d=Counter()
                        for i,q in enumerate(seq[:m]):d[q]+=1<<i
                        return sorted(d.values())
                    assert masks(y)==masks(x)
                    j=next(i for i in range(m) if (x[i]==x[m])!=(y[i]==y[m]))
                    side='rank' if y[j]==y[m] else 'token'
                    totals[side]+=1
                    witnesses.append(f'{l} {a} {name} {align} {r} {s} {j} {m} {side}')
            for f in ('erase','wordloss'):
                rows=[r for r in lines(f+lang) if r[1]==arm]
                assert len(rows)==18
                for j in (0,1):
                    vals=[int(r[5]) for r in rows if int(r[3])==j]
                    assert len(vals)==9
                    summary[lang+arm+' '+f+' '+str(j)]=[sum(vals),min(vals),max(vals)]
                for r in rows:assert int(r[4])==den[lang,r[2],0]
            del tt
    (O/'failures.tsv').write_text('\n'.join(witnesses)+'\n')
    assert len(lines('plants'))==192
    assert len(lines('words'))==288
    other={}
    for l,name,mode,free,align,n,h,r,s in lines('words'):
        assert int(n)==den[l,name,int(align)]
        other.setdefault((l,mode,free,align),[]).append(int(h))
    for k,v in sorted(other.items()):
        assert len(v)==9
        print(k,sum(v),sum(x>0 for x in v),v)
    print(totals)
    print(json.dumps(summary,indent=1))
    (O/'audit.json').write_text(json.dumps(dict(prefix=totals,loss=summary,seconds=time.perf_counter()-start),indent=2)+'\n')
if __name__=='__main__':main()
