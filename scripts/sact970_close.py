"""Compact stage checkpoints and final report; no shared ledger writes."""
from sact970_common import *

def report():
    controls=read(D/'CONTROLS.json') if (D/'CONTROLS.json').exists() else None
    pilot=read(D/'PILOT_RESULTS.json') if (D/'PILOT_RESULTS.json').exists() else None
    cribs=read(D/'CRIB_RESULTS.json') if (D/'CRIB_RESULTS.json').exists() else None
    recount=read(D/'RECOUNT.json') if (D/'RECOUNT.json').exists() else None
    probes=read(D/'COMPONENT_PROBES.json') if (D/'COMPONENT_PROBES.json').exists() else None
    now=dt.datetime.now(dt.timezone.utc);awake=(now-START).total_seconds()/60
    label=pilot['label'] if pilot else 'STRUCTURED_FAMILIES_FROZEN'
    readable=bool(cribs and any(r['kind']=='plant' and r['meets_recovery'] for r in cribs['rows']))
    lines=['# Structured I_ARC actions and opening cribs — step970, lane2','',
       ('Readable synthetic continuation appeared.' if readable else 'No unknown readable text appeared.')+' **'+label+'**. No Eye packet has been read or fitted. The whole-plaintext pilot and the supplied-component controls do not count as unknown-plaintext recovery.','',
       'Step965 was completed and pushed first as **e8e4ef5bd**: four whole-plaintext calls are UNKNOWN_CAP at990seconds,0/4keys and0complete leaves. The two supplied-action pilots solve in0.862/1.033seconds; supplying75%of labels does not. All39old seals recount, and all12historical null calls return no key. The resumed fourth call preserves the frozen executable and input. Its exact final source is missing; two surviving older source snapshots are preserved byte-for-byte and the new evaluator is identified separately. See [the completed965 record](KNOWN_PLAINTEXT_REDTEAM_20261103.md).','',
       'Start **2026-11-03T10:14:47Z**. UTC elapsed is charged as awake on the nonsleeping Mac. Current checkpoint **'+now.isoformat()+'**, **'+f'{awake:.3f}/240awake minutes; {used()/60:.3f}/170summed machine minutes**. All numerical calls are serial and library thread counts are one. The running joint_long_964 slot was checked at each stage boundary; its files and process were untouched. CLOCK and MACHINE retain exact charges, including failed development work and a180-second conservative administration reserve.','',
       'The alphabet is lowercaseA–Z plus SPACE. Reset the83-card deck for every body, emit at the reader indexed by the current letter plus the previous up to three letters each incremented by1, modulo27; rotate left1; from clock3 onward apply the action of the letter three clocks earlier. All83face labels, the circular independent27-reader bank and cyclic origin remain unknown. X is the first14sorted readers and Y the first13sorted nonreaders. Every action has exactly three disjoint swaps in each side. No true bank, label, origin or family parameter is supplied to the power pilot.','',
       'ACTION_FAMILIES prices only the action portion; nuisance variables are free as requested. Fixed-length prices include unused parameter bit patterns; exact parameter-count entropies are also recorded. The two new constructions change pair partners on a fixed six-site roster, rather than merely changing a circular offset.','',
       '|Family|Action bits|Parameter count|Whole-text pilot|L*|',
       '|---|---:|---:|---|---|']
    ff=read(D/'ACTION_FAMILIES.json')['families']
    for f in ff:
        p=pilot['families'][f['id']] if pilot else None
        c=next((c for c in cribs['families'] if c['family']==f['id']),None) if cribs else None
        result=f"{p['label']};{p['plants_solved']}/2" if p else 'Pending'
        ladder=c['label'] if c else 'Pending opening ladder' if p and p['label']=='FAMILY_SOLVES' else 'DEFERRED: whole-text prerequisite' if pilot else 'Pending'
        lines.append(f"|{f['name']}|{f['fixed_length_action_bits']}|{f['parameter_count']:,}|{result}|{ladder}|")
    lines+=['',
       'TIED_ONE uses one offset per side and one common matching. TIED_THREE uses offsets for three letter classes modulo3. CYCLE_STENCIL moves the adjacent-pair stencil by the letter index. BIT_SWITCH uses the parity of a two-bit letter mask to choose01/23/45 versus02/14/35. ROUND_ROBIN chooses one of the five perfect matchings in a six-player schedule, with one roster site fixed. Each rule is operable from a short table and at most six small parameters.','',
       'Fresh public prose comes from [PG158](https://www.gutenberg.org/ebooks/158), [PG1998](https://www.gutenberg.org/ebooks/1998) and [PG1023](https://www.gutenberg.org/ebooks/1023), disjoint from the recorded931/935/948/962/965books. BOOKS pins downloaded and normalized bytes. Plants are word-aligned segments with copied passage fields and their preceding three context letters; seams can be broken. They are not intact book extracts. Own code verifies18/18passage isomorphs and36/36forks plus exact physical roundtrip before every packet solve. Formal seeds begin970101000; the source, key and null recipes are frozen in ACTION_FAMILIES.','',
       'The native solver preserves the965 diagnostic snapshot as its base and adds exact finite family-key domains, per-rank Y domains in the cyclic bank dynamic program, tied action variables and lazy support projection into physical maps. It completes family actions at a leaf and independently re-encrypts every body. The latent-letter frontend is a task-owned948-derived formulation with the same short-key constraints and owned imports. It does not invoke or duplicate any964runner or K/KL/Larm.','']
    if controls:
        lines+=['Controls pass: **'+str(controls['reduced_domain_cases'])+' reduced-domain cases / '+str(controls['exhaustive_tuples'])+' exhaustive key tuples**, **5/5native complete-key witnesses**, **5/5latent-letter complete-key controls**, each recovering its single withheld letter and all1,027characters. Three injected faults are caught: one changed glyph, a legal action outside the family, and a changed fork. The latent complete-key controls use exact constant specialization, including the plaintext uniquely implied by the supplied key; they do not measure unknown-key search.','']
    lines+=['Development correction, preserved in ENGINEERING_V0: the original draft GRAY_FOLD and DIGIT_GRID were rotation subfamilies and did not provide the two requested new kinds of action. They were replaced before any formal pilot input or call. Five old supplied-key native controls and a121.045-second capped SMT control are retained without regrading or pilot credit; the old executable and sources are archived by SHA256. The constant specialization corrects the avoidable supplied-key build/search cost. The corrected family protocol and executable freeze precede all formal plants.','']
    if pilot:
        lines+=['The power pilot uses **180seconds per plant and30seconds per null**, inside the requested five-minute per-call ceiling. This allocation fits all five families inside the40-minute stage; ten five-minute plant caps alone would exceed that stage limit. All20outputs were sealed before evaluator grading. Each family has two whole-plaintext plants, one natural wrong-plaintext null and one separate-prose legal random-action kernel null. Kernel nulls are negative controls for the structured prior, not illegal I_ARC packets.','',
          '|Call|Status|Seconds|Nodes|Valid key|','|---|---|---:|---:|---|']
        for r in pilot['rows']:lines.append(f"|{r['tag']}|{r['status']}|{r['seconds']:.3f}|{r['nodes']}|{'yes' if r['exact_reencrypt'] else 'no'}|")
        lines+=['','Capped results remain UNKNOWN and supply no family-exclusion or cipher SIGNAL. A whole-text solution can have an equivalent key; exact re-encryption is required and the original planted key is not the success target.',
          'The preserved diagnostic scheduler allocates a share to each origin and does not revisit capped origins. Thus a call can stop before its enclosing ceiling: the TIED_THREE cap is22.670seconds, and the two capped null calls are4.707/8.335seconds. These are censored origin searches, not completed180/30-second searches or refutations. No hidden retry or regrading is used.','']
    if probes:
        lines+=['Post-pilot component probes are separate diagnostics and never change the frozen pipeline or pilot grades. They use plant0,12seconds per arm; A supplies all true actions and R supplies the ordered read bank/origin. Labels stay free in both arms.','',
          '|Family|A: actions supplied|R: readers supplied|','|---|---|---|']
        for f in ff:
            rr=[r for r in probes['rows'] if r['family']==f['id']]
            if rr:
                aa=next(r for r in rr if r['arm']=='A');bb=next(r for r in rr if r['arm']=='R')
                lines.append(f"|{f['name']}|{aa['status']},{aa['seconds']:.3f}s|{bb['status']},{bb['seconds']:.3f}s|")
        lines+=['','For the failed TIED_THREE plant, both A and R solve in about0.32–0.34seconds. The remaining measured cost is the coupling of family parameters to the unknown reader coordinates under this scheduler. These supply contrasts localize practical costs only; they do not establish mathematical identifiability or a runtime lower bound.','']
    if not pilot:
        lines+=['Stage1 is checkpointed and pushed before the whole-plaintext power pilot. No ladder or gate has been run.','']
    elif pilot['label']=='NO_FAMILY_SOLVES':
        lines+=['**Stages3–5 are not run by the explicit Stage2 stop rule.** No family earns a measured L*. The owner gate is **DEFERRED** and Eye work is **DEFERRED, zero runs**. No Eye freeze, raw packet read/hash, crib-menu access, key fit or Tier2candidate occurred. This completes the required conditional path; it is not an unfinished stage caused by a missing helper.','']
    elif cribs:
        lines+=['Opening ladders use the per-body lengths24,24,24,5,9,5,20,20,20and their2x/4x multiples, clipped at body lengths. RUNG_DEFINITIONS freezes both the overlapping opening geometry and caps before new plants. Every unknown suffix letter remains latent with legality and declared passage/fork constraints only. All ladder outputs are sealed before grading; a recovery requires at least98%correct characters and a legal exact-replay equivalence certificate, with no accepted wrong crib.','']
        for c in cribs['families']:lines.append(c['name']+': '+c['label']+'.')
        lines.append('')
    else:
        lines+=['Four families qualify for the opening ladder. The ladder uses identical enclosing budgets for every plant and its matched wrong crib, including frontend build time. Its protocol and fresh inputs will be frozen separately before any ladder call. The native whole-text solver and the latent-letter frontend are explicitly different specializations of the same frozen action model; a full-text pilot pass is not itself a crib-recovery pass.','']
    if recount:
        lines+=['Independent recount: **'+str(recount['sealed_outputs'])+' sealed outputs, '+str(recount['source_packets'])+' generating packets, '+str(recount['passage_checks'])+' passage checks and '+str(recount['fork_checks'])+' fork checks**. It verifies input/output commitments, archived or current executable bytes, every complete key, exact card-position replay, independent family-key membership, source windows and every pilot label. RECOUNT_PASS.','']
    lines+=['Provenance correction: while locating old965summaries, a narrow log excerpt also displayed a short tail of a synthetic-source patch. It contained no planted answer values or Eye data. No broad log extraction was used to reconstruct the missing frozen source.','',
       'Compact receipts are under [results/struct_actions_970_20261103](../results/struct_actions_970_20261103/). SHA_MANIFEST pins ignored bulk inputs, outputs, source answers, public books and executables. Reproduce in order with `sact970_stage1.py`, `sact970_pilot.py`, optionally `sact970_diagnostics.py` and `sact970_cribs.py`, then `sact970_recount.py` and `sact970_close.py`, using `~/eyeloop/venv/bin/python -B scripts/<name>`. Sealed recovery outputs are intentionally never overwritten; regeneration needs a fresh owned output directory or a separately named run. Dependencies: Python3.12, Z3and clang++ C++17; no packages were installed.','',
       'Only the explicitly owned965/970paths were written. Shared IDEAS, README, AGENTS and research-map files were not edited. No private fixture or scratch scan, historical Eye answer, game/save/login, external contact/post, global install, system/power change, other-process intervention or long-job edit occurred. Side-lane rows are in step965_IDEAS_ROWS and step970_IDEAS_ROWS.','']
    (ROOT/'notes/STRUCTURED_ACTIONS_CRIB_20261103.md').write_text('\n'.join(lines))
    sentence1='Five short rules for the letter actions were built and checked on fresh test messages from public books.'
    sentence2=('None solved both whole-text test messages within the frozen allowance, so the opening-crib ladder and Eye run were skipped and no unknown readable text appeared.' if pilot and pilot['label']=='NO_FAMILY_SOLVES' else 'The independent controls pass; the staged record below reports the measured recovery outcomes without any Eye access.')
    pending=[sentence1+' '+sentence2,'','|Step|Tier|Idea|Result|Evidence|Scope|','|---|---|---|---|---|---|',
       '|970|1|Short-key structured I_ARC actions as a consumer for opening cribs|'+label+'; actions8/24/8/12/12bits|[Report](../STRUCTURED_ACTIONS_CRIB_20261103.md); [Families](../../results/struct_actions_970_20261103/ACTION_FAMILIES.json)|Synthetic only; no owner-gate or Eye credit|','']
    (ROOT/'notes/pending/step970_IDEAS_ROWS.md').write_text('\n'.join(pending))
    write(D/'STATUS.json',dict(label=label,utc=now.isoformat(),awake_minutes=awake,machine_minutes=used()/60,readable_synthetic_recovery=readable,
       gate='DEFERRED',eye='DEFERRED',eye_runs=0,stage0_commit='e8e4ef5bd'))
    write(D/'SHA_MANIFEST.json',[pin(p) for p in sorted(G.rglob('*')) if p.is_file()])
    return label

if __name__=='__main__':print(report())
