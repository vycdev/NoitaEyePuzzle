"""Publish reviewed follow-up gates without promoting compatibility to a solution."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
PATH=ROOT/'data/research-map.json'
data=json.loads(PATH.read_text(encoding='utf-8-sig'))
nodes={n['id']:n for n in data['nodes']}
def ev(path,label): return {'path':path,'label':label}
review=ev('results/breadth_followup_checkpoint_v1/REVIEW_RESULT.json','Independent comparison and scope review')
static=ev('results/breadth_followup_checkpoint_v1/STATIC_RESULT.json','Independent finite packing, prefix and padding controls')
def add(**node):
    if node['id'] in nodes: raise ValueError('Already applied')
    data['nodes'].append(node);nodes[node['id']]=node

add(id='runic-row-rank',parent='historical-scripts',kind='method',status='open',
    title='Cipher runes encode a row number and a position',
    description='A documented historical rule supplies two coordinates; an Eye-specific packing still needs to be defined.',
    entryCondition='A proposed rune interpretation encodes a rune-row or aett number and an index within that row.',
    rule='Specify the rune inventory and row ordering, how branch counts are represented by eye orientations, and where each codeword starts and ends. Use the same rule across complete messages.',
    observed='MENOTA chapter 18.3.13 documents row/rank cipher runes, including the usual counting directions. The source supports this coordinate principle; it does not link it to Noita. A declared direct three-digit, 3-by-8 adaptation is closed by the child cardinality gate.',
    limits='The producer toy table has 24 symbols and is not a recovered historical or Eye key. The handbook discusses younger runes as well as other inventories; the 3-by-8 table is an additional proposed convention. Pigpen geometry is a separate system.',
    next='Require an explicit alternative segmentation or emission rule before another runic test. Historical resemblance alone does not select a language or cipher.',
    evidence=[ev('results/runic_tally_source_v1/COMPLETION.json','Historical source and proposed Eye adaptation'),static])

add(id='runic-fixed-triple-packing',parent='runic-row-rank',kind='test',status='excluded',
    title='Direct 3-by-8 rune packing cannot emit 83 distinct labels',
    description='The declared literal coordinate packing has too few valid triples to explain the recorded alphabet.',
    entryCondition='Each complete visible trigram is exactly one rune coordinate: d0 is a zero-based group 0..2 and 5*d1+d2 a zero-based rank 0..7, with no extra variants, nulls or commands.',
    rule='The strict packing admits exactly 24 of 125 possible triples. Common invertible direction-label or digit-slot changes preserve the number of possible emissions.',
    observed='Independent enumeration confirms 24 valid triples under all 720 common orientation-label and slot permutations. Previously documented first-eight data contain 83 distinct labels, so this strict variant is impossible without reading the sequences again.',
    limits='This excludes only direct fixed triple packing. It does not exclude runic plaintext encrypted with homophones, additional glyph variants, changing state or a different segmentation. The 83-label observation comes from existing archived research, not a fresh blind test.',
    next='Stop this direct-packing variant. A changed emission or segmentation rule must make a new whole-message prediction.',
    revisitWhen='A specified rule allows additional legitimate emissions or changes the unit boundaries, or a reproducible transcription error changes the observed alphabet.',
    evidence=[static,ev('notes/HOMOPHONES.md','Previously recorded first-eight alphabet size')])

add(id='coordinate-carry-parity',parent='adfgx-direction-stream',kind='gate',status='deferred',
    title='Carry across bodies removes the individual length test',
    description='A coordinate pair may straddle a body boundary when the stream is carried across messages.',
    entryCondition='The paired-coordinate stream continues across body boundaries instead of resetting independently.',
    rule='Only a complete unpadded stream must contain an even total number of digits. A prefix may end halfway through a coordinate pair.',
    observed='Generated counterexamples show odd-length prefixes inside a valid complete paired stream. The first-eight aggregate of 914 triples does not establish a complete boundary for an all-nine carry model. No additional actual screen was run.',
    limits='An even prefix is not evidence for carry; an odd prefix would not refute it. Padding to a multiple of six is one convention, not a property of every minimal-padding rule.',
    next='Specify the complete stream order and framing, then derive an interior or boundary prediction that distinguishes the mechanism.',
    revisitWhen='A justified terminal boundary or a new non-parity prediction is supplied for the carried stream.',
    evidence=[static,ev('results/fractionation_padding_gate_v1/SCOPE_ADDENDUM.json','Correction of the prefix and padding scope')])

add(id='coordinate-terminal-pad',parent='adfgx-direction-stream',kind='method',status='open',
    title='Append a common filler after transposition to complete triples',
    description='This is one operational padding convention for independently framed paired-coordinate bodies.',
    entryCondition='The encoder finishes its length-preserving transposition, then appends the fewest copies of one globally fixed direction digit needed to complete a visible triple.',
    rule='For m plaintext units append p=(-2m) mod 3 filler digits, with p in 0,1,2. If the visible triple count is odd, p must equal one and the last decoded direction digit must be the common filler.',
    observed='The independently compared 90-setting endpoint screen rejects both forward-reading marker policies. Six reversed marker-omitted settings survive only the endpoint signature. Reverse reading with the initial marker included was not evaluated because its marker values are absent from the isolated snapshot.',
    limits='The padding must be appended after transposition. Padding before transposition, variable fillers, changed framing and other encoders are outside this model. Endpoint compatibility supplies no columnar key or text.',
    next='Use the child decisions. A surviving reversed variant still needs a complete decoder and an interior prediction independent of the shared prefix.',
    evidence=[ev('results/terminal_padding_root_v1/ACTUAL_STARTED.json','Frozen 90-setting observable menu'),review])

add(id='coordinate-terminal-pad-forward',parent='coordinate-terminal-pad',kind='test',status='excluded',
    title='Forward reading fails both uniform marker-count choices',
    description='The required common terminal digit is absent under every declared forward setting.',
    entryCondition='Read the canonical direction stream forward after one shared within-trigram permutation; uniformly omit or include one leading marker in each body count.',
    rule='For each of six permutations and five filler choices, all odd-count bodies must terminate in that filler. Including one leading marker flips the parity subset but does not change the visible body tail.',
    observed='Independent implementations match every verdict and endpoint. All 30 forward settings with markers omitted fail, and all 30 with one initial marker included fail. No cap or fitted parameter is involved.',
    limits='This uses the repeatedly reused first eight bodies. Marker values are not needed for this forward endpoint test. It does not reject padding before transposition, varying fillers, other stream directions, historical ciphers generally or a language.',
    next='Stop these forward terminal-padding settings; keep changed framing rules separate.',
    revisitWhen='A different placement or generation rule for padding, a changed body framing, or corrected source data changes the endpoint requirement.',
    evidence=[ev('results/terminal_padding_root_v1/ACTUAL_RESULT.json','All 90 recorded settings'),review])

add(id='coordinate-terminal-pad-reverse',parent='coordinate-terminal-pad',kind='test',status='compatible',
    title='Reversed endpoint matches follow from the shared beginning',
    description='The surviving signature is expected from an already documented prefix property.',
    entryCondition='Omit the initial markers and reverse the complete direction stream after a common within-trigram permutation.',
    rule='All odd-count bodies must end in a common filler; in this direction the tested endpoint is a digit of the original first body trigram.',
    observed='Six of 30 settings pass. All eight bodies share their first label, so each of the six common permutations necessarily supplies one matching filler. Independent checks agree on all endpoints and verdicts.',
    limits='These matches add no independent evidence for padding, the square key, a source language or plaintext. Reverse reading with an included initial marker remains untested; its endpoint would require the missing marker values.',
    next='Require a complete interior decoding rule or another prediction that is not guaranteed by the shared first output.',
    evidence=[review,ev('notes/SCIENTIFIC_RESEARCH_DIRECTION.md','Previously documented common first output')])

add(id='variable-unit-joint-motif',parent='variable-units',kind='gate',status='calibration',
    title='Shared-key motif checks add a narrow exact pruning rule',
    description='Each body contributes a local repeated pattern whose source occurrence must remain possible as the shared key is assigned.',
    entryCondition='Labels emit fixed nonempty strings of length one to three, and an incomplete candidate key is being checked against fixed sources.',
    rule='Select one deterministic repeated-label window per body, at most 12 labels. Assigned units become literal strings; repeated unassigned labels share a backreference. Require an existential source match in every body and cache by relevant valid assignments.',
    observed='A corrected implementation passes independent tiny-oracle and cache regressions. A fixed ABA example passes both assigned unary label domains but fails the joint pattern. Six generated 28-label, 868-event plants retain their true partial keys. In the measured wrong-map sample, five already fail unary checks and the remaining map also passes the joint gate.',
    limits='Strict pruning on one example does not establish a useful whole-source speedup. No new solver integration, book scan or Eye search follows. The original module had an order-dependent cache defect for malformed irrelevant assignments; its source and counterexample remain preserved separately from the correction.',
    next='Before repeating the capped Eye/source menu, demonstrate a material search-capability improvement on a separately frozen full-size recovery comparison.',
    evidence=[ev('results/variable_unit_joint_motif_v2/COMPLETION.json','Corrected predicate controls and measured limits'),ev('results/variable_unit_joint_motif_audit_v2/COMPLETION.json','Independent corrected predicate and cache audit'),review])

nodes['physical-data']['evidence'].append(static)
nodes['historical-scripts']['observed'] += ' A separate runic row/rank source rule is now documented; its strict direct triple packing fails an alphabet-cardinality gate. Broader runic content remains open.'
data['history'].insert(0,{'date':'2026-10-07','summary':'Independent endpoint checks close 60 forward terminal-padding settings; six reversed matches follow automatically from the shared beginning and supply no key. A documented runic row/rank idea closes only its strict 24-emission triple packing. Prefix controls prevent an invalid carry exclusion. A corrected shared-key motif predicate adds exact local pruning, but its measured benefit does not justify repeating capped Eye searches. No plaintext or all-nine decoder.'})
PATH.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
print(json.dumps({'status':'UPDATED','nodes':len(data['nodes'])}))
