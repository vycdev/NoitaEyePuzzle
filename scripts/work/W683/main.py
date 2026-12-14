"""Run controls first. Produce all W683 primary readings and complete replay counts."""
from collections import Counter
import csv
from hashlib import sha256
import json
from time import perf_counter

from rows import (OUT, GEN, ROOT, BOOKS, CANON82, DEAL, EN, FI, deck, decode,
                  json_data, menu, receipt, save, state, PANELS)
from physical import csv_data,play,prepare


def header(key,m):
    return (DEAL[m],66,5)[:key.start]


def verify(k,m,cipher,expected=None):
    seen = decode(k,cipher)
    ranks,alloc,used = seen
    if expected is not None:
        assert expected==ranks
    meta = cipher[:k.start]
    # Forward from ranks, then separately reconstruct inverse with physical lists.
    fwd = play(k,m,meta,ranks)
    back = play(k,m,meta,cipher[k.start:],True)
    assert fwd==back==(cipher,ranks,alloc,used,state(used))
    assert len(set(g for g,t in alloc)) == len(alloc)
    if k.order=='L':
        first = {}
        for j in range(k.start,len(cipher)):
            if j==1 and k.frame in ('sent','skip'):
                continue
            g = cipher[j-1]
            burns = 0
            if k.update=='mix':
                burns = (82 if k.frame=='sent' else 0)+81*(j-k.start-int(k.frame in ('sent','skip')))
            first.setdefault(g,k.stop+81*len(first)+burns)
        assert tuple(first.items()) == alloc
    return ranks,used


def controls(options):
    deals = {}
    for q in (9,82):
        cards,s = prepare(q)
        assert tuple(cards)==deck(q) and state(q)==s and tuple(cards[-9:])==DEAL
        assert q==9 or s==278659395
        deals[q] = dict(state=s,deck=cards)
    assert len(set(CANON82))==len(CANON82)==82
    counts = Counter()
    for i,k in enumerate(options):
        m = i%9
        meta = header(k,m)
        for tag,book in BOOKS.items():
            text = FI if tag.startswith('FI') else EN
            ranks = bytes(map(book.index,text))
            cipher = play(k,m,meta,ranks)[0]
            r,_ = verify(k,m,cipher,ranks)
            assert ''.join(book[x] for x in r)==text
            counts[tag] += 1
        # Include the 83rd sentinel rank, then every 82-row rank twice.
        seq = bytes([82] if k.frame in ('sent','skip') else []) + bytes(range(82))*2
        all_wire = play(k,m,meta,seq)[0]
        verify(k,m,all_wire,seq)
        counts['rank_cycle'] += 1
        # Repeated exits with different cards at the same predecessor. Forbid
        # repeats through an ordinary row, regardless of sentinel policy.
        loop = meta+(1,2,1,3,1,2,1,4,1,2)
        verify(k,m,loop)
        counts['revisit'] += 1
        bad = loop + (loop[-1],)
        for attempt in (lambda: decode(k,bad),lambda: play(k,m,meta,bad[k.start:],True),
                        lambda: play(k,m,meta,(0,82))):
            try:
                attempt()
            except ValueError:
                counts['required_errors'] += 1
            else:
                raise AssertionError(k)
        if k.order=='L':
            counts['lazy'] += 1
    return dict(deals=deals,checks=counts)


def spans(ranks,size):
    start = 0
    for j,x in enumerate(ranks+bytes([255])):
        if x>=size:
            if j>start:
                yield start,j
            start = j+1


def main():
    before = perf_counter()
    options = list(menu())
    assert len(options)==len(set(options))==312
    result = controls(options)
    then = perf_counter()
    print('controls',result['checks'],then-before,flush=True)
    by_csv = csv_data()
    packets = json_data()
    assert by_csv == packets
    result['input'] = [receipt(ROOT/'data/derived'/f) for f in ('messages.json','trigrams.csv')]
    unique,main_unique,panel_unique = {},set(),set()
    count = Counter()
    longest = {27:0,30:0}
    columns = ('setting','alias','packet','c3','max','used_all','sha256',
               *PANELS,*('c3_'+p for p in PANELS),*('max_'+p for p in PANELS),
               *('draws_'+p for p in PANELS))
    maskpath = GEN/'literal.tsv'
    witness = GEN/'ranks.tsv'
    with (OUT/'support.csv').open('w') as f, maskpath.open('w') as masks, \
         (OUT/'read.txt').open('w') as read, witness.open('w') as rw:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow(columns)
        print('setting\tpanel\tbook\tinvalid\ttext',file=masks)
        print('setting\tpanel\trank_hex',file=rw)
        for k in options:
            full = k.order=='N' and k.sampler=='R' and k.frame=='c3' and k.update=='keep'
            packet,draws = [],[]
            for m,row in enumerate(packets):
                assert row==by_csv[m]
                ranks,used = verify(k,m,row)
                packet.append(ranks)
                draws.append(used-k.stop)
                count['verified'] += 1
                count['events'] += len(ranks)
                count['cells_including_metadata'] += len(row)
                panel_unique.add((m,ranks))
                print(k.name(),PANELS[m],ranks.hex(),sep='\t',file=rw)
                for tag,book in BOOKS.items():
                    text = ''.join(book[r] if r<len(book) else '·' for r in ranks)
                    print(k.name(),PANELS[m],tag,text.count('·'),text,sep='\t',file=masks)
                    assert all(i==book.index(ch) if ch!='·' else i>=len(book)
                               for i,ch in zip(ranks,text))
                    count['legal_'+tag] += text.count('·')==0
                    count['invalid_'+tag] += text.count('·')
                    for a,b in spans(ranks,len(book)):
                        longest[len(book)] = max(longest[len(book)],b-a)
                        if b-a>=20 or b-a==len(ranks):
                            print(k.name(),PANELS[m],tag,a+k.start,b+k.start,repr(text[a:b]),file=read)
                            count['long_or_legal'] += 1
                if full:
                    text = ''.join(CANON82[i] for i in ranks)
                    assert bytes(map(CANON82.index,text))==ranks
                    assert play(k,m,row[:3],bytes(map(CANON82.index,text)))[0]==by_csv[m]
                    print(k.name(),PANELS[m],repr(text),file=read)
                    count['CANON82'] += 1
            packet = tuple(packet)
            if k.frame!='skip':
                main_unique.add(packet)
            tail = [r[3-k.start:] for r in packet]
            flat = b''.join(packet)
            writer.writerow([k.name(),unique.get(packet,''),len(set(flat)),len(set(b''.join(tail))),
                             max(flat),sum(draws),sha256(flat).hexdigest(),
                             *(len(set(r)) for r in packet),*(len(set(r)) for r in tail),
                             *map(max,packet),*draws])
            unique.setdefault(packet,k.name())
    assert count['CANON82']==36
    result.update(counts=count,longest=longest,unique=len(unique),primary_unique=len(main_unique),
                  unique_panels=len(panel_unique),CANON82=CANON82,books=BOOKS,
                  bulk=[receipt(maskpath),receipt(witness)],seconds=dict(controls=then-before,
                  actual=perf_counter()-then))
    save('audit.json',result)
    print(json.dumps(result,ensure_ascii=False))


if __name__=='__main__':
    main()
