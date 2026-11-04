"""Preplant persona/novelty record for bounded-key Noita puzzle machines."""
from m73_1007_common import *
PERSONAS=['Orthodontic archwire technician','Polymer extrusion die toolmaker','Numismatic die-link analyst','Fountain-pen feed designer']
SPECS=[
('LIN3',0,True,'Three-contact archwire sum','r=(a+u*p+v*pp+w*ppp) mod27; x+=m*(r+1).','IM6-M08','A rolling three-letter rank filter replaces the old context-selected read chart; no card names or bank are free.'),
('SQ3',0,True,'Quadratic spring preload','r=(a+u*p²+v*pp²+w*ppp²) mod27; x+=m*(r+1).','IM6-M09','Squares of the three previous literal letter indices drive an invertible current-letter rank, rather than choosing a keyed chart.'),
('MIR3',0,True,'Occlusion-controlled reversal','r=(s*a+u*p+v*pp+w*ppp) mod27, s=(-1)^((p+pp+ppp) mod2); x+=m*(r+1).','IM16-DC3','The finite context reflects current-letter rank only; the persistent state is one83-site sum, with a complete paid keyword.'),
('CROSS3',1,True,'Cross-channel die shear','r=(a+u*p*pp+v*pp*ppp+w*ppp*p) mod27; x+=m*(r+1).','IM6-M09','Bilinear adjacent history contacts make a specific nonlinear rank filter with a whole-domain inverse.'),
('XOR3',1,True,'Binary lamination contacts','r=(a+u*(p xor pp)+v*(pp xor ppp)+w*(ppp xor p)) mod27; x+=m*(r+1).','IM6-M09','Bitwise history contacts are fixed and paid; this is a finite-context input transducer, not a PRNG deck expansion.'),
('AFF',1,False,'Noncommuting melt orientation','x+=m*s*(1+(a+w) mod27); s*=2^(1+(u*a+v) mod27) mod83.','IM6-M01','Explicit bounded-key recovery extension of the old affine right cocycle; no new abstract group claim.'),
('LEAK',2,True,'State-dependent punch exclusion','r=(a+u*p+v*pp+w*ppp) mod27; x+=m*(1+(r+x) mod82).','M71-DD','The current83-site state changes the nonzero step alphabet, avoiding the zero/one collision of a second integrator.'),
('HOMO',2,False,'Rotating die-punch homophones','Letters0,1 have four slots and2..26 have three; rotate their own occurrence counters; apply the paid numeric naming.','M71-HC','A27/versioned count allocation extends the earlier rotating homophone proposal; it is not a new principle.'),
('ACC',2,True,'Two coupled punch accumulators','r=(a+u*p+v*pp+w*ppp) mod27; x+=m*(1+(vstate+r) mod82); vstate=(vstate+r) mod83.','M71-DD','Nonzero rank ejection makes the two-register source mapping injective for every state; the old DDS zero-step alias is removed.'),
('EXCL',3,True,'Capillary excluded-label rank','r=(a+27*p+u*pp+v*ppp+w) mod82; raw=the rth label after deleting previous raw label; x=raw.','M43-02','A one-output-per-letter finite-context exclusion code replaces interval arithmetic; its entire26-bit-plus naming prior is enumerated.'),
('CARRY',3,True,'Three-letter capillary carry','r=(a+carry) mod27; carry=floor((u*p+v*pp+w*ppp)/27); x+=m*(r+1).','M71-PL','The carried quantity is a bounded overwritten plaintext-history quotient, not an81-site output punctuation state.'),
('PHASE',3,False,'Three-channel feed comb','Three fixed27-letter channels, with two extra SPACE homophones alternating at the first two phases.','M71-TC','Direct phase homophones extend the earlier warning-lamp rule; no scoped novelty credit.')]
def main():
    assert not (R/'PROPOSALS1007.json').exists()
    lines=(ROOT/'notes/IDEAS.md').read_text().splitlines(); maptext=(ROOT/'data/research-map.json').read_text()
    note_paths=sorted(set((ROOT/'notes').glob('*MARATHON*.md'))|set((ROOT/'notes').glob('RAPID_FIRE*.md')))
    notes={str(p.relative_to(ROOT)):p.read_text() for p in note_paths}
    # Exact occupation and distinctive component searches, before seeing plants.
    terms=['orthodont','extrusion die','numismatic','fountain-pen','fountain pen']
    collisions={t:[p for p,s in notes.items() if t in s.lower()] for t in terms}
    assert not any(collisions.values()),collisions
    rows=[]
    for j,(ident,role,new,title,formula,nearest,why) in enumerate(SPECS):
        hits=[(i+1,s)for i,s in enumerate(lines)if nearest.lower() in s.lower() and s.startswith('|')]
        assert hits,nearest
        # DC3's own row, rather than a later passing mention.
        if nearest=='IM16-DC3':hits=sorted(hits,key=lambda x:0 if '/ IM16-DC3 |' in x[1] else 1)
        line,quote=hits[0]
        rows.append(dict(index=j,id='M73-'+ident,persona=PERSONAS[role],title=title,novelty='NEW_SCOPED'if new else'EXTENSION',nearest=dict(path='notes/IDEAS.md',line=line,quote=quote),distinction=why,mechanism=formula,
          alphabet='A27 literal a-z then SPACE',naming='N(x)=(x^3+b) mod83; affine impulse multiplier m is paid. Direct-output models apply N(m*raw mod83).',
          reset='Every933 body resets x=q, slope=1, last3 letters=SPACE, carry=0; counters and phase reset deterministically.',
          labels83='Numeric raw states0..82 pass through a bijection. Occupancy of all83 is tested, never assumed.',
          no_doubles='Integrated ranks are nonzero modulo83; exclusion deletes the prior label. Homophone/phase mechanisms rotate distinct slots. Exact predicate tested on both plants.',
          openings='Deterministic reset and injective current-letter rank preserve all36 exact prefix forks; physical test decides any exceptional direct rule.',
          isomorphs='For rank sums, after at most4common history letters, states differ by one translation conjugated through N. AFF uses one affine relabelling under common right updates. State-dependent/direct alternatives have no guarantee and must pass both copied-passage screens.',
          consumer=dict(type='crib-free complete-key census',fields='u,v,w in0..26; m in1..82; q,b in0..82',keys=27**3*82*83**2,bits=math.log2(27**3*82*83**2),max_single_worker_seconds=1200,crib_letters=0,shape_reference=188,selection='Highest fixed public-training trigram log score among all complete legal keys; ties lowest key. No partial output or source coordinates.'),
          matched_null='Unchanged959 NULLS_SOUND /904/759 Eye-parent builder, same body histograms/openings/forks/no doubles and all18isomorph blocks plus borders. Same whole-key consumer.',
          screen='Exactly two fixed933framed natural-prose plants with18copied34-letter passages, preceding6letters; require all83labels, no doubles, all36forks, >=16/18shifted pattern copies and Pearson<=159644/1027 in both. FullE1/W1mask reported, never filtered.'))
    out=dict(before_any_new_plant=True,personas=PERSONAS,persona_collisions=collisions,proposal_count=len(rows),new_scoped=sum(x['novelty']=='NEW_SCOPED'for x in rows),leading_family_crib_menus=0,leading_family_solver_formulations=0,nearest_scope='Concrete complete key/formula relative to this repository; not worldwide novelty or twelve independent abstract families.',rows=rows,
       inputs=dict(ideas_sha256=sha(ROOT/'notes/IDEAS.md'),map_sha256=sha(ROOT/'data/research-map.json'),notes={p:sha(ROOT/p)for p in notes}),stage_limits_seconds=[900,3300,5700,10200,12900,14400],
       resource_plan='One serial numerical worker. At most6gates, in proposal order after structure/controls/pilot. A full call1200s maximum; measure throughput on non-Eye synthetic controls before pilot freeze; pre-freeze exact algebraic quotient acceleration allowed, every nominal key still accounted. Unaffordable survivors are deferred with a precise remaining-time blocker, never rejected.')
    write(R/'PROPOSALS1007.json',out)
    txt=['# PROPOSALS1007: four new perspectives, twelve bounded-key puzzle attacks','',f'{len(rows)} proposals; {out["new_scoped"]} scoped new. All are non-leading-family, crib-free mechanisms; no188-letter source menu or free83!naming. The five contact laws are one finite-memory family, not five independent abstract cipher families.','']
    for x in rows:
        txt+= [f'## {x["id"]}: {x["title"]}', '',f'Persona: {x["persona"]}. {x["novelty"]}. {x["mechanism"]}', '',f'Nearest prior, quoted from IDEAS line{x["nearest"]["line"]}:', '',x['nearest']['quote'],'',x['distinction'],'',x['isomorphs'],'']
    txt+=['Every proposal uses the complete paid domain of11,119,? nominal keys (the exact integer is authoritative in JSON), below2^34, a1200s single-worker call cap, and fixed training-trigram selection. No guess or long exact crib reaches the consumer. All output naming and reset fields are paid; no arbitrary deck/letter permutation/seed is added.','', 'The two fixed plants must meet occupancy, near-flatness, no doubles, all openings and>=16/18nonzero-offset copied-pattern checks. The49-position mask24=,4!=,4=,4!=,13= is report-only. Matched nulls preserve the actual parent histograms, reset forks and18isomorphs with the pinned959policy. All source-only conditioning retries are recorded.']
    txt=[s.replace('11,119,?',f'{27**3*82*83**2:,}')for s in txt]
    (R/'PROPOSALS1007.md').write_text('\n'.join(txt)+'\n')
    clock('stage1_proposals_checkpoint',count=len(rows),new_scoped=out['new_scoped'])
if __name__=='__main__':stage('stage1_proposals',main)
