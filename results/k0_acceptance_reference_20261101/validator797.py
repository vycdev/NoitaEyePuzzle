"""Separate consumer: physical permutations, rational bounds and rendered cells."""
from fractions import Fraction
from decimal import Decimal
import observer797 as O
def validate_rows(rows,text,state,label):
    import pipeline797 as P
    parsed,cells=P.parse_rendered(text);assert parsed==label
    expected=[]
    for row in rows:
        assert row['scope']=='IID_UNIFORM32_REFERENCE_ONLY' and row['seeded']=='PARTIAL'
        assert row['family_points']==row['actual_key_bits']==row['recovery_credit']==0
        if not row['letters']:expected.append([row['name'],row['domain'],'NA']+['NA']*8)
        for v in row['letters']:
            p=Fraction(int(v['numerator']),int(v['denominator']))
            assert 0<=Fraction(v['p'][0])<=p<=Fraction(v['p'][1])<=1
            assert 0<=Decimal(v['cap'][0])<=Decimal(v['cap'][1])<=1
            assert 0<=Decimal(v['cap_failure'][0])<=Decimal(v['cap_failure'][1])<=1
            if row['cap_count']<=8:
                cap=1-(1-p)**row['cap_count']
                assert Fraction(v['cap'][0])<=cap<=Fraction(v['cap'][1])
            expected.append([row['name'],row['domain'],str(v['letter']),v['numerator'],v['denominator'],*v['p'],*v['cap'],*v['cap_failure']])
    assert cells==expected
    assert parsed==P.finalizer(state)
    return len(cells)
def check_physical(s,read,distribution,nums,den):
    assert sum(distribution.values())==den and min(distribution.values())>0
    for a,r in enumerate(read):
        physical=sum(weight for cards,weight in distribution.items() if all(s[cards[p]]!=r for p in read))
        inverse=sum(weight for cards,weight in distribution.items() if cards.index(s.index(r)) not in read)
        assert physical==inverse==nums[a]
    return len(read)
