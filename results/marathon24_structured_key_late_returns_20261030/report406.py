"""Pure renderer; receives finalized aggregates only, including all stop branches."""
from common406 import *
from study406 import table,MARGINALS
def render(b):
    v=b['verdict'];out=['# Marathon 24: structured K0 keys and late returns — step 406','',f"**{v['verdict']}. No readable unknown text appeared or was sought.** {v['reason']}",'',
    'Synthetic data only. UTC start 2026-10-30T00:58:16Z; four-hour cap, charging UTC elapsed as awake on the nonsleeping Mac. One computational worker and one numerical thread; subprocesses run serially at inherited below-normal priority. Every stage is clocked and checkpointed. No Eye arrays, hashes, key fits, recovery attempt, private fixture or historical answer was accessed. The owner’s 98% plus proven-equivalence gate remains unchanged and untested.','',
    '## Frozen mechanism, sources and controls','',
    'Only the secret-key sampler changes. Every arm is consumed by the byte-copied canonical K0 engine (381 physical form compatible with the 172 census), with id K0, H=0, one fixed read bank and one fixed action per letter. Each action is Q composed with exactly eight transpositions, including cancelling padding where needed. Raw universal no-double legality is checked; no action repair, reader guard or history-dependent reader is introduced. Independent inverse-site replay reconstructs every action from its eight swaps and checks every original plaintext and ciphertext. The unchanged 172/card-v5 counters and 368/382 floor definitions are used, with the independent 380 geometric distinct-label triangle counter. The independent 282 detector must reproduce 172’s passage arrays.','',
    'The source is the unchanged inherited 172/default K0 comparison factory as carried by 370: 271 A+BE3, nine bodies, shared opening tree, 1,027 total / 867 post-opening characters, EN27/FI30, nine pinned public books read only at the main checkout’s data root. Source-level fork patches retain the factory’s three-token natural corpus edits and protected quotations. New trial and sampler namespaces are 406000000+; historical source/key internal namespaces remain frozen to preserve the baseline. No arm conditions on its output. K0 is the exact historical rejection-sampled random TC8 key baseline, rather than a claim of uniformity over every permutation bank.','',
    'Every original gets its own isomorph-block-preserving null: 2,048 feasibility-conditioned common-label transposition proposals, followed by residual shuffling with exact per-body histograms, fixed openings/fork positions, unchanged inherited block kernels and no doubles. This null has no mixing/uniformity certificate. Redetection can add passages; inherited triangle support is separately checked exactly. Nulls are structural controls, not unknown-key readable-text tests.','',
    'The complete serialized exporter → validator → finalizer → report path was rehearsed on two artificial groups before any pilot draw. Artificial 32-group score fixtures exercise STRUCTURED_ESCAPE, both STRUCTURED_PARTIAL branches, NONE and FAILED_CONTROL; missing/duplicate records and corrupted counts, keys, nulls and triangle support are rejected. These fixtures earn no scientific credit. Both committed 397 N83 witnesses are independently replayed in pull-deck and inverse-site engines: support32, E8=0, S2=66, zero triangle conflicts, universally legal eight-swap tapes. They supply three-body physical controls, not nine-body natural-source floor credit.','']
    if 'catalog' in b:
        cat=b['catalog'];out+=['## Personas and structured key catalogue','', 'New reasoning perspectives, used by this one executor: '+ '; '.join(cat['personas'])+'. Prior Marathons18–23 persona inventories, IDEAS and the research map were checked. Novelty is scoped to the concrete finite key prior, not the underlying group operation or worldwide invention. '+str(cat['new'])+' of '+str(len(cat['entries']))+' priors are new within that scope.','',
        'The initial face deck is explicitly restricted to D(x)=alpha*x+beta mod83, with 82*83=6,806 choices (12.733 bits). It is included in every key count. Q is public +1 around the stated long ring; readers are fixed even coordinates unless IR9 says otherwise. Arbitrary face permutations are not silently treated as free: restoring them adds log2(83!)-log2(6806), about401.4 bits. Tiny tapes preserve parity, so Q maps reader origins outside the even read bank. Eight swaps constrain the represented action, not eight distinct transpositions.','',
        '|Family|Scoped novelty|EN / FI key bits|Selected|Law and 397 rationale|','|---|---|---:|---|---|']
        for e in cat['entries']:out.append(f"|{e['id']}|{e['novelty']}|{e['bits_en']:.3f} / {e['bits_fi']:.3f}|{e['id'] in b.get('selected_arms',ARMS)}|{e['law']} {e['spec']}|")
        out+=['','Exact counts, nearest priors, distinctions and pre-draw predictions are in CATALOG.json. A ≤80-bit parameter space alone does not establish ≤2^40 search; the conditional key counts here also restrict the face labels and alphabet-to-action assignment.','']
    if 'toy' in b:
        out+=['## Toy screen','',b['toy'].get('description','')+' Toy comparisons are conditional on their stated finite key/source prior; they are not full-size natural-prose predictions.','']
        if 'cells' in b['toy']:
            out+=['|Family|Legal / draws, all N7–9|Early2 / total8|Distinct support mean|','|---|---:|---:|---:|']
            for a,cells in b['toy']['cells'].items():
                legal=sum(c['legal'] for c in cells);draws=sum(c['draws'] for c in cells);early=sum(c['early'] for c in cells);total=sum(c['total'] for c in cells);sup=sum(c['support_sum'] for c in cells)
                out.append(f"|{a}|{legal}/{draws}|{early}/{total} = {early/total if total else float('nan'):.6g}|{sup/legal if legal else float('nan'):.6g}|")
            out+=['']
    if 'predictions' in b:
        out+=['## Predictions frozen before natural-text draws','', '|Arm|Predicted E8 / S2 / triangle median / joint per8|Measured pilot E8 / S2 / triangle median / joint per8|','|---|---|---|']
        for a,p in b['predictions'].items():
            c=b.get('pilot',{}).get('cells',{}).get(a)
            measured='not drawn' if c is None else f"{c['E8']['median']:.6g} / {c['S2']['median']:.6g} / {c['triangle_agreements']['median']:.6g} / {c['joint']}/8"
            out.append(f"|{a}|{p['E8']} / {p['S2']} / {p['triangle']} / {p['joint']}/8|{measured}|")
        out+=['']
    for name in ['pilot','main']:
        if name in b:out+=[table(b[name],'## '+name.title()),'']
    if 'power' in b:out+=['Pilot power: '+json.dumps(b['power'],sort_keys=True)+'.','']
    if 'selection' in b:out+=['Advancing arms: '+(', '.join(b['selection']['selected']) or 'none')+'. '+b['selection']['reason'],'']
    out+=['## Decision and interpretation','',
    'Pilot power requires baseline median E8 within[.38,.52] and joint floors≥2/8, plus a physically injected 397 control with E8≤.30. Failure forbids main and gives FAILED_CONTROL. The injected control is eight fresh affine face relabellings of the committed three-body witness, independently serialized/replayed; it tests the lateness instrument, not natural-text feasibility. Candidate advancement requires median E8≤.35 and triangle support≥25 with zero conflicts in≥3/8 groups. All advancing arms, at most the six frozen candidates, accompany K0 in32 new groups (16EN/16FI).','',
    'The corner is interpreted conservatively: median E8≤.227 and .227 inside empirical nearest-rank central95; median S2 in[55,80]; median triangle support≥25 and zero conflicts; joint six-floor count≥10/32. Since the requested PARTIAL verdict mentions marginal failures, escape additionally requires published b and all four 155 marginals inside their central95 intervals. All interpretations are frozen before pilot. Main intervals use2,000 whole-group, language-stratified bootstraps with shared indices across arms/nulls. These conditional descriptive intervals are not independent body/label samples or universal exclusions.','',
    'Six floor order: passages18, extras13, maximum distinct signed offsets4 on one body pair, closure certificate69, noncommuting119, triangle distinct-label support25 with zero conflicts. Closures stop at a sufficient69 lower-bound certificate; a capped closure search cannot pass. Full five-window lag profiles, S2, b, bc, four marginals, all floor counts and triangle conflicts are exported.','']
    if 'main' not in b:out+=['Main: **NOT RUN — '+v['reason']+'**. No main counts, bootstrap intervals, ablation or search-feasibility claim is imputed.','']
    if 'diagnosis' in b:out+=[b['diagnosis'],'']
    if 'bootstrap' in b:out+=['BOOTSTRAP.json contains all2,000-resample intervals and paired null/baseline contrasts.','']
    if 'search' in b:out+=[json.dumps(b['search'],indent=2),'']
    out+=['No raw Eye input, private fixture, external research post/contact, login, game/save, installation, other-process intervention, settings/power change or event-log access occurred. No unknown text was decrypted. Supplied public prose is synthetic input only. Historical files and shared ledgers were preserved. Initial filename-only discovery was broader than necessary; no excluded397/398/402 result content was opened beyond the three explicitly authorized397 files. Unused historical scalar constants were not comparison inputs.','',
    '[Compact receipts and reproduction](../results/marathon24_structured_key_late_returns_20261030/REPRODUCE.md). Lane1 owns the shared research map; its proposed entry and Tier1 rows are handed off in notes/pending/step406_IDEAS_ROWS.md.','', 'NEXT: '+v['next'],'']
    return '\n'.join(out)
def bundle():
    b=dict(verdict=read('VERDICT.json'))
    for name in ['catalog','toy','pilot','main','power','selection','bootstrap','search']:
        if (OUT/(name.upper()+'.json')).exists():b[name]=read(name.upper()+'.json')
    if 'catalog' in b:b['predictions']=b['catalog']['predictions']
    return b
def main():
    b=bundle();text=render(b);p=ROOT/'notes/MARATHON24_STRUCTURED_KEY_LATE_RETURNS_20261030.md';p.write_text(text);assert p.read_text()==render(json.loads(json.dumps(b)))
    save('REPORT_VALIDATION.json',dict(status='PASS',pure_renderer=True,report=pin(p)))
if __name__=='__main__':main()
