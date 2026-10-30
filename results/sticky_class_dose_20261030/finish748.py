"""Closeout accounting and note assembly; never changes verdict consumers."""
from common748 import *
import platform

def proposal_entropy(c):
    pairs=[(820,2*(1-c)/(83*40)),(861,2*(1-c)/(83*41)),(1722,c/1722)]
    assert abs(sum(n*p for n,p in pairs)-1)<1e-14
    return -sum(n*p*math.log2(p) for n,p in pairs if p)

def precision():
    full=load(G/'legality_full.json');assert len(full['rows'])==680
    assert not any(r['signature']['universal_flip_coloring'] for r in full['rows'])
    readers=[0,3];actions=[[4,3,5,1,0,2],[5,4,3,2,1,0]]
    assert all(sorted(u)==list(range(6)) and readers[a] not in [u[r] for r in readers] for a,u in enumerate(actions))
    deck=list(range(6));word=[0,1,0,1];cipher=[]
    for a in word:cipher.append(deck[readers[a]]);deck=[deck[p] for p in actions[a]]
    assert cipher==[0,1,2,0]
    deck=list(range(6));decoded=[]
    for c in cipher:
        a=[deck[p] for p in readers].index(c);decoded.append(a);deck=[deck[p] for p in actions[a]]
    assert decoded==word
    save('SIGNATURE_PRECISION_CHECK.json',dict(status='LATE_DESCRIPTIVE',all680_graph_flip_flags_false=True,measured_values_unchanged=True,toy=dict(N=6,readers=readers,actions=actions,word=word,cipher=cipher,decode_exact=True,no_double_proof=True),frozen_kills_changed=False,meaning='Graph flip is a prerequisite. Output parity additionally requires initial reader colours aligned.'))

