"""Independent semantic consumer: parse actual report BEFORE any oracle access.

Shares only recipes/schema with producers. Does not import probability algorithms.
All rejected controls are honest interface/integrity sensitivity, not null power.
"""
import json,hashlib
from pathlib import Path
from fractions import Fraction as Q
from itertools import product

def canon(x): return json.dumps(x,sort_keys=True,separators=(',',':'))+'\n'
def pin(p): return dict(bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def reverse(w): return w[::-1] if w!='~' else '~'
def expected_words(): return ['~']+[''.join(w) for l in range(1,5) for w in product('01',repeat=l)]
def assess(m,law):
    n=len(m['P']); K=[[Q(x) for x in row] for row in m['P']]
    q=list(map(Q,m['rho'])); pi=list(map(Q,m['pi'])); t=m['theta']
    assert len(q)==len(pi)==len(t)==n and all(len(row)==n for row in K),'DIMENSION'
    assert all(x>=0 for row in K for x in row) and all(sum(row)==1 for row in K),'KERNEL'
    assert sum(q)==sum(pi)==1 and min(q+pi)>=0,'OCCUPANCY'
    assert sorted(t)==list(range(n)) and all(t[t[i]]==i for i in range(n)),'THETA'
    stationary=all(sum(q[i]*K[i][j] for i in range(n))==q[j] for j in range(n))
    pi_valid=all(sum(pi[i]*K[i][j] for i in range(n))==pi[j] for j in range(n))
    db=all(q[i]*K[i][j]==q[j]*K[j][i] for i in range(n) for j in range(n))
    generalized=all(q[t[i]]==q[i] for i in range(n)) and all(q[i]*K[i][j]==q[t[j]]*K[t[j]][t[i]] for i in range(n) for j in range(n))
    if m['kind']=='state':
        assert len(m['g'])==n and set(m['g'])<={0,1},'READER'
        edge_even=False; theta_even=all(q[i]==0 or m['g'][i]==m['g'][t[i]] for i in range(n))
    else:
        assert m['kind']=='edge' and len(m['e'])==n and all(len(r)==n and set(r)<={0,1} for r in m['e']),'READER'
        edge_even=all(q[i]*K[i][j]==0 or m['e'][i][j]==m['e'][j][i] for i in range(n) for j in range(n))
        theta_even=all(q[i]*K[i][j]==0 or m['e'][i][j]==m['e'][t[j]][t[i]] for i in range(n) for j in range(n))
    probs={w:Q(p) for w,p in law.items()}
    bad=[dict(word=w,p=law[w],reverse_p=law[reverse(w)]) for w in expected_words() if probs[w]!=probs[reverse(w)]]
    return dict(stationary=stationary,pi_valid=pi_valid,detailed_balance=db,
                state_contract=stationary and db and m['kind']=='state',
                edge_even=edge_even,edge_contract=stationary and db and edge_even,
                generalized_balance=generalized,theta_even=theta_even,
                pair_symmetric=all(probs[w]==probs[reverse(w)] for w in ('00','01','10','11')),
                ordinary_symmetric=not bad,zero_words=sum(p==0 for p in probs.values()),
                witnesses=bad)

def summary(objects,verdicts):
    return dict(schema=830,complete=True,models=len(objects),rows=sum(len(x['law']) for x in objects),
                state_contracts=sum(v['state_contract'] for v in verdicts.values()),
                edge_contracts=sum(v['edge_contract'] for v in verdicts.values()),
                asymmetric_models=sum(not v['ordinary_symmetric'] for v in verdicts.values()),
                zero_words=sum(v['zero_words'] for v in verdicts.values()),
                scope='EXACT_FINITE_CORROBORATION_ONLY')

def parse_report(path):
    lines=path.read_text().splitlines(); assert lines[0]=='# Step830 exact finite path report' and lines[1]=='```text' and lines[-1]=='```','REPORT_FRAME'
    objects=[]; verdicts={}; total=None; current=None
    for line in lines[2:-1]:
        parts=line.split('\t'); tag=parts[0]
        if tag=='MODEL':
            assert len(parts)==3 and parts[1] not in {x['model']['id'] for x in objects},'REPORT_MODEL'
            current={'model':json.loads(parts[2]),'law':{}}; assert current['model']['id']==parts[1]
            objects.append(current)
        elif tag=='WORD':
            assert len(parts)==4 and current and current['model']['id']==parts[1] and parts[2] not in current['law'],'REPORT_WORD'
            current['law'][parts[2]]=parts[3]
        elif tag=='VERDICT':
            assert len(parts)==3 and parts[1] not in verdicts,'REPORT_VERDICT'
            verdicts[parts[1]]=json.loads(parts[2])
        elif tag=='TOTAL':
            assert len(parts)==2 and total is None,'REPORT_TOTAL'; total=json.loads(parts[1])
        else: raise AssertionError('REPORT_UNKNOWN_LINE')
    return objects,verdicts,total

def consume(root,expected_models,oracle=None):
    root=Path(root); audit=[]
    def mark(s):
        audit.append(s); (root/'CONSUMER_TRACE.json').write_text(canon(audit))
    mark('FINAL_CONSUMER_ENTERED')
    objects,verdicts,total=parse_report(root/'REPORT.md'); mark('ACTUAL_REPORT_PARSED')
    obj=json.loads((root/'OBJECT.json').read_bytes()); decision=json.loads((root/'DECISION.json').read_bytes())
    assert obj==dict(schema=830,objects=objects),'REPORT_OBJECT_DIFFERENCE'
    assert decision==dict(verdicts=verdicts,total=total),'REPORT_DECISION_DIFFERENCE'
    expected={m['id']:m for m in expected_models}
    assert [x['model']['id'] for x in objects]==list(expected),'MODEL_COVERAGE'
    assert set(verdicts)==set(expected),'VERDICT_COVERAGE'
    for item in objects:
        m=item['model']; law=item['law']; mid=m['id']
        assert m==expected[mid],'PHYSICAL_MODEL_DIFFERENCE'
        assert set(law)==set(expected_words()),'WORD_COVERAGE_INCLUDING_ZERO'
        for w,p in law.items():
            value=Q(p); assert 0<=value<=1 and p==str(value.numerator)+'/'+str(value.denominator),'PROBABILITY'
        assert law['~']=='1/1','EPSILON_MASS'
        for length in range(1,5):
            assert sum(Q(p) for w,p in law.items() if len(w)==length and w!='~')==1,'LENGTH_MASS'
        for w in expected_words():
            if w!='~' and len(w)<4:
                assert Q(law[w])==Q(law[w+'0'])+Q(law[w+'1']),'PREFIX_MARGINAL'
        v=assess(m,law)
        assert verdicts[mid]==v,'ASSUMPTION_OR_VERDICT_DIFFERENCE'
        if v['state_contract'] or v['edge_contract']:
            assert v['ordinary_symmetric'],'THEOREM_VIOLATION'
        if v['stationary']:
            for w in expected_words():
                if w!='~' and len(w)<4:
                    assert Q(law[w])==Q(law['0'+w])+Q(law['1'+w]),'STATIONARY_SUFFIX_MARGINAL'
    mark('PHYSICAL_SEMANTICS_AND_ALL_PATH_DECISIONS_CHECKED')
    assert total==summary(objects,verdicts),'TOTAL_DIFFERENCE'
    seals=json.loads((root/'SEAL.json').read_bytes())
    assert seals=={f:pin(root/f) for f in ('OBJECT.json','DECISION.json','REPORT.md')},'SEAL_DIFFERENCE'
    mark('RESEALED_BYTES_CHECKED')
    if oracle is not None:
        mark('ORACLE_COMPARISON_INSIDE_FINAL_CONSUMER')
        reference=json.loads((Path(oracle)/'OBJECT.json').read_bytes())
        assert obj==reference,'EXACT_ORACLE_DIFFERENCE'
    mark('ACCEPT')
    result=dict(status='PASS',rows=total['rows'],models=total['models'],trace=audit)
    (root/'CONSUMER.json').write_text(canon(result)); return result
