"""Independent audit of the completed, public-text Latin calibration.

Reconstructs fixed plants and scores without importing the producer or running
its optimizer. Reads only explicit result, public XML, and source paths.
"""
import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import random
import unicodedata
import xml.etree.ElementTree as ET

ALPHABET='ABCDEFGHIKLMNOPQRSTVXYZ'
LENGTHS=(110,120,100,130,115,105,125,118)
XML_SHA='15ec3ef2a36352742ddb75d4f7da23a143899b6b60ee3a7ca3192d4917ca1568'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def normalize(text):
    upper=unicodedata.normalize('NFC',unicodedata.normalize('NFC',text).upper())
    return ''.join('V' if c=='U' else c for c in upper if c in ALPHABET or c=='U')


def source_books(path):
    root=ET.fromstring(path.read_bytes())
    books={}
    for node in root.iter():
        if node.tag.endswith('}div') and node.get('subtype')=='book':
            text=''.join(normalize(''.join(p.itertext())) for p in node.iter()
                         if p.tag.endswith('}p'))
            books[int(node.get('n'))]=text
    if set(books)!=set(range(1,9)):
        raise ValueError('Expected exactly eight books')
    return books


def encoded_plant(plain, frequencies, seed):
    total=sum(frequencies.values())
    sizes=[2+(37*frequencies[c])//total for c in ALPHABET]
    order=sorted(range(23),key=lambda i:(-(37*frequencies[ALPHABET[i]] % total),i))
    for i in order[:83-sum(sizes)]:
        sizes[i]+=1
    rng=random.Random(seed)
    deck=list(range(83)); rng.shuffle(deck)
    pools={}; key=[None]*83; at=0
    for i,c in enumerate(ALPHABET):
        pools[c]=deck[at:at+sizes[i]]; at+=sizes[i]
        for token in pools[c]:
            key[token]=i
    bodies=[]
    for text in plain:
        body=[]
        for c in text:
            previous=body[-1] if body else None
            body.append(rng.choice([x for x in pools[c] if x!=previous]))
        bodies.append(body)
    return bodies,key,dict(zip(ALPHABET,sizes))


def shuffled(bodies,seed):
    rng=random.Random(seed); out=[]; tries=[]
    for body in bodies:
        for attempt in range(1,10001):
            b=list(body); rng.shuffle(b)
            if all(x!=y for x,y in zip(b,b[1:])):
                out.append(b); tries.append(attempt); break
        else:
            raise ValueError('Shuffle cap reached')
    return out,tries


def decode(bodies,key):
    if len(key)!=83 or any(type(x) is not int or not 0<=x<23 for x in key):
        raise ValueError('Invalid map')
    return [''.join(ALPHABET[key[c]] for c in body) for body in bodies]


def summary(bodies,key,quad_counts):
    texts=decode(bodies,key)
    counts=Counter(''.join(texts)); n=sum(counts.values())
    quad_sum=sum(math.log(quad_counts[text[i:i+4]]+1) for text in texts
                 for i in range(len(text)-3))
    entropy=-sum((x/n)*math.log(x/n) for x in counts.values())/math.log(23)
    return {'quad_sum':quad_sum,'entropy':entropy,'score':quad_sum*entropy,
            'counts':[counts[c] for c in ALPHABET]}


def check(native,bodies,key,quads,prefix):
    expected=summary(bodies,key,quads); max_error=0.0
    for field in ('quad_sum','entropy','score'):
        got=native[prefix+field]
        if not math.isclose(got,expected[field],rel_tol=1e-9,abs_tol=1e-8):
            raise ValueError('Independent score mismatch: '+prefix+field)
        max_error=max(max_error,abs(got-expected[field]))
    if native[prefix+'counts']!=expected['counts']:
        raise ValueError('Position counts mismatch')
    return max_error


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--reference',type=Path,required=True)
    ap.add_argument('--result',type=Path,required=True)
    ap.add_argument('--started',type=Path,required=True)
    ap.add_argument('--producer',type=Path,required=True)
    ap.add_argument('--kernel',type=Path,required=True)
    ap.add_argument('--output',type=Path,required=True)
    args=ap.parse_args()
    if args.output.exists():
        raise ValueError('Fresh audit output required')
    result=json.loads(args.result.read_text(encoding='utf-8'))
    start=json.loads(args.started.read_text(encoding='utf-8'))
    if digest(args.reference)!=XML_SHA or result['source']['xml']['sha256']!=XML_SHA:
        raise ValueError('Public source identity mismatch')
    if digest(args.producer)!=result['script']['sha256'] or digest(args.producer)!=start['source_hashes']['driver']['sha256']:
        raise ValueError('Producer identity mismatch')
    if digest(args.kernel)!=result['binary']['sha256'] or digest(args.kernel)!=start['native']['binary']['sha256']:
        raise ValueError('Kernel identity mismatch')
    books=source_books(args.reference)
    frequencies=Counter(); quads=Counter()
    for i in range(1,7):
        frequencies.update(books[i])
        quads.update(books[i][j:j+4] for j in range(len(books[i])-3))
    plain=[]
    for book,lengths in ((7,LENGTHS[:6]),(8,LENGTHS[6:])):
        at=0
        for size in lengths:
            plain.append(books[book][at:at+size]); at+=size
    if list(map(len,plain))!=list(LENGTHS) or len(result['cases'])!=3:
        raise ValueError('Incorrect fixed shape or case count')
    audits=[]; maximum_error=0.0; restarts=0
    for expected_seed,case in zip((850204,850205,850206),result['cases']):
        if case['plant_seed']!=expected_seed or case['optimizer_seed']!=expected_seed+2000000 or case['shuffle_seed']!=expected_seed+1000000:
            raise ValueError('Seed changed')
        bodies,true_key,sizes=encoded_plant(plain,frequencies,expected_seed)
        if sizes!=case['pool_sizes'] or decode(bodies,true_key)!=plain:
            raise ValueError('Plant layout or exact decode mismatch')
        null,attempts=shuffled(bodies,expected_seed+1000000)
        if attempts!=case['paired_shuffle']['attempts_per_body']:
            raise ValueError('Shuffle reconstruction mismatch')
        for label,cipher in (('planted',bodies),('paired_shuffle',null)):
            native=case[label]['native']; key=native['map']
            for prefix,partition in (('train_',cipher[:6]),('holdout_',cipher[6:])):
                maximum_error=max(maximum_error,check(native,partition,key,quads,prefix))
            rr=native['restart_results']
            if len(rr)!=12 or max(rr,key=lambda row:row['train_score'])['map']!=key:
                raise ValueError('Incorrect fitting winner')
            for row in rr:
                maximum_error=max(maximum_error,check(row,cipher[:6],row['map'],quads,'train_'))
                restarts+=1
        assessment=case['planted']['assessment']; found=case['planted']['native']['map']
        texts=decode(bodies,found)
        seen={c for b in bodies[:6] for c in b}; held={c for b in bodies[6:] for c in b}
        key_accuracy=sum(found[c]==true_key[c] for c in seen)/len(seen)
        good=sum(a==b for p,q in zip(plain[6:],texts[6:]) for a,b in zip(p,q))
        accuracy=good/243
        expected={'fit_observed_labels':len(seen),'fit_observed_key_accuracy':key_accuracy,
                  'holdout_character_accuracy':accuracy,'exact_holdout_plaintext':texts[6:]==plain[6:],
                  'decoded':texts}
        if expected!=assessment or len(seen)!=case['fit_cipher_label_coverage'] or len(held)!=case['holdout_cipher_label_coverage']:
            raise ValueError('Recovery or coverage mismatch')
        audits.append({'seed':expected_seed,'fit_labels':len(seen),'holdout_only_labels':sorted(held-seen),
                       'key_accuracy':key_accuracy,'holdout_correct':good,'holdout_total':243,
                       'threshold_met':key_accuracy>=.95 and accuracy>=.95,
                       'exact_heldout':texts[6:]==plain[6:]})
    status='RECOVERY_THRESHOLD_MET' if all(x['threshold_met'] for x in audits) else 'RECOVERY_THRESHOLD_NOT_MET'
    if status!=result['status']:
        raise ValueError('Aggregate status mismatch')
    out={'audit':'PASS','auditor_source_sha256':digest(Path(__file__)),
         'producer_result_sha256':digest(args.result),'source_sha256':XML_SHA,
         'cases':audits,'native_searches_checked':6,'restart_maps_checked':restarts,
         'maximum_absolute_score_difference':maximum_error,
         'book_partitions_disjoint':True,'same_source_style_and_repeated_passages_not_independent_samples':True,
         'native_optimizer_rerun':False,'Eye_data_read':False}
    with args.output.open('x',encoding='utf-8',newline='\n') as stream:
        json.dump(out,stream,indent=2); stream.write('\n')
    print(json.dumps(out))


if __name__=='__main__':
    main()
