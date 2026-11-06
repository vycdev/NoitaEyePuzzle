"""Price complete mechanisms without turning failed source screens into passes."""
from m97_1149_models import *
def main():
    clock('stage2_count_diagnostics_before');rows=[];lf=math.lgamma(84)/math.log(10);l83=math.log10(83);q=math.log10(27/83)
    for d in read(R/'PROPOSALS1149.json')['designs']:
        n=d['id'];lo=hi=None;alias_note='';reach=27;nominal=None
        if n in ('H_CYCLE','H_CONTEXT','T_LINEAR','D_DIFFERENCE'):
            nominal=math.factorial(83);lo=hi=lf
            alias_note='All83named sites are reached by some legal source/history within the framing, so distinct sigma are distinct all-text functions.' if n!='D_DIFFERENCE' else 'Only53raw differences are reachable. Canonical all-text classes are83!/30!, not83!; unreachable sigma entries supply no paid entropy.'
            if n=='D_DIFFERENCE':lo=hi=lf-math.lgamma(31)/math.log(10)
        elif n=='H_IID':
            nominal=math.factorial(83)*12**1027;lo=1027*math.log10(12);hi=math.log10(nominal)
            alias_note='Lower bound12^1027distinct total functions with sigma fixed: choices are distinguishable using the3and4sized source classes. Upper bound is nominal83!*12^1027. Unvisited homophones create extra aliases, so no unsupported exact12fold quotient is used.'
        elif n.startswith('N_'):
            nominal=math.factorial(83);lo=0;hi=lf;reach=None
            alias_note='Greedy tokenization restricts valid token sequences. Reach83cannot be assumed at every prefix, and the later count is not reached after source rejection. Exact finite projection over canonical token streams is required if reopened.'
        elif n=='T_POLY':
            nominal=math.factorial(83)*82*83**2;lo=lf;hi=math.log10(nominal)
            alias_note='Fixed(u,v,w)=(1,0,0)contains83!different total functions. Nominal83!*82*83^2is a rigorous upper bound including possible coefficient/naming aliases.'
        elif n in ('F2','F3'):
            nominal=83**(166 if n=='F2' else 249)
            if n=='F2':lo=53*l83;hi=110*l83
            else:lo=27*l83;hi=193*l83
            reach=None
            alias_note='First-round function is queried only onA27inputs, so56of its83entries never add paid all-text entropy. F2exact canonical count is sum_(f inF83^27)83^|union_y({0..26}+f(y))|; lower subset f(y)=y leaves53independently observable gentries, upper83^(27+83). F3upper83^(27+83+83), lower83^27by f=g=0 and independent h(y), y inA27. Nominal round-table bits are disclosed but are not credited as distinct paid functions.'
        elif n=='F_WIDE':
            nominal=None;lo=2*729*l83;hi=2*(729+6889)*l83;reach=None
            alias_note='With first round0, second-round vector values on729A27^2halves independently change output, yielding at least83^(2*729)distinct all-text functions. Unqueried table entries are quotiented. This proves too many full-packet survivors; no PRNG or padding credit.'
        elif n=='CA_LINEAR':
            nominal=83**83;lo=0;hi=83*l83
            alias_note='Exact observable-state rank is checked separately; count is not reached after the fixed source contract fails.'
        elif n=='CA_REV':
            nominal=83**82;lo=0;hi=82*l83
            alias_note='Reversible full state does not prove observable output seed uniqueness;0..82log10(83)is an alias-class bound only.'
        elif n=='CA_RULE30':
            nominal=2**83;lo=0;hi=83*math.log10(2)
            alias_note='Binary seed count is exact; seven-bit modulo83stream collisions are not assumed absent. Alias classes bounded by2^83.'
        elif n=='B_RUNNING':
            M=len(book_tape());ph=sum(math.gcd(u,M)==1 for u in range(1,M));nominal=M*ph*math.factorial(83);lo=lf;hi=math.log10(nominal)
            lo=0;alias_note='Nominal upper allows book-period/naming aliases and unvisited sites. Lower count is conservatively0; no unproved book-stream coverage or seed uniqueness is credited.'
        else:
            nominal=len(corpus())*6806;lo=0;hi=math.log10(nominal);alias_note='Public offsets may produce identical address-class orders; nominal finite menu is an upper bound only.'
        row=dict(id=n,ordered_chain_status='NOT_REACHED_AFTER_EARLIER_REJECTION',nominal_key_count=str(nominal) if nominal is not None and n!='H_IID' else d['paid_key_count'],nominal_key_bits=math.log2(nominal) if nominal is not None else 4*6889*math.log2(83),all_text_class_log10_lower=lo,all_text_class_log10_upper=hi,alias_proof=alias_note,exact_reach=reach,admission_credit=False)
        if reach==27:
            row.update(expected_alias_classes1027_log10_interval=[lo+1027*q,hi+1027*q],expectation_identity='For every fixed causal injective27choice rule, each whole source sequence has one unique ciphertext and all are83range, so the acceptance image is27^1027. Sum over distinct total functions; no independent-key assumption.',expected_nominal_keys49_log10_upper=(math.log10(nominal)+49*q if nominal is not None else None))
        elif n.startswith('F'):
            row.update(expected_alias_classes1027_log10_interval=[lo+1027*q,hi+1027*q],expectation_identity='Feistel is a bijection per complete block and identity on residuals; fixed source size27^1027maps injectively into83^1027. Exact prefix expectation is83^-49 sum_K |projection49 E_K(A27^1027)|; partial block reach is not averaged.')
        rows.append(row)
    write(R/'COUNT_DIAGNOSTICS1149.json',dict(rule='COUNTGATE1141:E49>=1andEclasses1027<=1e-6. This supplementary pricing earns no admission credit after earlier ordered failures.',adapter=pin(ROOT/'scripts/m96_1141_countgate.py'),rows=rows,warning='Nominal key counts include syntactic aliases where disclosed. No nominal padding is credited; interval bounds are not exact numerical expectations. No random death bands are required or claimed for zero admitted designs.'))
    clock('stage2_count_diagnostics_complete')
if __name__=='__main__':main()
