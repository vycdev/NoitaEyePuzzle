"""Known-key calibration on punctuated verse, not a recovery gate."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import random
import re
import time
import unicodedata

import replay
from screen import ALPHABET, LENGTHS, MENU, OUT, book, decode, draw, encode, legal, score


def verse(lang):
    path={'EN':'english_pg5186','FI':'finnish_pg7000'}[lang]
    text=Path(f'data/reference_texts/kalevala_{path}.txt').read_text(encoding='utf-8-sig')
    if lang=='EN':
        text=text.split('\nEPILOGUE\n')[0]
        chunks=re.split(r'(?m)^RUNE [IVXL]+\.[ \t]*$',text)[1:]
        chunks=[c.lstrip().split('\n',1)[1] for c in chunks]
    else:
        text=text.split('\n*** END OF THE PROJECT GUTENBERG')[0]
        chunks=re.split(r'(?m)^ {2,4}[A-ZÄÖÅ][a-zäöå]+ runo[ \t]*$',text)[1:]
    assert len(chunks)==50
    for s,normalized in zip(chunks,book(lang)):
        s=' '.join(unicodedata.normalize('NFC',s).upper().split())
        assert ' '.join(re.findall('[A-ZÅÄÖ]+',s))==''.join(ALPHABET[i] for i in normalized)
        s=s.translate(str.maketrans("‘’“”–—","''\"\"--"))
        yield bytes(ALPHABET.index(ch if ch in ALPHABET else '?') for ch in s)


def case(rows,lang,j,key):
    seed=int.from_bytes(hashlib.sha256(f'W625|{lang}|{j}'.encode()).digest(),'big')
    rng=random.Random(seed)
    for proposal in range(1,101):
        source,wire,where=[],[],[]
        for n,i in zip(LENGTHS,rng.sample(range(50),9)):
            for attempt in range(1,501):
                t=rng.randrange(len(rows[i])-n+2)
                src=rows[i][t:t+n-1]
                w=encode(src,key)
                if legal(w):
                    source.append(src)
                    wire.append(w)
                    where.append((i+1,t,attempt))
                    break
            else:
                break
        if len(wire)==9 and len(set(b'B'+b''.join(wire)))==83:
            assert all(replay.emit(x,key)==[66]+list(w) for x,w in zip(source,wire))
            return source,wire,where,proposal
    return None


def evaluate(packet,j,source=None):
    scores=[]
    for q,key in enumerate(MENU):
        plain=[decode(w,key) for w in packet]
        independent=[replay.reconstruct(list(w),key) for w in packet]
        assert list(map(list,plain))==independent
        if q==j and source is not None:
            assert plain==source
        s=score(plain)
        assert s==max(len(m[0]) for row in independent
                      for m in replay.pattern.finditer(''.join(replay.alphabet[i] for i in row)))
        scores.append(s)
    top=max(v for q,v in enumerate(scores) if q!=j)
    same=max(v for q,v in enumerate(scores) if q//4==j//4)
    other=max(v for q,v in enumerate(scores) if q//4!=j//4)
    return [scores[j],top,same,other]


def main():
    start=time.monotonic()
    report={}
    for lang in ['EN','FI']:
        rows=list(verse(lang))
        stats=[]
        total=Counter()
        for j,key in enumerate(MENU):
            result=case(rows,lang,j,key)
            if result is None:
                stats.append(None)
                total['exhausted']+=1
                continue
            src,wire,where,attempts=result
            altered=[bytes([(r[0]+1)%83])+r[1:] for r in wire]
            null=list(draw(wire,lang+'-null',j))
            base=evaluate(wire,j,src)
            edit=evaluate(altered,j)
            false=evaluate(null,j)
            for tag,(own,alt,same,other) in [('base',base),('edit',edit),('null',false)]:
                total[tag+'_law']+=own>alt
                total[tag+'_triple']+=same>other
                if j<4:
                    total[tag+'_printed']+=same>other
            total['above_null']+=base[0]>max(false)
            stats.append(dict(base=base,edit=edit,null=false,attempts=attempts,where=where))
        report[lang]=dict(rows=stats,summary=total)
        print(lang,total,flush=True)
    report['seconds']=time.monotonic()-start
    print(report['seconds'])
    (OUT/'positive.json').write_text(json.dumps(report)+'\n')


if __name__=='__main__':
    main()
