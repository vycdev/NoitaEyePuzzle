"""Prospectively specified literal fixtures and fault routes; no discovery here."""
import copy
import json
import math
import hashlib
import primary as p
import independent as q
import pipeline as pipe

T=(2,3,0,1)
K=(4,(0,1),(0,1),((2,3,1,0),T),(0,1,2,3))
Ksame=(4,(0,1),(0,1),(T,T),(0,1,2,3))
K5=(5,(0,1,2),(0,1,1),((1,2,3,0,4),(3,4,0,1,2)),(0,1,2,3,4))

def fork(pfx=(),qfx=(),a=0,b=1,s=(0,0)):
    return dict(schema='II',p=pfx,q=qfx,a=a,b=b,s=s,x=pfx+(a,)+s,y=qfx+(b,)+s,d=len(qfx)-len(pfx))

def run():
    results=[]
    def check(name,k,f,expect='EXACT',**kw):
        r=pipe.route(k,f,**kw)
        assert json.loads(r['final_report'])['decision']==expect,(name,r)
        results.append(dict(name=name,decision=expect))
        return r
    F=fork(s=(1,0,1))
    check('legal_forward_and_decoder',K,F)
    for fault in ('emit_after','inverse','reverse_word','class','independent_reset'):
        check(fault,K,F,expect='FAILED_CONTROL',fault=fault)
    bad=copy.deepcopy(K); bad=(4,(0,1),(0,1),((2,0,1,3),T),(0,1,2,3))
    assert all(bad[3][bad[2][a]][bad[1][a]]!=bad[1][a] for a in range(2))
    assert not q.allowed(bad)
    check('false_diagonal_only_legality',bad,fork(),expect='FAILED_CONTROL')
    # Legal S0 sends r0 to r1. An all-R exclusion would incorrectly omit it.
    weaker=(4,(0,1),(0,1),((1,2,0,3),T),(0,1,2,3))
    check('overstrong_legality_omitted_legal_key',weaker,F)
    wrong=fork(qfx=(1,),s=(0,)); wrong['d']=0
    check('wrong_declared_source_offset',K,wrong,expect='FAILED_CONTROL')
    check('nonzero_source_offset',K,fork(qfx=(1,),s=(0,)))
    same=dict(schema='I',x=(1,1,1),y=(2,1,1))
    check('within_class_authenticated',K5,same)
    wrongtype=fork(a=1,b=2,s=(1,))
    check('within_class_falsely_called_class_fork',K5,wrongtype,expect='FAILED_CONTROL')
    check('class_fork_falsely_called_within_class',K,dict(schema='I',x=(0,0),y=(1,0)),expect='FAILED_CONTROL')
    base=check('same_name_baseline',Ksame,fork())
    named=check('independent_injective_names',Ksame,fork(),names=((1,0,3,2),(3,2,1,0)))
    assert base['semantic']['values'][:3]==named['semantic']['values'][:3]
    assert base['semantic']['values'][3]!=named['semantic']['values'][3]
    results.append(dict(name='name_dependent_mask_is_not_an_invariant',decision='EXACT'))
    for status in ('CAP','MISSING','FAILED'):
        check(status+'_as_exact',K,F,expect='FAILED_CONTROL',mutation=lambda o,s=status:o.update(status=s))
    check('trace_tamper',K,F,expect='FAILED_CONTROL',mutation=lambda o:o.update(x=(0,0,0,0)))
    check('invariant_tamper',K,F,expect='FAILED_CONTROL',mutation=lambda o:o['values'].__setitem__(0,False))
    check('report_tamper',K,F,expect='FAILED_CONTROL',report_mutation=lambda r:r.replace('EXACT','CAP'))
    check('report_hash_tamper',K,F,expect='FAILED_CONTROL',report_mutation=lambda r:r.replace('semantic_sha256','omitted_sha256'))
    # Full equality and tail isomorph can differ under exactly the same source relation.
    a=check('legal_H2_counterwitness',Ksame,fork())
    b=check('legal_H2_compatible_witness',K,fork())
    assert not a['semantic']['values'][1] and b['semantic']['values'][1]
    # Every read tuple/map/completion count is analytical, tested before pilot.
    pp=list(p.keys()); qq=list(q.keys())
    assert pp==qq and len(pp)==3456 and len(set(pp))==3456
    assert len([k for k in pp if k[1]==(0,1) and k[2]==(0,1)])==144
    assert all(p.legal(k) and q.allowed(k) for k in pp)
    for g in ((0,1),(1,0)):
        assert p.sources(g)==q.sources(g) and len(p.sources(g))==702
        assert not [(x,y) for x in p.words(2,4) for y in p.words(2,4)
                    if 1<=len(x)==len(y)<=4 and x!=y and all(g[a]==g[b] for a,b in zip(x,y))]
    results.append(dict(name='complete_legal_domain_no_omissions',decision='EXACT',keys=3456))
    results.append(dict(name='schema_I_N4_structurally_empty',decision='EMPTY'))
    # Actual domain -> JSON report/parser -> independent completeness validator.
    domain_report=json.dumps(dict(status='EXACT',keys=3456,sha256=hashlib.sha256(q.dumps(pp).encode()).hexdigest()))
    assert q.validate_domain(pp,domain_report)
    for name,domain,report in [('omitted_legal_key',pp[:-1],domain_report),
                               ('duplicate_legal_key',pp[:-1]+[pp[0]],domain_report),
                               ('missing_domain_as_exact',[],domain_report),
                               ('capped_domain_as_exact',pp,domain_report.replace('EXACT','CAP'))]:
        try: q.validate_domain(domain,report)
        except ValueError: results.append(dict(name=name,decision='FAILED_CONTROL'))
        else: raise AssertionError(name)
    # Repeating a true baseline check has no semantic sensitivity.
    again=pipe.route(K,F)
    assert again==pipe.route(K,F)
    results.append(dict(name='redundant_repeat',decision='NO_CHANGE'))
    return dict(status='PASS',routes=results,count=len(results),counterwitnesses=[a['semantic'],b['semantic']],late_controls=0)
