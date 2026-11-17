"""Independent finite checks of BANK2's practice-puzzle receipts."""
from b2_1358_common import *
import numpy as np
projection.__globals__['np']=np
def bank_rows(path):
    it=iter(map(int,Path(path).read_text().split()));n=next(it);a=next(it)
    assert (n,a)==(29,27)
    banks=[]
    for j in range(a):
        k=next(it);banks.append([tuple(next(it) for _ in range(n)) for _ in range(k)])
    assert next(it,None) is None;return banks
def audit_banks():
    priority();clock('independent_bank_audit_before',True)
    records=[];rs=readers(29);unrestricted=1+2*math.comb(29,3)+3*math.comb(29,4)
    assert unrestricted==78562
    for tag in TAGS:
        _,_,ps=paths(tag);keys=[read(p)['key'] for p in ps]
        one=bank_rows(G/f'banks/{tag}_d1.bank');two=bank_rows(G/f'banks/{tag}_d2_deg.bank')
        expected=[]
        for j in range(27):
            base={tuple(k['T'][j]) for k in keys};rows=set(base)
            if j:
                for row in base:
                    for x in range(29):
                        for y in range(x+1,29):
                            swap=lambda v:y if v==x else x if v==y else v
                            # Independently evaluate c o row o c pointwise.
                            q=tuple(swap(row[swap(i)]) for i in range(29))
                            if all((q[r]+1)%29!=rs[j] for r in rs):rows.add(q)
            assert sorted(rows)==one[j],('INDEPENDENT_ONE_BANK',tag,j)
            assert set(one[j])<=set(two[j])
            for values in (one[j],two[j]):
                assert values==sorted(set(values))
                for row in values:
                    assert sorted(row)==list(range(29)) and defect(row) in (0,2)
                    assert all((row[r]+1)%29!=rs[j] for r in rs)
            if j==0:
                N=1;assert two[j]==[tuple(range(29))]
            elif (rs[j]-1)%29 in rs:N=2*27+2*math.comb(27,2)
            else:N=1+2*math.comb(28,3)+3*math.comb(28,4)+27+math.comb(27,2)
            expected.append(N)
        stage=read(R/'STAGE1.json')['banks'][tag]
        assert expected==stage['two']['legal_counts']
        for arm in ('one','two'):
            for row in stage[arm+'_coverage']['rows']:
                k,N,M=row['bank_size'],row['legal_rows'],row['equivalent_legal_rows']
                if k>N-M:prob=1.
                else:
                    logmiss=sum(math.log1p(-M/(N-z)) for z in range(k))
                    prob=-math.expm1(logmiss)
                assert abs(prob-row['random_equivalent_probability'])<1e-11
        records.append(dict(tag=tag,one_step_exact_independent_match=True,all_rows_legal=True,legal_universe_counts_independent=True,chance_probabilities_replayed=True,one_counts=list(map(len,one)),two_counts=list(map(len,two))))
    dump('BANK_AUDIT',dict(status='PASS',utc=utc(),unrestricted_defect02_count=unrestricted,rows=records,source=pin(Path(__file__))))
    clock('independent_bank_audit_after')
def audit_outputs():
    priority();clock('output_audit_before',True);rows=[]
    for tag in TAGS:
        for arm in ('one','two'):
            path=R/f'SEALED_{tag}_{arm}.json'
            if not path.exists():continue
            seal=read(path);ip,_,_=paths(tag);p=read(ip)
            for v in [seal['output'],*seal['components']]:
                op=ROOT/v['path'];assert pin(op)==v;o=read(op)
                assert legal(o['key'],29)
                pr=projection(p,o['key']);assert pr['text']==o['plaintext'] and abs(pr['objective']-o['objective'])<1e-7
                c=certificate(p,o['key'],o['plaintext'])
                if c:assert physical(o['plaintext'],o['key'],29)==p['ciphertext']
                rows.append(dict(path=v['path'],projection_score_pass=True,physical_certificate=c))
    for name in ('CHILDREN','HELPERS','WORKERS'):
        p=R/(name+'.jsonl')
        if not p.exists():continue
        events=[json.loads(x) for x in p.read_text().splitlines()]
        launched=collections.Counter(x['pid'] for x in events if x['event']=='launch')
        reaped=collections.Counter(x['pid'] for x in events if x['event']=='reap')
        assert launched==reaped,('UNREAPED',name,launched-reaped)
    dump('OUTPUT_AUDIT',dict(status='PASS',utc=utc(),outputs=rows,all_recorded_children_reaped=True))
    clock('output_audit_after')
if __name__=='__main__':globals()[sys.argv[1]]()
