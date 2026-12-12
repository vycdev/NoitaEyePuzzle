"""Small stand-alone checker for the saved mixed-source bounds. No compiler."""
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import string
import time
import unicodedata

RESULT=Path('results/work/W549')
ABC=string.ascii_uppercase+'ÅÄÖ '+''.join(sorted(string.punctuation+string.digits+string.ascii_lowercase))[:53]
MARKS=ABC[:30]+'0123456789.,!?;:-\'"()/'
RANK={c:i for i,c in enumerate(ABC)}
PANELS='east1 west1 east2 west2 east3 west3 east4 west4 east5'.split()


def sources():
    for book,start,end in [('english_pg5186',1238,25295),('finnish_pg7000',95,23209)]:
        path=Path(f'data/reference_texts/kalevala_{book}.txt')
        lines=path.read_text().splitlines()[start-1:end-1]
        english=book.startswith('english')
        heads=[i for i,line in enumerate(lines) if
               (line.startswith('RUNE ') if english else line.strip().endswith(' runo'))]
        assert len(heads)==50 and heads[0]==0
        for a,b in zip(heads,heads[1:]+[len(lines)]):
            text=unicodedata.normalize('NFC',' '.join(
                line for line in lines[a+1+int(english):b] if line.strip()!='BOOK II')).upper()
            for before,after in [('ÈÉ','E'),('‘’',"'"),('“”','"'),('—–','-')]:
                for c in before:
                    text=text.replace(c,after)
            yield [RANK[c] for c in text if c.isalpha()]
            for charset in (ABC[:29],MARKS):
                pieces=''.join(c if c in charset else ' ' for c in text).split()
                yield [RANK[c] for c in ' '.join(pieces)]


def read_packets():
    rows={name:[] for name in PANELS}
    with Path('data/derived/trigrams.csv').open() as fp:
        for record in csv.DictReader(fp):
            raw=rows[record['message']]
            assert int(record['index'])==len(raw)
            raw.append(int(record['digits_base5'],5))
    assert all(r[1]==66 for r in rows.values())
    return [r[2:] for r in rows.values()]


def price_windows(pair_stream,cost,length):
    # Same parity as the first digit, allow room for any terminal singleton.
    n=length//2
    best=0
    count=0
    for p in (0,1):
        seq=pair_stream[p:len(pair_stream)-length%2:2]
        before=Counter(seq[:n])
        value=sum(cost[x] for x in before)
        best=max(best,value)
        count+=len(seq)-n+1
        for old,new in zip(seq,seq[n:]):
            before[old]-=1
            if before[old]==0:
                value-=cost[old]
            if before[new]==0:
                value+=cost[new]
            before[new]+=1
            if value>best:
                best=value
    assert count==len(pair_stream)+2-length
    return best,count


def main():
    start=time.perf_counter()
    evidence=(RESULT/'fractional.json').read_bytes()
    bounds=json.loads(evidence)
    data=read_packets()
    results={'sha256':hashlib.sha256(evidence).hexdigest()}
    for cut in (0,24):
        saved=bounds[str(cut)]
        w={int(x):y for x,y in saved['weights'].items()}
        assert all(0<=x<83**2 and 0<y<=1024 for x,y in w.items())
        cost=[1024-w.get(x,0) for x in range(83**2)]
        peaks=Counter()
        windows=0
        sizes=Counter(len(row)-cut for row in data)
        for source in sources():
            tape=[83*x+y for x,y in zip(source,source[1:])]
            for length,mult in sizes.items():
                top,n=price_windows(tape,cost,length)
                peaks[length]=max(peaks[length],top)
                windows+=mult*n
        best=[peaks[len(row)-cut] for row in data]
        assert best==saved['local'] and sum(w.values())==saved['global_part']
        upper=(sum(w.values())+sum(best))//1024
        distinct=len({(x,y) for row in data for x,y in zip(row[cut::2],row[cut+1::2])})
        assert upper==saved['upper']
        results[cut]=dict(upper=upper,observed=distinct,floor=distinct-upper,
                          maxima=best,windows=windows)
        print(results[cut],flush=True)
    results['seconds']=time.perf_counter()-start
    (RESULT/'verify.json').write_text(json.dumps(results,indent=1)+'\n')
    print(results['seconds'])


if __name__=='__main__':
    main()
