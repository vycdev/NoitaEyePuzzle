from common737 import *
import machines737 as M
import independent737 as I
import random
from fractions import Fraction

def authentic_key(k):
    n,A=k['n'],k['A'];domain=list(range(n));id=k['id']
    assert sorted(k['deck'])==domain
    if id=='THREE_BANK_TURNSTILE':assert 3*A<=n
    if id=='CENTRAL_TRANSLATIONS':assert k['deck']==[(x+k['q0'])%n for x in domain]
    for p in [*k['T'],*k['P'],*(v for r in k['pair'] for v in r)]:assert sorted(p)==domain
    if id=='TWO_BANK_INVOLUTION':
        for p in k['P']:
            assert p[-1]==n-1
            assert all(p[x]%2==x%2 for x in range(n-1))
    else:
        for p in [*k['T'],*k['P'],*(v for r in k['pair'] for v in r)]:
            assert set(p[:A])==set(range(A))
    return True

def controls():
    fixtures=[dict(id='hand_two_bodies',bodies=[[0,1,0,2,1,0],[1,0,1,2,0]],counts=[2,3,0,1,0,0,0,0,0,0,0],O=4,V=2),
      dict(id='hand_adjacent_and_gap3',bodies=[[0,0,1,0],[0,1,1]],counts=[1,1,0,0,0,0,0,0,0,0,0],O=1,V=1),
      dict(id='empty_opportunities',bodies=[[1],[2]],counts=[0]*11,O=0,V=0),
      dict(id='gap13_excluded',bodies=[[0,*range(1,13),0]],counts=[0]*11,O=0,V=0)]
    for q in fixtures:
        a=M.gaps(q['bodies']);b=I.gaps(q['bodies']);assert a==b
        assert a['counts']==q['counts'] and a['O']==q['O'] and a['V']==q['V'],q['id']
        assert a['Omega']==(q['O']/(q['O']+q['V']) if q['O']+q['V'] else None)
        q['derived']=a
    # Actual faulty implementations on unchanged primitive bodies.
    def wrong_off_by_one(bs):
        return [sum(s[t]==s[t+g+1] for s in bs for t in range(max(0,len(s)-g-1))) for g in range(2,13)]
    def wrong_swapped(bs):
        z=M.gaps(bs);return z['V']/(z['O']+z['V']) if z['O']+z['V'] else None
    def wrong_cross_body(bs):return M.gaps([sum(bs,[])])
    q=fixtures[0];expected=q['derived']
    mutants=[dict(name='off_by_one_gap',observed=wrong_off_by_one(q['bodies']),expected=q['counts']),dict(name='odd_even_swapped',observed=wrong_swapped(q['bodies']),expected=expected['Omega']),dict(name='cross_body_pairs',observed=wrong_cross_body(q['bodies']),expected=expected)]
    assert all(x['observed']!=x['expected'] for x in mutants)
    # Constructor audit precedes the first enumeration and derives support flags.
    accepted=[]
    for n,A in [(17,2),(17,3),(83,27),(83,30)]:
        for id in M.IDS:
            for mode in ('identity','active'):
                if id=='THREE_BANK_TURNSTILE' and 3*A>n:
                    try:M.key(id,n,A,mode)
                    except ValueError as e:accepted.append(dict(id=id,N=n,A=A,mode=mode,accepted=False,reason=str(e)));continue
                    raise AssertionError('invalid FI constructor accepted')
                k=M.key(id,n,A,mode,737001000+len(accepted));authentic_key(k)
                w=[0,1,0,1,1,0,*([2,1,0] if A>=3 else [0,1,0])]
                out,_=M.codec(k,w)
                assert I.codec(k,w)==out and I.codec(k,out,True)==w and M.codec(k,out,True)[0]==w
                accepted.append(dict(id=id,N=n,A=A,mode=mode,accepted=True,characters=len(w)))
    result=dict(status='PASS',hand_fixtures=fixtures,actual_wrong_consumers=mutants,constructor_attempts=len(accepted),constructor_accepted=sum(x['accepted'] for x in accepted),constructor_rows=accepted,generic_fixture_coherence=True,fields_derived_from_primitives=True,source_groups=0)
    save('PRIMITIVE_CONTROLS.json',result)
    return result