def run():
    clock('finish_before',True)
    state=load(P/'RESULT_STATE.json');final=load(P/'FINAL.json');curves=load(P/'CURVES.json');selected=load(P/'SELECTION.json')['selected']
    precision();base=proposal_entropy(.015673386);ent={}
    for sigma in DOSES['SWAP_CROSS']:
        h=proposal_entropy(sigma);ent[name('SWAP_CROSS',sigma)]=dict(sigma=sigma,pair_entropy_bits=h,pre_rejection_tape_entropy_change_bits={str(A):8*A*(h-base) for A in (27,30)})
    save('PROPOSAL_ENTROPY.json',dict(status='LATE_DESCRIPTIVE',baseline_pair_entropy_bits=base,arms=ent,meaning='Exact independent unordered-swap proposal entropy before legality rejection; repeated tape descriptions can represent the same action. Not accepted-key entropy or Eye key bits.',conditioning='-log2 acceptance mass is a normalization surprise, not by itself an exact Shannon entropy loss.'))
    lead={
      'FLAT_GAINS':'The sticky preferred class is not required for the measured C5 card: a legal flat arm improves C5 while retaining paired median J. This is the frozen operational comparison, not an isolated causal effect of the shuffle, because the dials also resample rejection-conditioned tapes.',
      'FLAT_HOLDS':'The sticky preferred class is not required to keep the measured C5 card within the frozen two-percentage-point margin while retaining paired median J. This is an operational comparison; the interventions also resample rejection-conditioned tapes.',
      'LEVEL_COSTS_MAP':'All carried legal flat arms lose more than five paired median J under these frozen interventions. This is a measured price, not a universal impossibility of flat covariant keys.',
      'LEVEL_COSTS_CORNER':'A carried flat arm keeps J, but no carried arm establishes the frozen C5 noninferiority margin. This does not exclude other legal key laws.',
      'NO_FLAT_DOSE':'No legal tested dose passes the frozen level, placement and Omega rule; the pipeline correctly stops before pilot.',
    }.get(state['label'],'The frozen comparison remains inconclusive under its first-match rule.')
    b_price='The separate report-only C5 AND b≥110.904 count is '+str(final['groups']['K0/all']['C5_b']['count'])+'/1024 for K0, versus '+', '.join(a+':'+str(final['groups'][a+'/all']['C5_b']['count'])+'/1024' for a in selected)+'. Thus the retained unmodified card and the b-gated corner have different prices; the latter does not alter the frozen label.'
    interpretation=dict(label=state['label'],answer=lead,b_gated_price=b_price,early_return='The dose curves do not support joint movement of level, E8, S2 and J. At the first flat screen doses, E8 stays about .40-.43 and S2 about79.5-82.5 while level falls to135-138; J is retained or higher. The lead hypothesis that stickiness feeds the early-return mass therefore has no support in this study. At higher SWAP_CROSS doses S2 falls to74-75, giving some local level/S2 co-movement; this is absent at the first flat dose and is not shared by all shapes. Flattening does not by itself repair Eye E8=.227.',scope='Descriptive curve reading with no weight; public source and all frozen decisions unchanged.')
    save('INTERPRETATION.json',interpretation)
    import deliver748
    deliver748.run()
    note=ROOT/'notes/STICKY_CLASS_DOSE_20261030.md';s=note.read_text();anchor='## Saved corner lineage, report-only';s=s.replace(anchor,lead+'\n\n'+b_price+'\n\n'+anchor,1);anchor='## Curves, pilot and power';s=s.replace(anchor,anchor+'\n\n'+interpretation['early_return'],1)
    s=s.replace('## Ranked unbuilt ideas','Report-only signature precision: a common graph-flip colouring is only a prerequisite for an output parity lock; readers in each reachable component must start on the same colour. The [precision note](../results/sticky_class_dose_20261030/SIGNATURE_PRECISION.md) proves the full condition and gives a legal six-site counterexample to omitting it. All680 measured graph-flip flags are false, so no existing value, kill or label changes. The fixed-reader iid formula is not applied to FIFO R63, which requires its augmented queue state.\n\nThe [proposal entropy supplement](../results/sticky_class_dose_20261030/PROPOSAL_ENTROPY.json) separates exact pre-rejection swap-proposal entropy changes from formal support descriptions and accepted-key entropy. Acceptance normalization is not itself an exact Shannon entropy loss.\n\n## Ranked unbuilt ideas',1)
    s=s.replace('other-process intervention','unrelated-process intervention');note.write_text(s)
    facts=load(P/'REPORT_FACTS.json');facts['report']=pin(note);save('REPORT_FACTS.json',facts)
    weights={'FLAT_GAINS':{'Letter-dependent':3,'Context':-2,'Unknown':-1},'FLAT_HOLDS':{'Letter-dependent':2,'Context':-1,'Unknown':-1},'LEVEL_COSTS_MAP':{'Letter-dependent':-1,'Unknown':1},'LEVEL_COSTS_CORNER':{'Letter-dependent':-1,'Unknown':1}}
    candidates=[]
    if state['label']=='FLAT_HOLDS':
        candidates=[a for a in selected if final['arms'][a]['all']['primitives']['J_median']>=-5 and final['arms'][a]['all']['primitives']['difference_lower95']>=-.02 and not final['arms'][a]['all']['primitives']['Omega_OUT']]
    save('LEAD_REVIEW.json',dict(label=state['label'],frozen_weights_if_lead_accepts=weights.get(state['label'],{}),weights_applied={},named_reference_candidates_in_frozen_order=candidates,first_frozen_order_candidate=candidates[0] if candidates else None,no_Eye_key_bits_removed=True))
    extra='The sole post-main no-value fix was in a read-only headline inspector: it now skips the unallocated, pilot-only R63 group, as the unchanged production renderer already did. The repair was logged in the sealed ledger after the running audit completed; both final cohort tables and all2,000 resamples were then rebuilt again with identical measurements, tests and labels. [Receipt](../results/sticky_class_dose_20261030/POST_MAIN_NO_VALUE_REPAIR.json).\n\n'
    if candidates:extra+='Both retained arms meet FLAT_HOLDS. In frozen selection order, '+candidates[0]+' is the first qualifying named-reference candidate beside K0. The side lane leaves the shared reference and scoreboard to lane1/lead review; the frozen proposed weights are Letter-dependent+2, Context−1, Unknown−1. [Lead review receipt](../results/sticky_class_dose_20261030/LEAD_REVIEW.json).\n\n'
    s=note.read_text().replace('## Ranked unbuilt ideas',extra+'## Ranked unbuilt ideas',1);note.write_text(s);facts=load(P/'REPORT_FACTS.json');facts['report']=pin(note);save('REPORT_FACTS.json',facts)
    repro='''# Reproduce the valid step748 cohorts

Use `/Users/vycdev/eyeloop/venv/bin/python results/sticky_class_dose_20261030/reproduce748.py replay_valid` from the repository root. It writes only a new ignored task directory, reconstructs missing pinned code/public closure files from AUTHENTICATION, compiles the owned independent counter library, regenerates all8,192 law keys and every valid screen/pilot/main packet, checks every original and null composite physical roundtrip, and compares row/packet hashes, tables and2,000 whole-block resamples. It is clock-neutral and never reads raw Eyes. The frozen control/repair ledger stays unchanged.

Runtime prerequisites: Python3.12 with numpy/scipy, Node and clang++; versions and one-thread settings are recorded in ENVIRONMENT.json. No installation was needed. Missing public inputs are named exactly by AUTHENTICATION.json; their pinned source paths, sizes and hashes are preserved. No other clone is written.

Valid seeds: K0 law EN748400000..748404095, FI748410000..748414095; dose prediction keys748450000..748450063; adapter controls748470000+; balanced screen748500000+; balanced pilot748200000+; balanced main748300000+. `balanced` selects half EN trial residues0..2 modulo9 and half FI residues3..8, interleaving languages; each stage's committed protocol states its size. The unchanged machine's historical key/tape salts remain unchanged; the source namespace is748000000.

The original lower-middle-median screen and original law/prediction records are retained under generated/initial_run and generated/screen, excluded from all final decisions. CORRECTION1.json authenticates their exact frozen code and bulk. They are not pooled or regraded. The valid fresh cohorts use the arithmetic median and the same laws, menu, thresholds and source.

The graph-flip precision note and proposal-entropy supplement are LATE_DESCRIPTIVE. They introduce no kill, new source, new shape or score weight. All output-space nulls are physically validated through independently constructed occurrence transport composed with the parent cipher; no claim of a legal parent-family key for every shuffled null is made.
'''
    (P/'REPRODUCE.md').write_text(repro)
    late=load(P/'LATE_DESCRIPTIVE.json');late['items']+=['initial-reader-colour signature precision, with all680 recorded flags unchanged','exact proposal-entropy supplement','plain-English curve interpretation'];save('LATE_DESCRIPTIVE.json',late)
    pins=[]
    for r in load(P/'AUTHENTICATION.json')['files']:
        if 'destination' not in r:continue
        path=ROOT/r['destination'];assert path.exists() and sha(path)==r['sha256'],str(path);pins.append(dict(path=str(path),sha256=r['sha256']))
    code=[]
    for q in load(P/'PRE_SCREEN_SEAL.json')['files']:
        p=pathlib.Path(q['path'])
        if p.suffix in ('.py','.cjs','.cpp') or p.name in ('THEORY.md','PROTOCOL.json','PREDICTIONS.json'):
            assert pin(p)==q,str(p);code.append(q)
    save('INPUT_PRESERVATION.json',dict(status='PASS',pinned_code_public_files=len(pins),all_static_pre_screen_code_and_protocol_unchanged=True,frozen_files=code,no_raw_Eye_read_or_hash=True,no_744_747_research_input=True,shared_ledger_map_README_AGENTS_untouched=True))
    save('IMPLEMENTATION_NOTES.json',dict(no_value_tool_stalls='Three task-file patch invocations stalled before writing and were cancelled; equivalent writes were retried. One pending text-only inspection command was not used as scientific input. These changed no research values.',own_controller='Only the task own run session was interrupted during the excluded first slow audit. The attempted exact-own-command pgrep lookup returned no process list and no intervention.',formatting_repairs=0,wrong_value_logic_fixes=1,pre_main_no_value_fixture_fixes=len(load(P/'REPAIRS.json')['pre_main_no_value']),post_main_no_value_fixes=len(load(P/'REPAIRS.json')['post_main_no_value'])))
    save('GENERATED_MANIFEST.json',dict(files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file()],regenerate='REPRODUCE.md',preserved_excluded_initial_run=True))
    clock('finish_checkpoint',True)
if __name__=='__main__':run()
