"""Record reviewed, scoped decisions in the offline research tree."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
path = ROOT / 'data/research-map.json'
data = json.loads(path.read_text(encoding='utf-8-sig'))
nodes = {n['id']: n for n in data['nodes']}

def evidence(path, label):
    return {'path': path, 'label': label}

def add(**node):
    assert node['id'] not in nodes, 'Do not apply twice'
    data['nodes'].append(node)
    nodes[node['id']] = node

review = evidence('results/breadth_channel_checkpoint_v1/REVIEW_RESULT.json', 'Independent checks, exact scope and preserved attempts')
control_review = evidence('results/breadth_channel_checkpoint_v1/CONTROL_REVIEW_RESULT.json', 'Independent generated controls and length-only proof')

add(id='clocked-body-offset-wheel', parent='arithmetic', kind='method', status='open',
    title='One clocked wheel, with a separate starting offset per body',
    description='This changes the common-reset model: the wheel order and plaintext codebook stay shared, but each body may start anywhere.',
    entryCondition='One unknown 83-cycle advances once per emitted symbol; only the initial phase may differ between bodies.',
    rule='Choose one bijective label coordinate X, one injective plaintext codebook Q and an offset O_b for each body. Every event must satisfy X(c_i)-O_b-Q(p_i)=i modulo 83.',
    observed='The former pair-support and difference-only relaxations fail their discrimination gates. A stronger shared-coordinate condition passes constructed controls and excludes two precise source-book variants for the first body in either direction.',
    limits='The common-reset lower bound of 37 code symbols does not transfer here. The source exclusions do not rule out this general wheel model, other texts or a non-text interpretation.',
    next='Require a new source prediction or a stronger ciphertext-only invariant before expanding the search. Retain the common shared coordinates rather than independently fitting every repeated pair.',
    evidence=[review], related=[{'id':'clocked-83-cycle','label':'Separate common-reset model and its 37-symbol bound'}])
nodes['clocked-body-offset-pair-gate']['parent'] = 'clocked-body-offset-wheel'
nodes['clocked-body-offset-pair-gate']['related'].append({'id':'clocked-offset-shared-coordinates','label':'A stronger condition retains all shared coordinates'})

add(id='clocked-offset-shared-coordinates', parent='clocked-body-offset-wheel', kind='gate', status='calibration',
    title='Repeated symbols must agree on shared modular coordinates',
    description='Candidate plaintext supplies a system of modular equations whose cycle sums must agree.',
    entryCondition='A candidate plaintext is available for the declared clocked wheel and its body offsets.',
    rule='Solve all event equations together over the field modulo 83. A nonzero signed sum around an equation cycle is a contradiction. X and Q must also remain injective within their respective alphabets.',
    observed='Independent elimination accepts a corrected 914-event plant using all 83 ciphertext labels and 24 distinct code residues, with rank 113. Changing one event makes the system inconsistent. A four-event counterexample passes the old pair-difference condition but fails the shared-coordinate equations.',
    limits='These are generated controls, not recovered Eye plaintext. The original positive used a noninjective 83-entry Q and is preserved as a withdrawn control for the stronger model. Linear consistency alone does not prove that a complete injective key exists.',
    next='For a fixed source-text hypothesis, apply the necessary condition to every eligible window and independently compare all survivors.',
    evidence=[control_review, evidence('results/offset_rotor_coupling_corrected_v1/RESULT.json','Corrected injective positive and negative controls')])

add(id='clocked-offset-source-controls', parent='clocked-body-offset-wheel', kind='gate', status='calibration',
    title='Two independent source matchers recover both planted windows',
    description='A union-find matcher and a separate graph-potential matcher check the same necessary equations.',
    entryCondition='The proposed plaintext is a contiguous window in a fixed normalized source and one complete body is being checked.',
    rule='Within a body absorb its initial offset into X. Require consistent X(c)-Q(p)=i modulo 83 and reject forced collisions between distinct same-kind variables within each connected component. Scan every complete window, including the final offset.',
    observed='The native matcher matches 920 reference comparisons and recovers a planted final window in a 650,000-symbol generated source. On the complete normalized English and Finnish Kalevala editions, both independent matchers retain exactly the planted offsets 450117 and 317083, across 642,928 and 452,879 windows.',
    limits='Disconnected-component shifts are not jointly solved; a survivor is compatible only. This is source-window calibration, not a general natural-language decoder or unknown Eye-key recovery. Failed oracle, indentation, boundedness, compiler and wrapper attempts remain preserved.',
    next='Use the separate fixed actual-source screen for an Eye-data decision; do not interpret calibration success as evidence that these books were used.',
    evidence=[evidence('results/offset_rotor_source_native_v2/CONTROLS_RESULT.json','Reference and final-offset controls'), evidence('results/offset_rotor_source_native_v2/CALIBRATION_RESULT.json','Planted source windows'), review])

add(id='clocked-offset-kalevala-source', parent='clocked-body-offset-wheel', kind='test', status='excluded',
    title='This wheel cannot encode either tested Kalevala edition here',
    description='A complete source-window screen closes a narrow, explicit plaintext-source hypothesis.',
    entryCondition='The east1 body, with its initial marker omitted, must encode 98 contiguous characters from one of the two fixed letters-only Kalevala editions, read forward or reversed.',
    rule='Use English Gutenberg 5186 with A-Z or Finnish Gutenberg 7000 with A-ZÅÄÖ. Strip the first START to last END envelope, normalize NFC-uppercase-NFC and filter the declared alphabet. Require the clocked-wheel modular condition for all 98 events in every complete window.',
    observed='Two independent implementations agree on zero survivors in all four language/direction cases: 642,928 windows per English direction and 452,879 per Finnish direction, 2,191,614 total. All cases finish without caps. Normalized-source hashes and the original body identity agree. The peer reverses the source instead of the body; a checked modular variable transformation and offset conversion make those reverse-case screens equivalent.',
    limits='This excludes only these source editions, normalization, framing and directions under this wheel model. A failure on one required body blocks an all-message interpretation using that same source rule. It supplies no language-wide or general rotor exclusion and no plaintext. The first-eight input is repeatedly reused; no new raw or ninth-body read occurred.',
    next='Stop this exact source menu. Keep the broader arbitrary-offset wheel branch open and pursue a distinct falsifiable prediction.',
    revisitWhen='A justified change to the source edition, character treatment, body framing or wheel mechanism changes a stated assumption, or a reproducible error invalidates the current screen.',
    evidence=[evidence('results/offset_rotor_source_native_v2/ACTUAL_STARTED.json','Fixed four-case protocol before actual input'), evidence('results/offset_rotor_source_native_v2/ACTUAL_RESULT.json','Complete native results'), review],
    related=[{'id':'clocked-offset-source-controls','label':'Independent planted-window calibration'}])

add(id='adfgx-direction-stream', parent='arbitrary-transposition', kind='method', status='open',
    title='Historical ADFGX-style paired coordinates and columnar transposition',
    description='Each plaintext unit emits two coordinates from a keyed 5 by 5 square; a keyed column order rearranges the direction stream before grouping it into visible triples.',
    entryCondition='The five eye orientations form a fractionated coordinate stream rather than independent three-coordinate plaintext characters.',
    rule='Declare the 25-cell alphabet, keyed square, column order, body reset and padding policy. Decode by unpacking visible triples, undoing columnar transposition and mapping coordinate pairs through the square.',
    observed='A contemporaneous cryptanalytic report documents the historical five-label paired-coordinate method. Independent generated controls verify 3,978 columnar cases and all 125 triple roundtrips. Length parity rejects the strict unpadded child model.',
    limits='The historical source is not evidence of the Eye authors choosing this method. The Eye triple packing, shared key and framing policy are explicit additional hypotheses. Existing fixed three-coordinate block screens do not exhaust this paired-coordinate method.',
    next='Any padded or carried-stream variant must specify how filler positions or body boundaries are generated, then predict a checkable invariant before searching keys.',
    evidence=[evidence('results/historical_fractionation_rule_v1/report.json','Primary historical source, exact page references and proposed Eye adaptation'), control_review])

add(id='adfgx-unpadded-length', parent='adfgx-direction-stream', kind='test', status='excluded',
    title='Independent bodies with no padding fail the length rule',
    description='A simple length invariant closes this variant before an expensive key search.',
    entryCondition='Each body is independently framed, uses two coordinates per plaintext unit, and contains complete visible triples with no padding, nulls, omissions or cross-body carry.',
    rule='Length-preserving transposition gives 3N=2m, where N is the number of visible triples and m the plaintext-unit count. Every body therefore requires an even N. Include one initial triple in every body or omit it in every body; test both uniform choices.',
    observed='Previously recorded first-eight body lengths violate parity in both cases. Omitting initial triples leaves east2, west2, west3 and west4 odd; including one in every body leaves east1, west1, east3 and east4 odd. Both strict uniform-framing variants are impossible.',
    limits='This length-only argument does not test a key, decode text or close padded ADFGX-style ciphers. Arbitrary body-specific marker treatment, omitted digits, nulls and carried partial streams are outside the rule. Root independently checked the current sources after the producer controls; the producer did not preserve a separate pre-execution source pin.',
    next='Do not search keys for the strict unpadded variant. Require an independently justified framing change for the broader method.',
    revisitWhen='A specific padding, carry, omission or marker rule changes 3N=2m for independently framed bodies, or corrected transcription changes the recorded lengths.',
    evidence=[control_review, evidence('results/eye_context_exploration_v1/STARTED.json','Previously recorded body-length metadata')])

add(id='recency-channel-score-diagnostic', parent='recency-soft-context-recovery', kind='gate', status='calibration',
    title='Adding encoder likelihood still leaves a wrong English key above truth',
    description='A post-answer diagnostic tests whether a specified symbol-selection process fixes known ranking errors.',
    entryCondition='The fixed depth-one homophone model is supplemented by either uniform allowed-label selection or the constructed encoder’s global unused-label-first policy.',
    rule='Add log P(ciphertext | plaintext, map) to the unchanged text score with coefficient one. Uniform first use contributes -log(pool size), later uses -log(pool size minus one), with last-label memory reset per body. The alternative coverage-first policy tracks unused labels across all bodies.',
    observed='An independent audit matches all 40 published candidate records, including 38 maps and two nulls. The wrong English key remains above truth by 6.721698 nats under uniform selection and 6.316233 under coverage-first. A known-answer Finnish two-label repair changes from 4.219671 above truth on text alone to 12.683240 and 11.831488 below truth with the respective channels.',
    limits='The true keys were deliberately included and the candidates were already known. This is neither a new recovery trial nor a new Eye search; the four-control recovery gate remains failed. Uniform selection and coverage-first are extra stochastic assumptions, not consequences of legal recency. Comparing likelihoods is valid as stated; a posterior claim would additionally require a declared key prior.',
    next='Retain the English counterexample as an objective gate. Any new selection rule must be frozen and evaluated on new complete controls before claiming improved recovery.',
    evidence=[evidence('results/recency_channel_diagnostic_v1/RESULT.json','Fixed post-answer pool and unchanged recovery gate'), evidence('results/recency_channel_diagnostic_audit_v1/SCORE_SUMMARY.json','Independent score comparisons'), evidence('results/recency_channel_likelihood_review_v1/RESULT.json','Exact probability normalization and reset controls'), review])

component = nodes['recency-component-moves']
component['observed'] += ' A separate partition-based control verifies 474 forced XXX plaintext runs over 5,460 word/partition assignments, including 363 legal cases; overlapping consecutive A-B-A windows extend the forced run.'
component['limits'] += ' Reapplying this stronger filter to already-empty stationary named-source menus would add no exclusion, so no duplicate corpus scan was run.'
component['evidence'].append(control_review)

data['history'].insert(0, {'date':'2026-10-07','summary':'Independent matchers close the arbitrary-offset wheel only for two fixed Kalevala editions and two first-body directions: zero survivors across 2,191,614 windows. A separate length proof rejects strict unpadded paired-coordinate fractionation under both uniform marker choices. Encoder-likelihood diagnostics still rank a wrong English control key above truth; the recovery gate remains failed. The broader cipher and language branches stay open. No verified Eye plaintext or all-nine decoder.'})
path.write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n', encoding='utf-8', newline='\n')
print(json.dumps({'status':'LEDGER_UPDATED','nodes':len(data['nodes'])}))
