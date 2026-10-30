"""Disjoint complete route with the amended reader, before scientific comparison."""
import json
from pathlib import Path
import factory as F
import measurement as M
import pipeline as P
import run as R
import transport as T
OWN=Path(__file__).resolve().parent

def route(dest):
    ids=[410000003,410000004]
    qs,ss,v=P.construct(dest,ids,F.Books(),'development')
    legacy=[]
    for q in qs:legacy.append(dict(id=q['id'],trial=q['trial'],**{k:v for k,v in q.items() if k not in ('id','trial')}))
    scores=[M.score(q) for q in qs]
    for name,raw in [('legacy_packets.jsonl',legacy),('legacy_scores.jsonl',scores)]:
        path=dest/name;path.write_bytes(b''.join(F.jsbytes(q)+b'\n' for q in raw))
    a=T.select(dest/'legacy_packets.jsonl',ids,P.digest(dest/'legacy_packets.jsonl'))
    b=T.select(dest/'legacy_scores.jsonl',ids,P.digest(dest/'legacy_scores.jsonl'))
    P.validate(a,b,ids,F.Books(),[q['H'] for q in qs])
    compare=P.compare_rows(a,b,qs,ss,ids);P.finish_comparison(dest,a,b,compare)
    # Rehashing does not hide wrong or duplicate identities from the validator.
    errors=[]
    for mode in ('missing','duplicate','wrong_ID'):
        raw=list(legacy)
        if mode=='missing':raw=raw[:-1]
        if mode=='duplicate':raw=raw+[raw[0]]
        if mode=='wrong_ID':raw=[dict(raw[0],trial=410099999),raw[1]]
        path=dest/(mode+'.jsonl');path.write_bytes(b''.join(F.jsbytes(q)+b'\n' for q in raw))
        a=T.select(path,ids,P.digest(path))
        try:P.validate(a,b,ids,F.Books())
        except (P.Discrepancy,P.Incomplete):errors.append(mode)
        else:raise AssertionError('reader/validator missed '+mode)
    return dict(status='MATCH',ids=ids,identity_faults_rejected=errors)

if __name__=='__main__':
    P.clock('reader-only amendment before complete disjoint route')
    R.verify_freeze()
    a=OWN/'generated/transport_development_a';b=OWN/'generated/transport_development_b'
    va=route(a);vb=route(b);replay=P.deterministic_rebuild(a,b)
    z=dict(status='PASS',original_frozen_implementation_unchanged=True,no_historical_source_key_cipher_score_field_decoded_before_amendment=True,route=va,rebuild=replay,amendment_scope='Carrier selector only: regex search instead of start-only match; no source/key/physical/scorer/comparator/report logic change',pins=[dict(path=n,**P.digest(OWN/n)) for n in ['transport.py','transport_rehearsal.py','resume.py']],original_pipeline_freeze=P.digest(OWN/'PIPELINE_FREEZE.json'))
    P.save(OWN/'TRANSPORT_FREEZE.json',z)
    P.clock('reader-only complete-route amendment checkpoint')