def census():
    out=[];chars=0;words=0
    for id in M.IDS:
        for mode in ('identity','active'):
            k=M.key(id,17,2,mode,737010000+2*M.IDS.index(id));authentic_key(k)
            counts=[0]*11;opps=[0]*11;double_words=0
            for w in itertools.product(range(2),repeat=13):
                s,_=M.codec(k,w)
                assert I.codec(k,w)==s and I.codec(k,s,True)==list(w),(id,mode,w)
                first=M.gaps([s]);second=I.gaps([s]);assert first==second
                counts=[a+b for a,b in zip(counts,first['counts'])]
                opps=[a+b for a,b in zip(opps,first['opportunities'])]
                double_words+=any(a==b for a,b in zip(s,s[1:]));chars+=len(w);words+=1
            O=sum(counts[1::2]);V=sum(counts[::2])
            row=dict(id=id,mode=mode,N=17,A=2,words=8192,characters=8192*13,gaps2_12=counts,opportunities=opps,O=O,V=V,Omega=O/(O+V) if O+V else None,words_with_double=double_words,key_pin=dict(seed=k['fixture_seed'],sha256=hashlib.sha256(json.dumps(k,sort_keys=True).encode()).hexdigest()))
            if mode=='identity':
                cage=['FRAME_SUM','FRAME_PRODUCT','SUFFIX_SHUTTER','DESCENT_SHUTTER','CAGE_COMMUTATOR','CENTRAL_TRANSLATIONS']
                if id in cage:assert counts==[22528]+[0]*10 and O==0 and V==22528
                if id=='TWO_BANK_INVOLUTION':assert O==0 and V==147456
                if id=='THREE_BANK_TURNSTILE':assert O==57344 and V==32768
                if id in ('FRAME_IDLE','CONJUGATE_ONLY'):assert counts==[4096*(13-g) for g in range(2,13)]
            if id in ('FRAME_SUM','FRAME_PRODUCT','SUFFIX_SHUTTER','DESCENT_SHUTTER','CAGE_COMMUTATOR','CENTRAL_TRANSLATIONS','TWO_BANK_INVOLUTION','THREE_BANK_TURNSTILE'):assert not double_words,id
            out.append(row);clock('stage2_census_'+id+'_'+mode)
    # A3 prevents the binary P0=I commutator degeneracy being mistaken for a test.
    k=M.key('CAGE_COMMUTATOR',17,3,'active',737011000)
    H,P=k['P'][1],k['P'][2]
    assert M.compose(H,P)!=M.compose(P,H)
    supplemental=0
    for w in itertools.product(range(3),repeat=7):
        s,_=M.codec(k,w);assert s==I.codec(k,w) and I.codec(k,s,True)==list(w)
        assert not any(a==b for a,b in zip(s,s[1:]));supplemental+=1
    save('PRIME_CENSUS.json',dict(status='PASS',prime=17,alphabet=2,reset_word_length=13,rows=out,total_original_words=words,total_independently_decoded_and_reencrypted_characters=chars,gap_counters_agree_every_word=True,A3_noncommuting_supplement=dict(words=supplemental,characters=7*supplemental,noncommuting=True),scope='Two explicit legal fixture keys per law, separately enumerated binary words; not an exhaustive key-law mean, not natural-source blocks.'))
    return out

def sigma(k,s,t):
    a,b=M.chart(k,s),M.chart(k,t)
    return [b[a.index(y)] for y in range(k['n'])]
def assert_suffix_covariance(k,s,t,w,burn):
    s=M.codec(k,w[:burn],state=s)[1];t=M.codec(k,w[:burn],state=t)[1];p=sigma(k,s,t)
    ticks=0
    for a in w[burn:]:
        assert all(M.emit(k,t,b)==p[M.emit(k,s,b)] for b in range(k['A']))
        assert sigma(k,s,t)==p
        M.advance(k,s,a);M.advance(k,t,a);ticks+=1
    return ticks

