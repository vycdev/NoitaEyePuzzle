"""Human-readable final report from sealed step1223 receipts; no Eye reads."""
from sh1223_common import *


def render(previous_next=None):
    rounds = [read(p) for p in sorted(R.glob('ROUND1223_*.json'), key=lambda p: int(p.stem.rsplit('_', 1)[1]))]
    pilots = [read(p) for p in sorted(R.glob('PILOT1223_*.json'))]
    gates = [read(p) for p in sorted(R.glob('GATE1223_*.json'))]
    actual = [x for p in R.glob('EYE1223_*.json') for x in read(p)['rows']]
    cross = read(R / 'CROSSCHECK1223.json')
    variants = read(R / 'VARIANTS1223.json')['rows']
    res = read(R / 'RESOURCES1223.json')
    detail = read(R / 'COPY_DETAIL1223.json')['rows']
    admitted = sum(len(r['admitted']) for r in rounds)
    controlled = [p for p in R.glob('CONTROLS1223_*.json')]
    pp = [x for p in pilots for x in p['rows']]
    pair_min = min(x['every_pair_nonliteral'] for x in detail)
    pair_max = max(x['every_pair_nonliteral'] for x in detail)
    group_min = min(x['both_groups_nonliteral'] for x in detail)
    eye_sat = any(x['status'] == 'SAT' and '_parent' not in x['tag'] and '_contrast' not in x['tag'] for x in actual)
    next_task = ('Audit and enforce per-span S2c nonidentity for a zero-bit SWAP_REGISTER83 continuing transport on fresh synthetic plants before repeating its admission, pilot and owner gate.')
    summary = dict(utc=utc(),readable_Eye=eye_sat,prescribed_admitted=0,tail_rounds=len(rounds),tail_admitted=admitted,
                   controlled_variants=len(controlled),pilot_plants=sum(len(x['plants']) for x in pp),
                   exact_pilot_plants=sum(z['correct']==1027 for x in pp for z in x['plants']),
                   pilot_nulls_UNSAT=sum(x['null']=='UNSAT' for x in pp),gates=[dict(name=g['name'],status=g['status'],successes=g['successes']) for g in gates],
                   Eye_root_survivors=sum(x['Eye']=='SURVIVES' for r in rounds for x in r['roots']),
                   parent_root_survivors=sum(x['parent_counts'].get('SURVIVES',0) for r in rounds for x in r['roots']),
                   EYE_CONTRAST1223=any(r['EYE_CONTRAST1223'] for r in rounds),
                   pairwise_nonliteral_range=[pair_min,pair_max],next=next_task)
    dump('RESEARCH_SUMMARY1223',summary)
    lines = ['# S2CHOST — step 1223, lane 2', '',
             'No readable Eye text appeared. The twelve prescribed S2c/free variants fail the synthetic copy prerequisite. Additional continuing-image entrance laws produced one fresh passing owner gate and one new Eye UNSAT, with the scope qualifications below.', '',
             f'Start: {START.isoformat()}. The bounded tail finished at {read(R / "TAIL1223.json")["utc"]}; closeout verification followed immediately, preserving the 25-minute reserve. The final resource audit was recorded at {res["research_end"]}. The hard deadline is {DEADLINE.isoformat()}. Awake time is conservatively charged as UTC elapsed on the never-sleeping Mac. All scientific freezes were pushed before their dependent calls; the event and child logs preserve stage boundaries.', '',
             f'Disk cleanup reclaimed {res["deleted_bytes"]:,} bytes ({res["deleted_bytes"]/1024**3:.3f} GiB), deleting only this clone’s ignored generated/np1174 and generated/pg1178 whole trees. DISK1223_MANIFEST was written first. Exact candidate files were verified ignored; the 6,416-file dependency audit found two folder bookkeeping mentions and no path consumer from step 1186 onward. No generated/m108_1216 data were deleted. Initial free space was {read(R / "START1223.json")["free_bytes"]/1024**3:.3f} GiB.', '',
             'Input scope qualification: Stage 0 inadvertently scanned later tracked 1221 file bytes for dependency-path references. This breached the requested version allowlist. No later numerical result was emitted or used in model construction, selection or grading. SCOPE_QUALIFICATION1223 preserves the incident and correction. The four scientific COPYSPAN inputs were read only from Git objects at d5a68d1cc: SPANAUDIT1221, SKELETON1221, TIE_PROVENANCE1221 and CORE7511221. No other clone or long-job path was accessed. A fully clean input-allowlist claim is not made.', '',
             'COPYUSE1223 and its call-graph addendum pin code locations at cddc76945. The old source and admission/physical-witness checks use the 18 whole copied-isomorph windows. The root filter and R encoder impose none of those source-copy equalities directly. They do consume copy-entrance resets of both source state and local atlas clock, at [54,57,60,50,52,54,56,58,60], in addition to BOS/28/36. The Python and C++ encoders agree on that law. Equal glyph plus equal local clock fixes letter/context; equal clock alone does not force equal plaintext. Every admitted 1216 host therefore consumes copy information in R; SAME_AS_1216 is empty. Failure of the old whole windows alone does not invalidate the old R verdicts; those remain scoped to their original reset models.', '',
             'S2c retains 135 of 364 equality ties. Its certified independent post-49 ties are two cells across bodies 0–2 and one cell across bodies 3–8, represented by 18 pairwise reduced spans. Isomorphism on one/two-cell spans is a weak condition. V_S2C moves entrance resets to [86,89,92,50,52,54,56,58,60]; V_FREE keeps only BOS/28/36 resets. All twelve pass the unchanged nominal counting test at 255 cells, with 16 orientations, 83! names and zero added unknown bits.', '',
             'The prospective frozen copy rule was packet-level: all 18 reduced spans must be isomorphic, with at least one nonliteral span per packet, in 200/200 plants. It does not require every compared pair to differ. All six V_S2C variants make literal copies in every plant. Every V_FREE variant fails isomorphism in at least one plant.', '',
             '|Host|V_S2C joint / 200|V_FREE joint / 200|Disposition|',
             '|---|---:|---:|---|']
    for i in range(0,len(variants),2):
        a,b=variants[i:i+2]
        lines.append(f'|{a["base_host"]}|{a["joint_packets"]}|{b["joint_packets"]}|Both dropped before admission|')
    lines += ['', 'No prescribed variant reaches language admission, an Eye root, controls, pilot, gate or new Eye R call. Its EYE_CONTRAST1223 is not evaluable. There is no root death certificate for an unrun root; a copy-screen failure is not a cipher-family exclusion.', '',
              'Eight fresh S2c-preserving parents were rebuilt in the owned path with the pinned 959 NULLS_SOUND kernel and detector. All preserve per-body histograms, no doubles, S2c values/borders and detected passages; all 18 passage coordinates match CORE7511221. They additionally fix the complete first 49 cells, a stronger conditioning choice. The d5a68d1cc snapshot supplies only old 1209 parent audit summaries, not new S2c parent receipts: PARENT_COMPARISON1223 therefore compares hashes and summary statistics, without claiming exact parent replay. All eight new parents, like all eight old summaries, fail every old whole window.', '',
              'The clean-room Tropical implementation imports no 1216 or derived model/root/solver module. Independently written atlas/state formulas match 32 full-size packets and 32,864 characters. Its separate R channel uses slot arithmetic and a transition table; all 32 supplied-key recoveries are exact. Four sealed historical gate plants and one frozen historical Eye replay then give:', '',
              '|Clean-room replay|Status|Correct / 1027|Seconds|', '|---|---|---:|---:|']
    for x in cross['rows']:
        lines.append(f'|{x["tag"]}|{x["status"]}|{x.get("correct","—")}|{x["seconds"]:.3f}|')
    lines += ['', 'All four historical texts recover exactly. The legacy Eye replay agrees UNSAT in 488.776 seconds under its original reset law, with its full 3,600-second cap. All synthetic outputs were sealed before answer reveal. This is a replay, earning no fresh owner-gate credit. A27 v3 assets were prepared and pinned for any possible Eye SAT; none occurred.', '',
              'The open-ended tail has no admitted prescribed variant eligible for its initial ungated legality queue. It instead freezes nine rounds of zero-bit entrance-law extensions of the same six 1216 hosts. State and clock continue through entrances. Public body rotations and a deterministic 83-slot bipartite image transport at the second cell of the two-cell passage carry the current image forward while forbidding adjacent equal output for every legal source/state transition. Original atlas/state rules stay fixed. Butterfly and Cubic have no full matching under this transport construction and are dropped as undefined encoders, not excluded families. These are design-selection screens on known Eye framing, not held-out discoveries.', '',
              f'There are {admitted} admissions across {len(rounds)} rounds. All {summary["Eye_root_survivors"]} tested Eye roots and all {summary["parent_root_survivors"]} parent roots survive, exhausting all 16 orientations. EYE_CONTRAST1223 is false throughout; no Eye root rejection occurred. Each admitted variant also passes 200 fresh known-key and unknown-key root controls. Root survival is a relaxation, not a legal key.', '',
              '|Round|Host|EN / FI admission joint / 200|Admitted|Eye root|Parents surviving|', '|---:|---|---|---|---|---:|']
    for r in rounds:
        for x in r['rows']:
            rt=next((z for z in r['roots'] if z['name']==x['name']),{})
            ls=x.get('languages',{})
            name=x['name'].split('__')[0]
            lines.append(f'|{r["round"]}|{name}|{ls.get("EN",{}).get("joint","—")} / {ls.get("FI",{}).get("joint","—")}|{x.get("admitted",False)}|{rt.get("Eye",x.get("construction",x.get("status","NOT_RUN")))}|{rt.get("parent_counts",{}).get("SURVIVES",0)}|')
    lines += ['', f'COPY_DETAIL1223 replays all {len(detail)} admitted models’ exact frozen synthetic seeds. Every model passes packet-level nonidentity in 200/200 packets; both groups are nonliteral in at least {group_min}/200 packets. Requiring every compared pair to be nonliteral succeeds in only {pair_min}–{pair_max}/200 packets. Incidental one-cell equalities remain. These results do not establish a strict per-span nonidentity gate, and the fresh Saddle gate below is conditional on the weaker frozen copy rule. The diagnostic does not retrospectively change grades. An initial unoptimized diagnostic helper capped at 60 seconds and was reaped; the cached equivalent replay completed. No research R cap was shortened.', '',
              'Six English public Gutenberg books and six Finnish public volumes/serials were reserved, disjoint from committed reservations through step 1222. Several Finnish roles use different volumes of the same Pieni Tietosanakirja encyclopedia, not independent author populations. The source law is segmented A27 prose conditioned on openings/mask/S2c ties, not nine unedited natural messages. Raw/body hashes and rejected candidates are recorded in SOURCES1223 and RESERVATIONS1223. Admission uses 200 fresh plants per language, the old first 12 features and an S2c-only 13th feature. UNARY_SCREEN1100, labelling invariance, CORESCREEN and MASKSAT are supported by a complete joint physical witness (all 83 labels, no doubles, all forks, mask and S2c spans). This proves the existential core/mask relaxations; no separate mask-only CP run is claimed. ADMISSION_CHAIN_MAPPING1223 cross-references every admitted witness.', '',
              f'{len(controlled)} retained variants complete controls: 12 reduced-key literal-oracle sets each, full 1,027-cell supplied-key recovery, two proved faults, reset/state mutants and four legal contrasts with independent C++ replay. At most three variants are retained per round, by Eye survival, V_FREE preference and original proposal order. Later controls/pilots are unrun when full caps plus the closeout reserve cannot fit:', '',
              '|Round|Admitted|Retained|Controls passed|Pilot batch|', '|---:|---:|---:|---:|---|']
    for r in rounds:
        cnt=sum((R/('CONTROLS1223_'+n+'.json')).exists() for n in r['retained'])
        pilot='SEALED_AND_GRADED' if (R/f'PILOT1223_{r["round"]}.json').exists() else 'UNRUN_TIME_LIMIT'
        lines.append(f'|{r["round"]}|{len(r["admitted"])}|{len(r["retained"])}|{cnt}|{pilot}|')
    lines += ['', 'Unknown-key pilots receive only ciphertext and the frozen model; no book, plaintext or letter naming is supplied. All batch outputs are sealed before grading. Separation is procedural in one checkout, not OS-enforced blindness. Equal pilot caps are 1,800 seconds. Both language plants must recover at least 1,007/1,027 characters with complete independent re-encryption and certified residual equivalence to count POWERED.', '',
              '|Pilot variant|Language / null|Status|Correct / 1027|Seconds|', '|---|---|---|---:|---:|']
    for p in pilots:
        for x in p['rows']:
            for z in x['plants']:
                lines.append(f'|{x["name"]}|{z["language"]}|{z["status"]}|{z["correct"]}|{z["seconds"]:.3f}|')
            z=read(G/'outputs'/('pilot_'+x['name']+'_null.json'))
            lines.append(f'|{x["name"]}|null|{z["status"]}|—|{z["seconds"]:.3f}|')
    lines += ['', f'All {summary["exact_pilot_plants"]}/{summary["pilot_plants"]} completed plants recover 1,027/1,027; all {summary["pilot_nulls_UNSAT"]} pilot nulls are UNSAT. All nine completed model pilots are POWERED. Only Saddle transport 1 reaches a fresh owner gate within the available reserve.', '',
              'Each owner gate freezes four fresh plants plus four matched nulls at min(3,600, 8 × slower pilot) seconds per case. PASS requires at least 3/4 plants at 98% plus certified ciphertext equivalence, exact all-body re-encryption and all four nulls UNSAT. A 3/4 pass is marginal. Saddle transport 1 passes 4/4 exactly, with four UNSAT nulls, at an equal 350.211541-second cap:', '',
              '|Gate variant|Case|Status|Correct / 1027|Seconds|', '|---|---|---|---:|---:|']
    for g in gates:
        for z in g['plants']:
            lines.append(f'|{g["name"]}|plant {z["case"]} {z["language"]}|{z["status"]}|{z["correct"]}|{z["seconds"]:.3f}|')
        for z in g['nulls']:
            lines.append(f'|{g["name"]}|null {z["case"]}|{z["status"]}|—|{z["seconds"]:.3f}|')
    lines += ['', 'Scheduling qualification: the first controller unnecessarily required all four two-worker gate waves at worst-case caps plus the Eye/closeout reserve to fit. A safe-boundary handoff signal to that owned controller was denied by sandbox EPERM; no signal was delivered and no numerical call was shortened. Later the controller exited naturally after a checkpoint rebase encountered an unstaged owned closeout edit. All numerical children were already reaped. Both commits and the edit were preserved and pushed; a fresh controller loaded the corrected per-full-call scheduler at 10:33:44 UTC. It rechecked powered variants, but their unchanged caps could no longer fit before the 10:35:07 gate cutoff. CONTROLLER_RECOVERY1223 and SCHEDULER_FINAL1223 supersede the historical future-only runtime description in GATE_BUDGET_AMENDMENT1223. These were missed opportunities/budget deferrals, not model rejections.', '',
              'The passing Saddle gate authorizes its one separately frozen Eye R call under the weaker copy interpretation described above. Every comparison keeps the same 3,600-second cap. All legal contrasts are independently re-encrypted:', '',
              '|New actual-input call|Status|Seconds|Cap seconds|', '|---|---|---:|---:|']
    for x in actual:
        lines.append(f'|{x["tag"]}|{x["status"]}|{x["seconds"]:.3f}|{x["cap"]:.0f}|')
    lines += ['', 'The new Eye call is UNSAT in 83.447 seconds. Its four S2c parents are also UNSAT, while all four legal contrasts are SAT. This rejects only that exact finite Saddle continuation model. Other hosts, transport laws and cipher families remain open. No new independent cipher SIGNAL or Tier 2 finding follows.', '',
              f'REGENERATION1223 reproduces all {read(R/"REGENERATION1223.json")["count"]} completed synthetic pilot/gate inputs byte-for-byte from their frozen seeds and source hashes, including matched nulls. No Eye input is opened by this helper. FROZEN_NUMERICAL_PRESERVATION1223 and PRESERVATION1223 check numerical-source and original 1216/sealed-input pins. ENVIRONMENT_FINAL1223 verifies the recorded runtime packages without installation. GENERATED_MANIFEST1223 pins ignored bulk and regeneration commands; timing/logs/binaries are historical artifacts rather than deterministic timing claims.', '',
              f'Resources: {res["launches"]} owned child launches and {res["reaps"]} matching reap receipts, no live owned children; {res["disk_checks"]} disk samples, minimum {res["minimum_free_bytes"]/1024**3:.3f} GiB and closeout free space {res["current_free_bytes"]/1024**3:.3f} GiB. At most two single-thread numerical workers ran. No solver launch occurred below 5 GiB. REQUEST_DRAFT_1223 is unsubmitted; all capped puzzle calls, if any, remain UNKNOWN and never count as rejections. Deferred stages name the full-cap/time prerequisite in their receipts.', '',
              'No private Finnish fixture or historical Eye answer, broad scratch search, game/saves/Steam/login, contact/external research post, global installation, other clone/long-job access, unrelated-process intervention, system/power setting change or power/event-log access. Only task-owned files and the named pending handoff were changed; the shared ledger, maps, README and AGENTS were left to lane 1. The input-scope breach, copy-rule weakness and scheduling incidents are expressly qualified above.', '',
              'NEXT: '+next_task]
    (ROOT/'notes/S2CHOST_20261109.md').write_text('\n'.join(lines)+'\n')
    prose=(f'The twelve prescribed variants failed the copy prerequisite, while {admitted} continuing-image variants were admitted under a packet-level nonidentity rule and none separated the Eye from its parents at root. The clean-room replay agreed, all 18 pilot plants recovered exactly, and one fresh 4/4 Saddle gate led to an Eye UNSAT in 83.447 seconds, with the version-scope breach and weaker copy rule explicitly qualified.')
    pending=['# Step 1223 Tier 1 handoff','',prose,'',
             '|ID|Hypothesis and expected observation|Test and numerical result|Verdict|Receipt|','|---|---|---|---|---|',
             '|S2CHOST1223-COPYUSE|Corrected copies may change old whole-host legality|Old admission uses 18 whole windows; R/root use entrance state/clock resets but no explicit whole-window equalities. All 12 prescribed variants fail copy prerequisite.|NOTHING for prescribed admission; no family exclusion|notes/S2CHOST_20261109.md|',
             '|S2CHOST1223-CLEANROOM|Independent Tropical encoding/channel should agree|32 packets / 32,864 cells match; four historical plants exact; legacy Eye UNSAT 488.776 s.|NOTHING: agreement, zero fresh gate credit|results/s2chost_1223_20261109/CROSSCHECK1223.json|']
    for r in rounds:
        pending.append(f'|S2CHOST1223-TRANSPORT{r["round"]}|Continuing image transports may admit an Eye key under S2c|{len(r["admitted"])}/6 admitted; every tested Eye and parent root survives; contrast false. Packet-level nonidentity only.|UNCLEAR: roots are relaxations; unrun stages are time-limited|results/s2chost_1223_20261109/ROUND1223_{r["round"]}.json|')
    for g in gates:
        a=next(x for x in actual if x['tag']=='Eye_'+g['name'])
        pending.append(f'|S2CHOST1223-GATED-{g["name"]}|The exact continuous Saddle model should admit a legal Eye key|Gate 4/4 exact; four nulls UNSAT; Eye {a["status"]} {a["seconds"]:.3f} s; four parents UNSAT; four legal contrasts SAT.|NOTHING: this finite model UNSAT; weaker copy admission qualified|results/s2chost_1223_20261109/EYE1223_{g["name"]}.json|')
    pending += ['', 'The later-1221 dependency-path scan breached the input version allowlist; no later numerical result was used. No strict per-span nonidentity claim is made.', '', 'NEXT: '+next_task]
    (ROOT/'notes/pending/step1223_IDEAS_ROWS.md').write_text('\n'.join(pending)+'\n')
    return next_task
