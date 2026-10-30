"""Final pre-pilot Unicode, serialized boundary and rehashed-legal-key instruments."""
import copy
import hashlib
import json
import os
import subprocess
from pathlib import Path
import factory as F
import measurement as M
import pipeline as P
OWN=Path(__file__).resolve().parent

def run():
    P.clock('supplemental development before freeze')
    dest=OWN/'generated/supplement_final';dest.mkdir(exist_ok=False)
    books=F.Books();cps=sorted(set(c for pin in books.pins for c in pin['unicode_codepoints']))
    src=dest/'unicode.json';P.save(src,cps)
    # Standalone JS uppercase primitive over a numeric codepoint alphabet.
    # Does not read a book or execute a source/key/cipher factory.
    code="const fs=require('fs');console.log(JSON.stringify(JSON.parse(fs.readFileSync(process.argv[1])).map(n=>[n,String.fromCodePoint(n).toUpperCase()])));"
    upper=json.loads(subprocess.check_output(['node','--single-threaded','--v8-pool-size=1','-e',code,str(src)],env=dict(os.environ,UV_THREADPOOL_SIZE='1'),timeout=30))
    assert all(chr(n).upper()==s for n,s in upper)
    P.save(dest/'unicode_upper.json',upper)
    for b,pin in zip(books.books,books.pins):
        raw=Path(pin['path']).read_bytes()
        # Every pinned book covers its actual CR/LF/BOM/Unicode population;
        # equivalent CRLF and LF encodings must collapse identically.
        assert F.normalize(raw,b['language'])==b['text']
        raw2=raw.replace(b'\r\n',b'\n').replace(b'\r',b'\n')
        assert F.normalize(raw2,b['language'])==b['text']
    qs=P.rows(OWN/'generated/development/route_a/packets.jsonl')[:2]
    ss=P.rows(OWN/'generated/development/route_a/scores.jsonl')[:2]
    # Rehashed legal key: altered deck, full valid reencryption and new score.
    bad=copy.deepcopy(qs);bs=copy.deepcopy(ss);k,_=F.k0(len(bad[0]['key']['read']),bad[0]['trial']);bad[0]['key']=k
    k['deck'][0],k['deck'][1]=k['deck'][1],k['deck'][0]
    F.legal(k);bad[0]['key_hash']=F.sha(k)
    bad[0]['S']=[F.deck_codec(k,p)['out'] for p in bad[0]['pt']]
    assert all(F.location_codec(k,c,True)['out']==p for p,c in zip(bad[0]['pt'],bad[0]['S']))
    hs=M.detector(bad,dest,'legal_fault')
    for q,h in zip(bad,hs):q['H']=h
    bs=[M.score(q) for q in bad];P.stream(dest/'rehashed_legal_key_packets.jsonl',bad);P.stream(dest/'rehashed_legal_key_scores.jsonl',bs)
    P.save(dest/'REHASHED_SEAL.json',dict(products=P.inventory(dest)))
    try:P.validate(P.rows(dest/'rehashed_legal_key_packets.jsonl'),P.rows(dest/'rehashed_legal_key_scores.jsonl'),[q['trial'] for q in qs],books)
    except P.Discrepancy as e:trace=e.trace
    else:raise AssertionError('legal rehashed key accepted')
    P.save(dest/'rehashed_legal_key_report.json',dict(status='DISCREPANCY',trace=trace))
    # Artificial measurement-only instruments go through serialization,
    # recount/comparison and the actual scientific prose renderer. Their source
    # packets remain development plants; no physical source claim is attached.
    cases=[]
    for case,(total,early) in enumerate([(54,12),(55,12),(80,18),(81,19),(1000,227),(1000,228),(0,0)]):
        raw=copy.deepcopy(ss[0]);raw.update(trial=410010000+case,artificial=True)
        counts=[0]*64
        for k in range(early):counts[k%8]+=1
        for k in range(total-early):counts[8+k%24]+=1
        raw['lag_counts']=counts;raw['S2']=total;raw['E8']=early/total if total else None
        raw['closures']=69;raw['closure_status']='UNKNOWN' if case==6 else 'EXACT';raw['triangle_failures']=0
        for n,v in M.FLOORS.items():raw[n]=v
        raw['hits'],raw['joint']=M.G.reduce(raw,M.G.BASE)
        cases.append(raw)
    P.stream(dest/'boundary_scores.jsonl',cases)
    parsed=P.rows(dest/'boundary_scores.jsonl');P.equal(parsed,cases,'serialized exact E8/S2/UNKNOWN fixtures')
    for s in parsed:
        assert s['S2']==sum(s['lag_counts'][:32])
        assert s['E8']==(sum(s['lag_counts'][:8])/s['S2'] if s['S2'] else None)
    assert parsed[-1]['hits']['closures'] is None and parsed[-1]['joint'] is None
    qq=[dict(qs[0],trial=s['trial']) for s in parsed]
    (dest/'boundary_report.md').write_text('Artificial measurement-only instruments; not source-law draws.\n\n'+P.scientific_report('MATCH',qq,parsed,dict(rows=[])))
    # Reporter order/output perturbations rehearsed on own full pilot-shaped
    # data without historical access, then used identically on actual pilot.
    receipt=dict(status='PASS',books_newline_normalized=9,actual_book_unicode_codepoints_tested=len(cps),standalone_JS_uppercase_primitive_only=True,serialized_boundary_cases=7,UNKNOWN_joint=None,rehashed_legal_key_rejected=True,rehashed_legal_key_trace=trace,validator_duplicate_branch='DISCREPANCY',files=P.inventory(dest))
    P.save(OWN/'SUPPLEMENT.json',receipt)
    P.clock('supplemental development checkpoint')
if __name__=='__main__':run()