def covariance():
    prefixes=[(),(0,),(1,),(1,2),(2,1)];rows=[]
    for id,burn in [('SUFFIX_SHUTTER',3),('DESCENT_SHUTTER',1),('CAGE_COMMUTATOR',1),('TWO_BANK_INVOLUTION',0),('CENTRAL_TRANSLATIONS',0),('THREE_BANK_TURNSTILE',0)]:
        k=M.key(id,17,3,'active',737012000+M.IDS.index(id));starts=[M.codec(k,p)[1] for p in prefixes];cases=ticks=0
        for s,t in itertools.product(starts,repeat=2):
            for w in itertools.product(range(3),repeat=6):
                ticks+=assert_suffix_covariance(k,s,t,w,burn);cases+=1
        rows.append(dict(id=id,settling_bound=burn,prime=17,A=3,paired_prefix_cases=cases,all_reader_bank_ticks=ticks))
    for id in ('FRAME_IDLE','FRAME_SUM','FRAME_PRODUCT'):
        k=M.key(id,17,3,'active',737013000+M.IDS.index(id));starts=[M.codec(k,p)[1] for p in prefixes];cases=ticks=0
        for s,t in itertools.product(starts,repeat=2):
            for w in itertools.product(range(3),repeat=6):
                if 0 not in w:continue
                burn=w.index(0)+1;ticks+=assert_suffix_covariance(k,s,t,w,burn);cases+=1
        rows.append(dict(id=id,settling_bound='first common0 inclusive; conditional, no uniform bound',prime=17,A=3,paired_prefix_cases=cases,all_reader_bank_ticks=ticks))
    lassos=[]
    for id in ('FRAME_SUM','FRAME_PRODUCT'):
        for n,A in [(17,3),(83,27)]:
            k=M.key(id,n,A,'active',737014000+M.IDS.index(id));left=M.initial(k);right=M.codec(k,[1]*n)[1]
            assert left['D']==right['D']
            for burn in (0,1,3,n,2*n):
                W=3*math.ceil((burn+n)/3);w=[1]*W+[0]+[1]*n
                x=M.codec(k,w,state=left)[0];y=M.codec(k,w,state=right)[0]
                assert x[:W+1]==y[:W+1]
                assert len(set(x[burn:W]))==n
                assert not I.equality_kernel(x[burn:],y[burn:])
                lassos.append(dict(id=id,N=n,A=A,claimed_burn=burn,delayed_close=W,preclose_all_labels=n,first_unequal=next(i for i,(a,b) in enumerate(zip(x,y)) if a!=b),kernel_conflict=True))
    twosided=[]
    for id in ('LEFT_CYCLIC','LEFT_DIHEDRAL','CONJUGATE_ONLY'):
        for n,A in [(17,3),(83,27)]:
            period=2*n if id=='LEFT_DIHEDRAL' else n
            found=False
            for attempt in range(100):
                k=M.key(id,n,A,'active',737015000+M.IDS.index(id)*1000+attempt)
                s=M.initial(k);t=M.codec(k,[1])[1]
                x,s_end=M.codec(k,[0]*period,state=s);y,t_end=M.codec(k,[0]*period,state=t)
                assert s['D']==s_end['D'] and t['D']==t_end['D']
                if I.equality_kernel(x,y):continue
                witness=next((i,j) for i in range(period) for j in range(i) if (x[i]==x[j])!=(y[i]==y[j]))
                twosided.append(dict(id=id,N=n,A=A,seed=k['fixture_seed'],period=period,prefixes=[[],[1]],common_symbol=0,kernel_conflict_pair=list(witness),outputs=[x,y],state_period_exactly_replays=True,consequence='No finite uniform settling for this supported key: every length-period window recurs forever.'))
                found=True;break
            assert found,(id,n)
    save('COVARIANCE.json',dict(status='PASS',finite_or_conditional=rows,arbitrary_delay_lassos=lassos,two_sided_periodic_output_counterexamples=twosided,IP198_scope='Full-deck centralizer iff proved in THEORY; periodic equality-kernel witnesses additionally refute uniform output settling for the exhibited keys.'))
    return rows

