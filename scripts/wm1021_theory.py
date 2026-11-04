"""Exact ordering contracts and a descriptive disjoint-book source check."""
from wm1021_common import *
from wm1021_designs import *

def main():
    clock('stage1_theory_before')
    physical=module(ROOT/'scripts/rf1017_physical.py','wm_physical')
    sources=read(R/'SOURCES1021.json')['books'];texts={b['book']:(ROOT/b['path']).read_text()for b in sources}
    rng=random.Random(1021040000);samples=[]
    for A in [27,30]:
        bs=[b for b in sources if b['A']==A]
        for i in range(100):
            # Half24/half20, using unequal actual triple lengths in both cases.
            b,c=(0,1)if i%2==0 else(6,8);n=24 if i%2==0 else 20
            starts=[rng.randrange(len(texts[z['book']])-L[t])for z,t in zip(bs,[b,c])]
            rows=[[ABC[A].index(a)for a in texts[z['book']][off:off+L[t]]]for z,off,t in zip(bs,starts,[b,c])]
            conditioned=[rows[0][:],rows[1][:]];conditioned[1][:n]=conditioned[0][:n]
            key=dict(w=[rng.randrange(A),rng.randrange(A),0,0],q=rng.sample(range(83),83))
            samples.append(dict(A=A,books=[z['book']for z in bs],starts=starts,bodies=[b,c],n=n,raw=rows,conditioned=conditioned,key=key))
    write(G/'natural_pairs.json',samples)
    rates=[];structures=[];roundtrips=0;binary=0
    for s in menu():
        pis=[permutation(n,s)for n in L]
        for n in range(151):
            row=list(range(n));assert invert(transform(row,s),s)==row;roundtrips+=1
        for n in range(8):
            for row in itertools.product(range(2),repeat=n):assert invert(transform(list(row),s),s)==list(row);binary+=1
        eq=[]
        if s.get('wire')!='aligned':
            eq=[dict(bodies=[b,c],fork=n,original_pairs=[[pis[b][t],pis[c][t]]for t in range(n)],
                     original_fork=[pis[b][n],pis[c][n]])for b,c,n in TREE]
        mask=[dict(t=t,equal=t<24 or 28<=t<32 or 36<=t<49,
                   original_positions=[pis[0][t],pis[1][t]])for t in range(49)]
        copies=[dict(bodies=[b,c],positions=[[pis[b][s0+j],pis[c][t+j]]for j in range(n)])for b,s0,c,t,n in PAIRS]
        structures.append(dict(design=s['id'],permutations=pis,opening_constraints=eq,
            mask_coordinates=mask,mask_semantics='r(a1)=F1 F0^-1 r(a0); plaintext equality only when transported reader equals the same reader',
            conditional_copy_coordinates=copies,copy_semantics='Isomorphism alone forces no equal letters; these pairs apply ONLY under the additional same-plaintext-copy source hypothesis',
            aligned_scope='Displayed prefixes occur near END of emission chronology; no common-reset plaintext equalities follow'if s.get('wire')=='aligned'else'common resetBASE only'))
        raw=cond=wirecond=baseline=0;extra=[]
        for p in samples:
            b,c=p['bodies'];n=p['n'];a,z=p['raw'];aa,zz=p['conditioned']
            x,y=transform(a,s),transform(z,s);xx,yy=transform(aa,s),transform(zz,s)
            raw+=x[:n]==y[:n];cond+=xx[:n]==yy[:n]
            extra.append(sum(not(u==v and u<n)for u,v in zip(pis[b][:n],pis[c][:n])))
            if s.get('wire')=='aligned':
                k=p['key'];ct=physical.encrypt('M61_A4',k['w'],k['q'],[xx,yy],p['A'])
                display=cipher_from_emission(ct,s);wirecond+=display[0][:n]==display[1][:n]
                base=physical.encrypt('M61_A4',k['w'],k['q'],[aa,zz],p['A']);baseline+=base[0][:n]==base[1][:n]
        # A source-only finite check cannot classify arbitrary natural template
        # families. Report its strong prior mismatch without a family exclusion.
        rates.append(dict(design=s['id'],pairs=200,raw_required_plaintext_agreement=raw,
            common_opening_conditioned_agreement=cond,extra_equalities_min=min(extra),extra_equalities_max=max(extra),
            displayed_opening_after_end_encoding=wirecond if s.get('wire')=='aligned'else None,
            forward_cipher_baseline=baseline if s.get('wire')=='aligned'else None,
            zero_rate_one_sided95_upper=1-.05**(1/200)if cond==0 else None,
            source_diagnostic='OPENING_IMPLAUSIBLE_UNDER_DISJOINT_BOOK_COMMON_OPENING_PRIOR'if cond==0 else'PRIOR_NOT_REJECTED',
            status='OPEN',reason='Independent-book sampling is not a population model for related ceremonial/template texts; zero rates also occur without any transposition. No universal natural-text rejection.'))
    write(G/'mapped_structure.json',structures)
    write(R/'STRUCTURE1021.json',dict(lengths=L,openings=[24,20,9,5],pairs=PAIRS,
        full_coordinates_sha256=sha(G/'mapped_structure.json'),conditional_copy_count=len(PAIRS),
        mask='24=,4!=,4=,4!=,13=',all36_reset_openings=len(TREE)))
    write(R/'NATURAL_RATES1021.json',dict(samples_sha256=sha(G/'natural_pairs.json'),seed=1021040000,
        sources_sha256=sha(R/'SOURCES1021.json'),pairs=200,distinct_source_books=4,
        rows=rates,qualification='Raw pairs are disjoint books; conditioned pairs replace one20/24-character opening only. This measures a particular related-text prior. It does not make the18cipher isomorphs into plaintext copies.'))
    write(R/'ROUNDTRIPS1021.json',dict(all_length_roundtrips=roundtrips,complete_binary_words=binary,passed=True))
    proof='''# Ordering proof and historical death contracts1021

Write T(p)[t]=p[pi(t)], with pi a length-preserving bijection. For any fixed legal key k and common-reset cipher E, define E_T=E o T. Then E_T(p)=c iff E(T(p))=c. Thus the complete physical key set {k: D_k(c) is legal} is EXACTLY unchanged, for every ciphertext, not just the tested reduced cases. The text set is transported by T^-1. A later readability rejection may change; a physically empty key set cannot change. This proof applies separately to each frozen key prior/model. B2's empty key set does not exclude free-naming A4 or arbitrary deck ciphers.

For a crib on original positions S, the exact constraint is D_k(c)[t]=p[pi(t)] at pi(t) in S. Placing p[0:ell] unmodified at the cipher frontier adds a generally FALSE constraint. A tolerant positional cost must be charged once at these transported positions, preserving spelling classes and per-body error budget. The unchanged1011 certificate is evaluated on the complete encipher-order texts and keys; a bijection preserves character accuracy and transports each certified residual coordinate. It does not broaden that checker's leading-letter equivalence class.

For language, the adjacency is original j,j+1, not pi(t),pi(t+1). Scoring T^-1(D_k(c)) at a complete body is exact. The incremental adapter credits an original-order context only after every member is known, once; all full-body scores therefore equal the frozen model. LDS's ordering changes but no legal branch is deleted by language alone. Its finite cap can change the answer. ANNEAL additionally rewards decoded prefix depth and is heuristic; inverted scoring alone is not a completeness proof. Physical impossibility is never repaired by a language score.

ENDKEY_emit is EXACTLY REV: emit encrypted symbols in processing order. ENDKEY_aligned stores emissions in original slots and is R E R. A forward consumer applied to its stored wire sees R(c), not c; reverse the ciphertext before the usual decoder, then reverse the decoded text. E and R E R need not share any physical key or prefix depth on the SAME wire. This is the scoped reversal conjugacy already proved in835/837, not a new cipher family. End-derived key functions outside the frozen keyword domain are different models and are not silently covered.

Under one common reset, matching ciphertext prefixes force matching encipher-order letters by induction: same state plus the injective reader gives the same letter and next state. First forks force different letters. The full49-position mask AFTER a fork instead forces r(a1)=F1 F0^-1 r(a0), where F_b is the accumulated physical move; it does NOT force equal letters. Nor do18isomorphic ciphertext passages alone force plaintext copies. The coordinate receipt supplies both the necessary opening agreements and the18additional-source-hypothesis projections for every parameter and all nine actual lengths. For aligned end processing, displayed front prefixes are not reset prefixes; no such initial-state induction is valid there. Different1020CT/KEY per-body initial states also invalidate the BASE common-reset prefix induction.

Historical depth audit:966 M65_COMPLETION_DEPTH_TARGET explicitly uses first physically failing zero-based symbol over every paid key, per-body maxima; no crib or language.968 MARATHON66 and974 MARATHON67 likewise enumerate physical legality and report depth before their readability collector.998 GLYPH_GEOMETRY_ORDERS uses the same legality-first censuses with v3 downstream. Their names refer to naming/model menus, not plaintext pretranspositions. Those physical failure depths are invariant under any input-only T for the SAME model/key domain. B2/964 exposes aggregate body-order work counters, NOT per-body maxima; its saved histogram reaches82. It is incorrect to claim every key in every campaign literally fails by18. The rough18 is a cross-campaign description, not a universal bound. The1011/1017/1013 consumers also impose cribs (and1013 language ordering), so their rejection depths are not interchangeable with the legality-only statistic. A wrong front crib may break a perfectly legal true key at its first mismatch; this is precisely the blindness pilot's separate statistic.

Coverage:964 B2 has zero COMPLETE LEGAL keys, so all17nonaligned permutation parameters and ENDKEY_emit in this menu are already physically empty in that B2/A27/affine/933 domain. Other completed crib-free966/968/974/998 domains have the same invariance independently. No A4 free-naming, new c0 role, different key prior or aligned end-wire exclusion is borrowed.835/837 provide the end-wire theorem and controls but performed no Eye search. The only valid general claim is this conditional set identity.
'''
    (R/'PROOFS1021.md').write_text(proof)
    clock('stage1_theory_checkpoint',parameters=len(menu()),pairs=200,roundtrips=roundtrips,binary_words=binary)
if __name__=='__main__':main()
