"""Pre-Eye analytic supplements: fixed-frame endpoint languages, not seed entropy."""
from kc1152_k0count import ball,allowed
from kc1152_count import api,screen
from kc1152_models import *
def report(label,M,Q,proof):
    out=api()['admission_report'](label=label,mechanical_count=M,naming_count=Q,alias_classes=M*Q,reach=[27],first_death=lambda x:None,proof=proof)
    out['generic_api_uniform_survive49_unusable']=out.pop('uniform_survive49')
    out.update(classification='DIES_ON_ANY_TEXT' if out['expected_random_survivors49']['log10']<0 else 'IDENTIFIABLE' if out['admitted'] else 'PAD_LIKE',horizon_status='NOT_RUN; None means unresolved, not measured survival. Analytic supplement only.')
    return out
def single_action_invariant(P):
    rs=banks();hits=[]
    for r in rs:
        p=r;row=[]
        for t in range(1,84):
            p=P[p]
            if p in rs:row.append((t,rs.index(p)))
        hits.append(tuple(row))
    return tuple(hits)
def main():
    clock('stage2_analytic_supplement_before')
    write(R/'SUPPLEMENT_DECLARATIONS1152.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),before_Eye=True,models=['CL_ALL_FREE','TC_m2_m4_m6_m8_m12_m16_m20_m24_FIXEDFRAME_T0ID_FREE','K0Q_FIXEDFRAME_W14_13_T0ID_FREE'],CL='All27^4keyword words, free83!names; prove independent keyword-slot identification with single-action reader-orbit invariants and full orbit under the seven slot0actions before claiming exact classes.',finite_m='S(p)=p+1mod83, readers3a,T0=id; every otherT is even distance<=m with exact no-double legality. This is a legal endpoint-language slice of the committed m-transposition encrypter, not its correlated32bitPRNGseed image. The largest admitted member of the declared nested2/4/6/8radius menu is reported; no claim of a global largest possible artificial subset.',Q='Same S/readers, F=R plus the14smallest R+1 sites; WF first14Fsites on the S cycle from0, WN first13complementFsites. Every T acts inside W=WF union WN with even distance<=8; T0=id. Q short-arc P condition checked exactly. Same frame also witnesses the corresponding P support law.'))
    rows=[];Q=math.factorial(83)
    # Four slots are independently visible through a single repeated source
    # letter, if these reader-orbit signatures distinguish all27values.
    slot_witnesses=[]
    for slot in range(4):
        chosen=None
        for a in range(slot,27,4):
            sigs=set()
            for v in range(27):
                w=[0]*4;w[slot]=v;P=actions('CL',tuple(w))[a]
                sigs.add(single_action_invariant(P))
            if len(sigs)==27:chosen=dict(slot=slot,letter=a,distinct_values=27);break
        slot_witnesses.append(chosen)
    # A single CL action's root orbit is a sufficient full-deck observation
    # condition. If it fails, use the whole generated graph (all slots) only
    # for a conservative status; do not invent an alias count.
    orbit_sizes=[]
    for v in range(27):
        P=actions('CL',(v,0,0,0))[0];seen={0};p=P[0]
        while p not in seen:seen.add(p);p=P[p]
        orbit_sizes.append(len(seen))
    group_orbit_sizes=[]
    for v in range(27):
        act=actions('CL',(v,0,0,0));order=[0];seen={0}
        for p in order:
            for a in range(0,27,4):
                q=act[a][p]
                if q not in seen:seen.add(q);order.append(q)
        group_orbit_sizes.append(len(seen))
    if all(slot_witnesses) and min(group_orbit_sizes)==83:
        r=report('CL_ALL_FREE',27**4,Q,dict(paid='27^4 independent source-keyword slots and83!initialnamings.',aliases='Each keyword slot is uniquely determined by its documented single-action reader-orbit invariant, so conjugacies fixing named readers cannot change any slot. The seven slot0actions reach all83sites for every possible slot0value, independent of the other slots, so all glyph names are observable. All named maps distinct.',reach='27 distinct readers at every legal prefix.'))
        r.update(slot_witnesses=slot_witnesses,action0_root_orbits=orbit_sizes,slot0_group_root_orbits=group_orbit_sizes,screens=screen(actions('CL',(0,0,0,0))))
    else:
        r=dict(label='CL_ALL_FREE',classification='NOT_MEASURED',slot_witnesses=slot_witnesses,action0_root_orbits=orbit_sizes,paid_upper_bits=math.log2(Q)+4*math.log2(27),E49_log10_paid=math.log10(Q*27**4)+49*math.log10(27/83),Eclasses1027_log10_upper=math.log10(Q*27**4)+1027*math.log10(27/83),scope='Safe upper bound proves the1027inequality, but a complete exact alias certificate is not supplied by this sufficient invariant. Do not pass nominal count as exact classes.')
    rows.append(r)
    for m in [2,4,6,8,12,16,20,24]:
        per=allowed(83,27,m);r=report(f'TC_m{m}_FIXEDFRAME_T0ID_FREE',per**26,Q,dict(paid='26independent legal per-letter even distance<=m endpoints; T0identity, fixed83cycleframe/readers; no tape multiplicity.',aliases='Pure0probes and a then0probes determine all names and action entries; all named maps distinct.',reach='27distinctreaders in a permutation deck.',endpoint='Unsigned Stirling coefficients by transposition distance; exact even m supported by inverse-pair padding. Positive support of the m-swap word language, not the finite seeded/capped joint image.'))
        r['allowed_endpoints_per_letter']=per;rows.append(r)
    rs=set(banks());F=rs|set(sorted({r+1 for r in rs})[:14]);N=set(range(83))-F
    WF=sorted(F)[:14];WN=sorted(N)[:13];W=set(WF+WN);P={p for p in F if (p+1)%83 in rs}
    assert len(F)==41 and len(W)==27 and P<=set(WF)
    B=ball(27);fix=ball(26);off=(B-fix)//26;rw=len(rs&W)
    factors=[B-rw*off if (3*a-1)%83 in W else B for a in range(1,27)]
    M=math.prod(factors);r=report('K0Q_FIXEDFRAME_W14_13_T0ID_FREE',M,Q,dict(paid='Independent exact eight-swap legal endpoints on the declared27site support;26actions,T0identity; fixed legalQframe.',aliases='Fixed action0 is the83cycle, giving the same pure0/a0 observation certificate as TC8. Every named map is distinct.',reach='27distinctreaders at each valid prefix.',endpoint='OutsideWfixed. For t in W outsideR, subtract |W intersection R| equal offdiagonal-preimage masses from the27site ball; t outsideW admits every endpoint.'))
    bits=r['mechanical_bits']+r['naming_bits'];upper=1027*math.log2(83/27)-math.log2(1e6)
    r.update(F=sorted(F),WF=WF,WN=WN,P=sorted(P),readers_inside_W=rw,endpoint_factor_counts=dict(collections.Counter(map(str,factors))),naming_bits_to_remove_for_window=math.ceil(bits-upper),optimistic_independent_known_plaintext_cells=math.ceil((bits-upper)/math.log2(27)),crib_qualification='An optimistic iidknown-cell count, not an exact crib-conditioned admission result. Copied shared openings provide42distinctpositions, not132independent source letters. No fallback crib route is needed because A4_BLOCK3qualifies and passes its fresh gate.')
    # An explicit legal crossing insideW gives both mechanism witnesses.
    S=list(range(1,83))+[0];T=list(range(83));T[1],T[3],T[4]=3,4,1
    act=[tuple(S) for _ in range(27)];act[1]=tuple(S[T[p]] for p in range(83));r['screens']=screen(act)
    assert {1,3,4}<=W and all(act[a][p]!=3*a for a in range(27) for p in banks())
    rows.append(r)
    write(R/'COUNT_SUPPLEMENT1152.json',dict(reports=rows,before_Eye=True,classification_scope='Exact declared endpoint submodels. Larger positive-support endpoint families containing a PAD_LIKE subset cannot pass the upper window, but finitePRNGsampler/cap images need their own audit.'))
    for r in rows:print(r['label'],r['classification'],r.get('expected_random_alias_classes1027',{}).get('log10'),flush=True)
    clock('stage2_analytic_supplement_checkpoint',models=len(rows))
if __name__=='__main__':main()
