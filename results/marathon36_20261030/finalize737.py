"""Receipt-only signature adapter, empty-menu finalizer and report consumers."""
from common737 import *
from fractions import Fraction

GAP_IDS=['FRAME_SUM','FRAME_PRODUCT','SUFFIX_SHUTTER','DESCENT_SHUTTER','TWO_BANK_INVOLUTION','CENTRAL_TRANSLATIONS','CAGE_COMMUTATOR']
DOUBLE_IDS=['FRAME_IDLE','LEFT_CYCLIC','LEFT_DIHEDRAL','CONJUGATE_ONLY']
ORDER=[r['id'] for r in load(D/'CATALOG.json')]

def signature_check():
    clock('stage2_signature_before')
    # Parse only the already authenticated owned copy. The source receipt was
    # authenticated and copied once after SIGNATURE_PROTOCOL was frozen.
    auth=load(D/'SIGNATURE_AUTHENTICATION.json');p=G/'EYE_GAPS_COMMITTED_COPY.json'
    b=p.read_bytes();assert len(b)==auth['bytes'] and hashlib.sha256(b).hexdigest()==auth['sha256']
    data=json.loads(b);expected=[5,9,26,11,12,12,11,18,11,10,7]
    values=[data['pooled'][str(g)] for g in range(2,13)]
    assert values==expected
    lengths=load(D/'PROTOCOL.json')['exposed_before_freeze']['body_lengths']
    opportunities=[sum(max(0,n-g) for n in lengths) for g in range(2,13)]
    for j,g in enumerate(range(2,13)):
        z=data['exact_integer_reconstruction'][str(g)]
        assert z['count']==values[j] and z['opportunities']==opportunities[j]
        assert z['committed_rate']==values[j]/opportunities[j]
    O=sum(values[1::2]);V=sum(values[::2]);assert (O,V)==(60,72)
    assert sum(opportunities[1::2])==4820 and sum(opportunities[::2])==5784
    save('SIGNATURE_CHECK.json',dict(status='PASS',source_pin=auth,counts=values,opportunities=opportunities,O=O,V=V,Omega=str(Fraction(O,O+V)),Omega_float=O/(O+V),zero_odd_signature_compatible=False,cage_scope='Identity-table sublaw contradicted by these positive odd counts; no all-key exclusion of cage laws.',two_bank_scope='This particular mandatory two-bank program has zero odd counts for every key; committed positive odd counts contradict it.',new_target_prediction=False,raw_eye_reads=0,raw_eye_hashes=0,receipt_reads=1,dependency_receipts_opened=0,provenance='The source receipt reports historical raw-file attempts by its producer; none were repeated here.'))
    clock('stage2_signature_checkpoint')

def derived_eligibility():
    cat=load(D/'CATALOG.json');census=load(D/'PRIME_CENSUS.json')['rows'];native=load(D/'NATIVE_GAP_FORMULAE.json');doubles=load(D/'NO_DOUBLE_WITNESSES.json')['rows']
    rows=[]
    for r in cat:
        id=r['id'];identity=next(x for x in census if x['id']==id and x['mode']=='identity');active=next(x for x in census if x['id']==id and x['mode']=='active');kills=[]
        if id in DOUBLE_IDS:
            witness=[x for x in doubles if x['id']==id]
            assert len(witness)==3 and all(x['legal_key'] and x['output'][0]==x['output'][1] for x in witness)
            kills.append('NO_DOUBLE_KILL')
        if id in GAP_IDS:
            assert identity['O']==0 and identity['V']>0
            if id!='TWO_BANK_INVOLUTION':assert all(x['O']=='0' and Fraction(x['V'])>0 for x in native['cage_identity_support'])
            kills.append('THEORY_GAP_KILL')
        if id=='THREE_BANK_TURNSTILE':assert 3*30>83 and 3*27<=83;kills.append('INVALID_CHANNEL')
        if id=='CENTRAL_TRANSLATIONS':kills.append('ALIAS_DROP')
        assert kills,id
        rows.append(dict(id=id,rank=r['rank'],scoped_new=r['scoped_new'],predicted_native_Omega=0 if id in GAP_IDS else '1946/3838 under iid EN27; FI30 invalid' if id=='THREE_BANK_TURNSTILE' else 'No universal native prediction; double witness decides',measured_prime_identity_Omega=identity['Omega'],measured_prime_active_Omega=active['Omega'],prime_identity_O=identity['O'],prime_identity_V=identity['V'],primary_kill=kills[0],all_kills=kills,eligible=False,post_hoc_key_law=True,covariance=r['covariance'],provenance_correction='Architecture extension, distinct key prior; no alias kill' if id=='DESCENT_SHUTTER' else None))
    return rows

