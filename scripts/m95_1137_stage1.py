"""Persona/novelty audit and complete proposal rules, before experiments."""
from m95_1137_models import *
DESCRIPTIONS={
'CT_CHORD':('The previous two actually emitted numeric glyphs drive a triangular-plus-product chart offset. Read rank m*a+offset in the current body chart with the last physical output removed.','IM11-CF20, IM18-CA and1073deleted-symbol charts; this two-glyph chord readout is a new complete local rule.'),
'CT_CARRY':('Carry h mod82 adds emitted glyph+1 after each output; h selects the next deleted-output chart. Feedback uses named glyphs after affine naming, so naming and trajectory are jointly enumerated.','IM11-CF20 shift-register feedback and1073hole charts; new integrated named-glyph carry instead of a20bitshift register.'),
'CT_RUNSTACK':('Use the squared difference of the last two emitted glyphs plus a signed glyph term to select the next hole-chart rank; the sign is their order comparison.','IM18-CA finite ciphertext buffer; the ordered last-two comparison controls a signed row, a new complete rule, not a new feedback primitive.'),
'VOICE_LATCH':('Keep two mod82phase voices; read the selected voice, advance only it by1+(a+1)^2+(previous+1), and toggle on a space. Remove the last output from every chart.','1054-VOICE2 and963-MV2 are prior. The squared source-pair service and common deleted-output coupling define the new local rule.'),
'VOICE_SERVICE':('Two phase voices as above, but the next service choice is vowel(a) XOR change(a,previous). Both voices share one last-output exclusion chart.','963multi-voice and IM10-TI interleaving are prior; source-category/change arbitration without two mutable decks is new locally.'),
'TRIGRAM_COMPASS':('The two previous source letters select a rank offset (b+1)(c+1)+(b-c)^2+t in a deleted-output chart. No deck moves and no accumulated ring state.','1054-LAG2/QROW and710previous-letter readers are nearest. The signed two-letter curvature chart is a new complete local context reader.'),
'WALK_REFRACT':('A mod82reader offset walks by1+(a+1)^2+k*vowel(a); read a hole chart at m*a+offset before walking.','756-SIGNED_WALK and1100LETTER_TICK are prior. Quadratic source refraction on the82rank space with explicit output removal changes the mechanism.'),
'WALK_REVERSAL':('A persistent signed reader walk flips direction at a descending source pair and then moves by direction*(a+1). Read the common deleted-output chart before moving.','756-SIGNED_WALK, IM13-NB and context readers are prior; the descent-driven hysteretic direction register is the new complete local rule.'),
'DELETED_CLOCK':('Rank=m*a+t in the deleted-last-output chart.','1073-WEAVE3/ODDSKIP and1074numeric charts; extension only.'),
'DELETED_TRIANGLE':('Rank=m*a+t(t+1)/2 in the deleted-last-output chart.','1131POSITION_BEND and1073deleted-symbol charts; extension only.'),
'PAIR_POLY':('Rank=m*a+(b+1)^2+k*(b+1) in the deleted-last-output chart.','1054-QROW and IM16-CW; extension only.'),
'PAIR_TRIANGLE':('Rank=m*a+(b+1)(b+2)/2+k*((b+1)mod3) in the deleted-last-output chart.','1054-TRIROW; extension only.'),
'ALT_VOICES':('Use the two phase voices from VOICE_LATCH but alternate service at every clock.','963-MV2/MV3 and IM10-TI; extension only.'),
'WORD_VOICE':('Use the two phase voices and switch at a space or immediately after a space.','1054-VOICE2 and IM15-HY; extension only.'),
'TWO_STEP':('Rank=m*a+(b+1)+k*(c+1)^2 in the deleted-last-output chart.','1054-LAG2 and849predecessor homophony; extension only.'),
'RANK_RECENCY':('Maintain the source alphabet in move-to-front order; use its current rank instead of a in the deleted-output chart, plus (b+1)(b+2).','1054-LOCALRANK and conventional move-to-front; extension only.'),
'PAIR_INVOLUTION':('At each source pair context, sort82increment indices by a quadratic residue priority with literal tie breaking. Read its m*a-th index, add1 and advance the previous raw site by that nonzero increment.','1054QROW and1131matching-priority charts are prior; this context-rebuilt quadratic order is new locally. No persistent deck.'),
'EUCLID_READER':('Build a Josephus elimination order of82increment ranks with predecessor-controlled stride and second-predecessor starting index; use its m*a-th item plus1 as the nonzero increment.','M93EUCLID_SPLICE packet operations and context readers are prior; this numeric context-rebuilt elimination chart is new locally, not a whole-deck splice.'),
'DIGRAPH_WEAVE':('A previous-letter-controlled rectangular residue order of82increments is rotated by the second predecessor; use its m*a-th entry plus1 as the output displacement.','1073WEAVE3 fixed deleted chart is nearest; the two-source-context chart rebuilt before a nonzero additive move is new locally.'),
'CONTEXT_SLOPE':('Choose one of four unit slopes from previous source rank+k; add (b+1)(c+2), reduce mod82, add1 and move the raw output site.','1054QROW/TRIROW fixed slopes are nearest; the source-context-controlled slope plus two-predecessor shear is the new complete rule.'),
'COCHAIN_POLY':('Use nonzero increment1+(m*a+(b+1)^2+k*(b+1))mod82.','1054QROW: explicit small-parameter specialization plus fixed body charts; extension only.'),
'COCHAIN_TRIANGLE':('Use nonzero increment1+(m*a+(b+1)(b+2)/2+k*((b+1)mod3))mod82.','1054TRIROW: explicit small-parameter specialization plus fixed body charts; extension only.'),
'LAG_DIFFERENCE':('Use nonzero increment1+m*(a+b-c)mod82.','1054LAG2 and1032PAIRDIFF; extension only.'),
'RUN_EDGE':('Use nonzero increment1+(m*a+(b+1)*(1+min(4,run_length)))mod82; run length resets at source changes.','1131RUN_CYCLE and1054context counters; extension only.')}
def main():
    clock('stage1_before')
    paths=[ROOT/'notes/IDEAS.md',ROOT/'data/research-map.json',*sorted(p for p in (ROOT/'notes').glob('MARATHON*.md') if p.name!='MARATHON95_20261106.md')]
    texts={str(p.relative_to(ROOT)):p.read_text() for p in paths}
    stems=['magnetotactic','radiolarian','cryoconite','saccadic','capsid.portal']
    hits={s:[dict(path=p,line=i,excerpt=line[:500]) for p,t in texts.items() for i,line in enumerate(t.splitlines(),1) if re.search(s,line,re.I)] for s in stems}
    assert not any(hits.values()),hits
    write(R/'PERSONAS1137.json',dict(personas=PERSONAS,stems=stems,prior_hits=hits,audited_files=[pin(p) for p in paths],single_executor_perspectives=True))
    rows=[];nov=[]
    for i,m in enumerate(MODELS):
        mechanism,prior=DESCRIPTIONS[m]
        rows.append(dict(id=m,index=i,round=1,persona=PERSONAS[i%5],novelty='NEW_COMPLETE_LOCAL_RULE' if m in NEW else 'EXTENSION',rule=mechanism,nearest_prior=prior,key_space=dict(mechanical='k0..3;2bits',naming='Shared sigma(x)=u*x+v mod83,u1..82,v0..82;6806namings',tuples=27224,bits=math.log2(27224),source_names='fixed A27 alphabetical plus space; no naming fit'),reset=initial(),common_rule='M=n-1; m is kth unit moduloM (full1,3,5,7). Remove previous physical site from the active ordered83site chart and read rank(m*a+offset)mod82. Initial previous site82. Identity chart before49; public seeded body chart after49. Emit affine name then update. Formula and tie conventions in models.py.',consumer='Exact deterministic inverse of each chart, all27224tuples; language never prunes.',outside1135='No persistent deck, no R/TRT parity action, no swap-mask grammar. Named-glyph feedback/context/history survives changes of source parity and cannot reduce to that grammar.'))
        tokens={'CT':'ciphertext.feedback|CF20|IM18-CA','VOICE':'multi.voice|VOICE2|IM10-TI','WALK':'SIGNED_WALK|LETTER_TICK|IM13-NB'}.get(m.split('_')[0], 'QROW|TRIROW|LAG2|deleted.symbol|LOCALRANK')
        matches=[dict(path=p,line=i,excerpt=line[:500]) for p,t in texts.items() for i,line in enumerate(t.splitlines(),1) if re.search(tokens,line,re.I)]
        nov.append(dict(id=m,credit='NEW_COMPLETE_LOCAL_RULE' if m in NEW else 'EXTENSION',matching_rows=matches[:8],total_matching_prior_rows=len(matches),nearest_prior=prior,separation=rows[-1]['outside1135']))
    write(R/'PROPOSALS1137.json',dict(rows=rows,count=16,new=8,screen_order=['UNARY_SCREEN1100 exact F equivalent','1054 labelling-invariant synthetic contract','CORESCREEN1133 241physical facts','MASKSAT1133 exact projected first49'],round2_if_all_die=True))
    write(R/'NOVELTY1137.json',dict(scope='Complete normalized local rules only; prior feedback/multi-voice/context/hole-chart primitives explicitly credited. No new abstract family or worldwide novelty claim.',rows=nov,GRAMMAR1135=pin('results/coresynth_1135_20261106/GRAMMAR1135.md'),prior_files=[pin(p) for p in paths]))
    (R/'CLASS_INVERSION1137.md').write_text('''# Class inversion before catalogue screens

All rules have27distinct outputs at a state because a unit times the source rank (or a source-order rank) is injective modulo82, followed by an ordered chart bijection. Undo the shared affine naming; locate the physical site in the chart with the previous output removed; undo the unit rank map or enumerate the27source columns. Then update the recovered history. Actual emitted numeric glyphs drive CT_CHORD/CT_CARRY/CT_RUNSTACK, so changing naming changes their trajectory and every naming remains paid. Each complete design has four mechanical values and6806affine names, exactly27224tuples. There is no hidden83!key, fitted source naming or fitted chart. Unrestricted naming is not supported by this deterministic small-key checker.

Admission handles each complete rule's four mechanical values as one class, not a catalogue of independently scored members. First solve the exact existential cross-body Fcondition using reachable reset output supports at adjacent clocks; positive witnesses are literal paths. Where support computation is bounded and has no witness the result is UNKNOWN, never exclusion. Joint unary endpoint restrictions from the241committed facts are intersected over every affine name at once using a declared reachable-site envelope; an envelope survivor is not an exact legal trajectory. The ordered241edge stage then intersects all physical relations, and the projected49mask stage requires an actual pair of full trajectories rather than a full-state rejoin assumption.

The1054screen keeps the lengths,36forks,no doubles,83labels,Pearson<=180,maximum<=35,copies>=12,detected>=18,nonidentity>=18,merged>=12,closures>=7,noncommuting>=119criteria on two fixed training-source draws. The exact first49mask check is discharged by the later MASKSAT stage in the requested admission order, so it earns no early pass. Invariant rejection is limited to that frozen source/design contract, not a general cipher-family exclusion. Genuine copied source passages are supplied; detector isomorphs are never assumed to prove equal plaintext. No Eye packet is read or reconstructed from these facts.

Two reduced exhaustive comparisons qualify each replacement kernel before its use. A survival witness is SAT, not a claim that all keys work. Exhaustion is required for EMPTY. Caps are UNKNOWN. A later census always returns to the design's full27224tuples; necessary-screen survivors never narrow the paid domain silently.
''')
    clock('stage1_complete',personas=5,proposals=16,new=8)
    checkpoint('stage1 five unused personas sixteen proposals and class inversion')
if __name__=='__main__':main()