def no_double_witnesses():
    rows=[]
    for n,A in [(17,3),(83,27),(83,30)]:
        for id in ('FRAME_IDLE','LEFT_CYCLIC','LEFT_DIHEDRAL','CONJUGATE_ONLY'):
            k=M.key(id,n,A,'identity',737016000+len(rows));word=[1,1] if id=='FRAME_IDLE' else [0,0]
            if id in ('LEFT_CYCLIC','LEFT_DIHEDRAL'):
                fixed={0:0 if id=='LEFT_CYCLIC' else 1,n//2:n-1}
                free=iter(x for x in range(n) if x not in fixed.values())
                k['deck']=[fixed[x] if x in fixed else next(free) for x in range(n)]
            authentic_key(k);out,_=M.codec(k,word)
            assert out[0]==out[1] and I.codec(k,word)==out and I.codec(k,out,True)==word
            rows.append(dict(id=id,N=n,A=A,word=word,output=out,deck=k['deck'],legal_key=True,positive_mass='1 for FRAME_IDLE nonclosing11; >=1/(N(N-1)) for the prescribed partial deck in two-sided laws;1/N! for conjugation identity',separate_physical_replay=True))
    save('NO_DOUBLE_WITNESSES.json',dict(status='PASS',rows=rows))

def masks():
    left=[0,1]*12+[0,0,1,1]+[0,1,0,1]+[0,0,1,1]+[0,1]*6+[0]
    right=[0,1]*12+[1,1,0,0]+[0,1,0,1]+[1,1,0,0]+[0,1]*6+[0]
    target=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
    assert len(left)==len(right)==49
    out=[]
    for n,A in [(17,2),(83,27),(83,30)]:
        for id in M.IDS:
            if id=='THREE_BANK_TURNSTILE' and 3*A>n:
                out.append(dict(id=id,N=n,A=A,constructible=None,reason='No legal FI30 constructor; not0 successes.'));continue
            for attempt in range(100):
                k=M.key(id,n,A,'identity',737020000+M.IDS.index(id)*1000+attempt)
                if id in ('LEFT_CYCLIC','LEFT_DIHEDRAL'):
                    random.Random(k['fixture_seed']).shuffle(k['deck'])
                x=M.codec(k,left)[0];y=M.codec(k,right)[0]
                if [a==b for a,b in zip(x,y)]!=target:continue
                assert I.codec(k,left)==x and I.codec(k,right)==y
                assert I.codec(k,x,True)==left and I.codec(k,y,True)==right
                no_double=not any(a==b for s in (x,y) for a,b in zip(s,s[1:]))
                out.append(dict(id=id,N=n,A=A,constructible=True,seed=k['fixture_seed'],attempts=attempt+1,mask='24=,4!=,4=,4!=,13=',no_adjacent_doubles_on_this_pair=no_double,deck=k['deck'] if id.startswith('LEFT_') else None,physical_replay=True));break
            else:raise AssertionError(('mask construction not established',id,n,A))
    save('MASK_CONSTRUCTIONS.json',dict(status='PASS',source_pair=[left,right],rows=out,report_only=True,natural_probability='UNESTIMATED; no source cohort',no_double_scope='A passing pair does not repair a law with another legal adjacent-double witness.'))

def native_spectra():
    lengths=[98,102,117,101,136,123,118,119,113];out=[]
    for A in (27,30):
        exact=[]
        for g in range(2,13):
            intersection=sum(1 for a in range(A) if (a-g*41)%83 in range(A))
            p=Fraction(intersection,A*A);op=sum(max(0,n-g) for n in lengths)
            exact.append(dict(gap=g,reader_intersection=intersection,probability=str(p),opportunities=op,expected_count=str(p*op)))
        O=sum(Fraction(x['expected_count']) for x in exact if x['gap']%2)
        V=sum(Fraction(x['expected_count']) for x in exact if not x['gap']%2)
        assert O==0 and V>0
        out.append(dict(N=83,A=A,rows=exact,O=str(O),V=str(V),Omega=0,first_possible_odd_overlap=85-2*A,source='iid uniform only for positive even expected denominator; zero odd possible pairs holds for every input at this support key'))
    save('NATIVE_GAP_FORMULAE.json',dict(status='PASS',cage_identity_support=out,three_bank_expected_Omega='1946/3838',three_bank_FI30='INVALID_CHANNEL',opportunities=dict(odd=4820,even=5784)))

def main():
    clock('stage2_before');checkseal('STAGE1_FREEZE.json');seal('PRE_TOY_SEAL.json')
    controls();clock('stage2_controls_checkpoint')
    census();clock('stage2_prime_census_checkpoint')
    covariance();no_double_witnesses();masks();native_spectra()
    save('STAGE2_MECHANICAL_CHECKPOINT.json',dict(status='PASS',menu_frozen=False,source_blocks_generated=0,raw_eye_reads=0,all_twelve_reviewed=True))
    clock('stage2_mechanical_checkpoint')

if __name__=='__main__':main()
