"""Rehearse the post-reading exact verification on development data."""
from draws import *
import certificate,time
if __name__=='__main__':
    start=time.process_time()
    books=samples.audit_books()
    cases=generate(books,'development',False)
    outputs=read(OUT/'development.json')['cases']
    records=[]
    for c,g in zip(cases,outputs):
        wires=[c['wire']]+[x['wire'] for x in c['twins']]
        rec=certificate.certify(wires,g['results'],[c,None,None],books)
        assert all(r['exact_agreement'] and r['verified'] for r in rec)
        assert not rec[0]['aliases'] and rec[0]['distinct']==1856
        records.extend(rec)
    write(OUT/'checks.json',dict(records=records,cpu=time.process_time()-start))