def menu_finalizer(rows):
    assert len({r['id'] for r in rows})==len(rows)
    live=[r for r in rows if r['eligible'] and not r['all_kills']]
    chosen=[r['id'] for r in sorted(live,key=lambda r:(-r['rank'],ORDER.index(r['id'])))[:3]]
    return dict(verdict='SELECTED' if chosen else 'NO_ELIGIBLE_ARM',arms=chosen,rank_order=ORDER,reviewed=len(rows),source_blocks=0,post_hoc_model_and_key_laws=True,selection='At most3 surviving distinct laws by frozen descending rank then catalogue order; no refill.')

def render(rows,menu):
    out=['# Marathon36 pre-cohort eligibility','',f"Verdict: **{menu['verdict']}**. No natural-source groups or nulls were generated.",'',
      '|Proposal|Predicted native Omega|Prime17 identity / active Omega|Identity O / V|Kill|',
      '|---|---|---|---|---|']
    for id in ORDER:
        r=next(x for x in rows if x['id']==id)
        out.append('|'+ '|'.join(map(str,[id,r['predicted_native_Omega'],str(r['measured_prime_identity_Omega'])+' / '+str(r['measured_prime_active_Omega']),str(r['prime_identity_O'])+' / '+str(r['prime_identity_V']),', '.join(r['all_kills'])]))+'|')
    out+=['','Prime values enumerate all8192 binary length13 words **per fixture key**, at N17/A2. The active fixture is a single legal key, not a sampled-key mean. They are not native prose rates.','',
      '|Selected arm / reference|n|S2|E8|Median J|Corners / interval|E / interval|Own null|',
      '|---|---|---|---|---|---|---|---|',
      '|No eligible arm; K0 and own-null cohorts not authorized by this branch|NOT_APPLICABLE|NOT_APPLICABLE|NOT_APPLICABLE|NOT_APPLICABLE|NOT_APPLICABLE|NOT_APPLICABLE|NOT_APPLICABLE|','',
      'No population zero, confidence bound, language effect, power or scoreboard update is inferred.']
    return '\n'.join(out)+'\n'

def finish():
    clock('stage2_menu_before');checkseal('STAGE1_FREEZE.json');checkseal('PRE_TOY_SEAL.json')
    assert load(D/'STAGE2_MECHANICAL_CHECKPOINT.json')['status']=='PASS'
    assert load(D/'MECHANICAL_REPLAY.json')['status']=='PASS'
    signature_check();rows=derived_eligibility();menu=menu_finalizer(rows);assert menu['verdict']=='NO_ELIGIBLE_ARM'
    # End-to-end serialized primitive-eligibility rows, frozen order and actual
    # renderer, including both control-flow branches of this pre-cohort consumer.
    serialized=json.dumps(rows,sort_keys=True);restored=json.loads(serialized)
    assert menu_finalizer(restored)==menu
    assert render(restored,menu)==render(list(reversed(restored)),menu)
    selected=json.loads(serialized)
    for r in selected:r['eligible']=True;r['all_kills']=[]
    selection=menu_finalizer(selected);assert len(selection['arms'])==3
    assert selection['arms']==['SUFFIX_SHUTTER','CAGE_COMMUTATOR','FRAME_SUM']
    save('ELIGIBILITY.json',dict(status='COMPLETE',rows=rows,kill_counts=dict(THEORY_GAP_KILL=7,NO_DOUBLE_KILL=4,INVALID_CHANNEL=1),no_candidate_group_generated=True))
    save('MENU.json',menu)
    save('VERDICT.json',dict(verdict='NO_ELIGIBLE_ARM',by_language=dict(en='NO_ELIGIBLE_ARM',fi='NO_ELIGIBLE_ARM'),cohort_language_split='NOT_APPLICABLE; no cohort. Three-bank packing fits EN27 but fails required FI30.',scoreboard_delta={},removed_eye_key_bits=0,recovery_gate_credit=0,readable_unknown_text=False))
    save('TABLES.json',dict(rows=rows,menu=menu,cohort_fields='NOT_APPLICABLE'))
    (D/'TABLES.md').write_text(render(rows,menu))
    save('FINALIZER_REHEARSAL.json',dict(status='PASS',consumer='Pre-cohort eligibility/menu finalizer only',serialized_rows=True,canonical_order=ORDER,branches=['NO_ELIGIBLE_ARM','SELECTED'],selected_branch_fixture=selection,markdown_stable_under_reverse_input=True,scientific_cohort_finalizer='NOT_APPLICABLE: owner directs empty menu to Outputs; no E/corner consumer is invoked or claimed controlled.'))
    save('STAGE_STATUS.json',dict(stage1='COMPLETE',stage2='COMPLETE_NO_ELIGIBLE_ARM',stage3='NOT_APPLICABLE_EMPTY_MENU',stage4='NOT_APPLICABLE_EMPTY_MENU',stage5='NOT_APPLICABLE_EMPTY_MENU',reason='Explicit owner branch: If no arm survives: NO_ELIGIBLE_ARM, go to Outputs.',source_blocks=0,nulls=0,pilot_blocks=0,main_blocks=0,power='NOT_APPLICABLE',cohort_S2_E8_J_corner_E_intervals='NOT_APPLICABLE, not zero',external_blockers=[]))
    signatures=[]
    for r in rows:
        id=r['id']
        if id=='FRAME_IDLE':
            banks='A-label bank D0(R) is invariant because every commit preserves R; all other labels unused.'
            residue='No forced gap residue. Under iid uniform input the conditional output is uniform on the same A-label bank, hence iid: every gap probability1/A, expected raw Omega5/11.'
        elif id=='TWO_BANK_INVOLUTION':
            banks='Two fixed disjoint parity banks of41 labels, spare label unused.'
            residue='Any odd gap impossible for every key; no odd label arithmetic restriction.'
        elif id=='THREE_BANK_TURNSTILE':
            banks='Three disjoint A-label phase banks, unusedN-3A; valid EN27 only, required FI30 impossible.'
            residue='Only gaps0mod3 return; block phase rotates even across unequal prefix lengths.'
        elif id in GAP_IDS:
            banks='No permanent proper bank or clock-residue bankp1..12: a constant0 path eventually traverses prime83. Finite-gap odd deficit still holds at the identity support key.'
            residue='At identity content tables, no odd gaps3..11; first possible odd overlap31EN/25FI. No all-key gap-zero claim for the cage class.'
        else:
            banks='No universal proper bank imposed on all keys. Degenerate keys may have proper banks; no full-state bank theorem is inferred from finite toy counts.'
            residue='No universal output gap-residue restriction; prime toy counts reported per fixture key.'
        sign='No fixed action sign: free K tables include both parities.'
        if id=='CAGE_COMMUTATOR':sign='Every commutator and C83 update is even; prefix-relative full deck maps are even. Numerical label parity is unrelated.'
        if id=='CENTRAL_TRANSLATIONS':sign='Every translation at odd prime83 is even. D is restricted to translations; adjacent numeric label difference is41+b-a mod83, range12..70 atFI30.'
        if id=='THREE_BANK_TURNSTILE':sign='Static D; effective phase rotation is a product of A three-cycles, even. FI30 channel invalid.'
        if id=='CONJUGATE_ONLY':sign='Conjugation preserves sign(D); prefix-relative full deck maps are even.'
        if id=='LEFT_DIHEDRAL':sign='A left reflection has sign(-1)^((N-1)/2): odd at83, even at17; right tape can have either sign.'
        signatures.append(dict(id=id,banks_and_blocks=banks,parity=sign,residues_and_gap_formula=residue,fork_arity='ExactlyA distinct labels per legal state; deterministic injectivity preserves arbitrary opening depths. FI30 three-bank law invalid.',settling=r['covariance'],complete_permutation_parity_check_from_allowed_receipt='UNAVAILABLE; not inferred from aggregate gaps.'))
    save('SIGNATURE_MATRIX.json',dict(status='COMPLETE_BEFORE_MENU_SEAL',rows=signatures,scope='Analytic supplements; no new kill or mechanism selected from toy values.'))
    done=[('input authentication','AUTHENTICATION.json'),('constructor primitive and gap counter coherence','PRIMITIVE_CONTROLS.json'),('two independent gaps and Omega, three real faulty gap consumers','PRIMITIVE_CONTROLS.json'),('physical encoding/decoding and no-double tally','PRIME_CENSUS.json'),('covariance/centralizer/settling witnesses','COVARIANCE.json'),('native double kill','NO_DOUBLE_WITNESSES.json'),('native gap kill formula','NATIVE_GAP_FORMULAE.json'),('report-only exact mask','MASK_CONSTRUCTIONS.json'),('frozen committed Eye signature check','SIGNATURE_CHECK.json'),('pre-menu code/value replay','MECHANICAL_REPLAY.json'),('eligibility reducer and both branch adapters','FINALIZER_REHEARSAL.json'),('Markdown and canonical table consumer','FINALIZER_REHEARSAL.json')]
    na=['632 source/books/protected-block-null/K0 pins for selected arms','661 detector/E reducer/combined corner and their actual faulty consumers','MAP_KILL positiveR63 and independentK0 controls','pilot GAP/MAP/BAND/FLOOR kills and all actual faulty consumers','pilot instrument gate and selection','power count/quantile boundary census and all scientific finalizer verdict branches','main original/null validation and 16 balanced block recount','8 natural source-block seed regenerations']
    save('CONTROL_CHECKLIST.json',dict(status='COMPLETE_FOR_EMPTY_MENU_BRANCH',before_any_natural_group=True,done=[dict(counter_or_consumer=n,status='DONE',receipt=p) for n,p in done],not_applicable=[dict(counter_or_consumer=n,status='NOT_APPLICABLE',reason='No eligible arm; explicit Stage2 to Outputs branch; no claim of completed cohort controls.') for n in na]))
    seal('STAGE2_FREEZE.json',extra=[D/'PROVENANCE_CORRECTION.md'])
    clock('stage2_checkpoint')
if __name__=='__main__':finish()
