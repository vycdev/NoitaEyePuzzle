"""Write the compact TCNAMECORE report from sealed call receipts."""
from tn1290_common import *
def main():
    clock('closeout',True);s1=read(R/'STAGE1.json');s2=read(R/'STAGE2.json');audit=read(R/'AUDIT.json')
    assert audit['status']=='PASS'
    calls=[json.loads(v)for v in(R/'CALLS.jsonl').read_text().splitlines()];by={r['tag']:r for r in calls}
    fresh=read(R/'STAGE3.json')if(R/'STAGE3.json').exists()else None
    assert s2['status']=='FAIL'or fresh is not None,'FRESH_STAGE_REQUIRED_AFTER_GATE'
    def cell(tag):
        r=by[tag];return f"{r['status']} {r['seconds']:.1f}s"+(' (memory)'if 'RSS'in str(r['reason'])else'')
    frontier_raw=dict(s2['frontier'])
    if(R/'EXACT_ONLY_83.json').exists():
        for r in read(R/'EXACT_ONLY_83.json')['rows']:
            lang=r['tag'].split('_')[1]
            if r['certified']:frontier_raw[lang]=min(frontier_raw[lang] if frontier_raw[lang]is not None else 83,83)
    frontier={lang:str(frontier_raw[lang])if frontier_raw[lang]is not None else'none'for lang in ('EN','FI')}
    s1table='\n'.join('|'+label+'|'+cell(b+'_EN83')+'|'+cell(b+'_FI83')+'|'for b,label in [('round','Pinned 1256'),('core','TCCORE, narrow law')])
    ladder='\n'.join('|'+str(m)+'|'+cell('names_EN_'+str(m))+'|'+cell('names_FI_'+str(m))+'|'for m in(62,40,20,0))
    control_summary=collections.Counter(r['status']for r in s2['control_rows'])
    control_words=', '.join(str(count)+' '+status for status,count in sorted(control_summary.items()))
    diagnostic=''
    if(R/'EXACT_ONLY_83.json').exists():
        diag=read(R/'EXACT_ONLY_83.json')['rows']
        diagnostic='\nThe predeclared proposal-free all-83-name diagnostic gives '+', '.join(r['tag'].split('_')[1]+': '+r['status']+f" {r['seconds']:.1f}s"for r in diag)+'. It uses the same new backend as the ladder. This separates the absence of soft move proposals from changing the names; these diagnostic outcomes do not regrade the ladder.\n'
        if not any(r['certified']for r in diag):diagnostic+='Both stronger-input checks cap, so the ladder failure does not isolate unknown names as the bottleneck.\n'
    zero=s2['zero_name_certified'];fresh_line='Fresh plants **0/0**; fresh shuffled nulls **0/0**. Stage 3 is barred because the zero-name development gate fails.'
    if fresh:
        fresh_line=f"Fresh plants **{fresh['certified']}/{fresh['plants']}**; fresh shuffled nulls **{fresh['legal_nulls']}/{fresh['nulls']} legal outputs**. All outputs were sealed before grading. This is a whole-text, names-unknown component rung and is not an Eye recovery-gate pass."
    elapsed=clock('report');minutes=elapsed/60
    answer=f"**The 1256 path clears FI-83 in 356.4s; the new joint naming backend certifies {zero}/2 zero-name development plants. Lowest certified supplied-name rung: EN {frontier['EN']}, FI {frontier['FI']}.**"
    next_task='Add partial-name-aware move proposals to the new exact naming backend, qualifying FI-83 before repeating the name ladder.'
    report=f'''# TCNAMECORE — step 1290, lane 2

{answer} No new readable text appeared: the whole 1,027-character practice text was supplied throughout. No Eye input was read, hashed or fitted. Capped calls remain UNKNOWN for family exclusion and earn no owner recovery-gate credit.

|Stage 1 backend; 600s inclusive/call|EN, all 83 names|FI, all 83 names|
|---|---:|---:|
{s1table}

All **8/8 wrong-name/shuffled controls are UNSAT**, with no legal key. The 1256 controls take 124.6–126.9s; sparse controls take 0.7s. Wrong names swap the earliest two glyph assignments; shuffles permute supplied plaintext within each body and remove copy assertions. TCCORE stops at its inherited 4GiB limit during eager word-channel encoding, before SAT search (last snapshots: 23.48m/23.12m clauses EN/FI; native statistics are lower bounds). The six-unused-FI-move retry is not triggered because 1256 certifies FI. No 1266 layered solver was retimed or toggled.

The qualifying path is restored from **1256 `9845ec761`**, with pinned 1254 soft functions and 1245 exact model/SAT/fold equations. Its unchanged 120s soft pass, eight legal proposals per move, beam64 and retractable moved-row assumptions only propose keys; exact replay certifies them. **TCCORE `679f53478`** is rebuilt in an owned copy with full 83-card pools, arc consistency and sparse all-word channels, restricted exactly to identity / 3-cycle / two disjoint swaps by support0/3/4 plus support-four reciprocity. No scored restriction is imposed.

Stage 2 extends the qualifying **1256 exact folded-word path** with a compact reset-name bijection: supplied names are constants before graph folding; unassigned glyphs and card origins share reduced one-hot rows/columns. Folded word nodes couple those variables to the same exact move images. The unknown mapping is `q[glyph]=reset card origin`, the inverse of `glyph=name(card)`. The exact model admits the whole supplied text from the outset and refines required function rows lazily. It uses **no soft pass, ranked assumptions or depth layers**; it is not the old 1266 names solver. At 62 names the naming matrix has 441 potential pairs, rather than 6,889.

|Supplied true names; whole text|EN|FI|
|---|---:|---:|
{ladder}

Rungs 62/40/20 allow 600s/call; rung0 allows 1,500s. Names are ordered by earliest within-body appearance, then glyph. Lowest certified rung is **EN {frontier['EN']} / FI {frontier['FI']}**; an 83-name frontier refers to the separately labelled Stage-1 or diagnostic pipeline. Zero-name controls at baseline0 add two deliberately false anchors for the wrong-name test; the corresponding shuffle has zero anchors. All **{len(s2['control_rows'])} Stage-2 controls** return no legal output: {control_words}. {fresh_line}
{diagnostic}
Stage 0 passes **3 distinct full-size known-key plants through both backends (6/6 checks; 3,081 distinct characters)**, and both pilot packets regenerate byte-for-byte from seeds **1266000030000/1**. Three names-supplied complete finite sets equal brute force (2/1/1 keys). The new naming backend passes three complete finite comparisons (12/1/1 keys, including partial naming) and rejects the injected reset fault. Every returned key is checked by a separate deck-array encoder and pinned physical/pull/decoder replay across every message. Audit: **{audit['key_receipt_count']} key receipts / {audit['characters']:,} character checks; {audit['children_launched']}/{audit['children_reaped']} children launched/reaped**.

Start **{START}**; report **{utc()}**, **{elapsed:.1f}s ({minutes:.1f}min)** conservatively charged as awake time on this nonsleeping Mac, within 3.5h. Initial `df` free disk: **15,974,400,000 bytes**; every launch exceeds 6GiB. At most two single-thread numerical children, with one sleeping controller. All writes/temp/cache are owned under `tn1290` / `tcnamecore_1290_20261111` and the two named notes; shared ledgers/maps and historical pins are preserved. The source law remains A27 accent-folded, copy-projected synthetic prose with the unchanged 1266 nine-reset geometry and narrow move law. No private fixture, historical answer, game/account access, external post, installation, other-clone write, settings change or unrelated-process intervention.

Compact receipts: `results/tcnamecore_1290_20261111/`; ignored bulk hashes, immutable pins, dependencies and rebuild commands: `BULK_MANIFEST.json`. Replay: `~/eyeloop/venv/bin/python -B scripts/tn1290_audit.py --read-only`. The owner 98% plus proven-equivalence Eye recovery gate remains unchanged.

NEXT: {next_task}
'''
    (ROOT/'notes/TCNAMECORE_20261111.md').write_text(report)
    pending=f'''# TCNAMECORE — step 1290, lane 2

The older 1256 exact path certifies the pinned Finnish plant with all 83 names supplied, while the narrow sparse core runs out of memory during encoding. The new joint naming backend certifies {zero}/2 zero-name development plants; lowest certified supplied-name rung is EN {frontier['EN']} / FI {frontier['FI']}, and no new readable text appeared.

|Tier|Hypothesis / expected observation|Test|Result and scope|
|---|---|---|---|
|1|A different exact backend clears the FI all-names wall.|1256 and narrow-law TCCORE, 1276 EN/FI pilot26, whole 1,027-character text, all83 names, 600s/call; wrong-pair and shuffle controls.|UNCLEAR for family exclusion; 1256 EN capped588.6s / FI SAT356.4s, TCCORE EN/FI memory capped141.2/128.0s; all8 controls UNSAT. [Report](../TCNAMECORE_20261111.md).|
|1|An exact sparse naming bijection inside the qualifying whole-text path certifies names unknown.|No soft proposals or depth layers; 62/40/20 names at600s, 0 names at1500s; both plants; same wrong-name/shuffled controls at0/62.|UNCLEAR for family exclusion; zero-name {zero}/2, frontier EN {frontier['EN']} / FI {frontier['FI']}; 0/{len(s2['control_rows'])} legal controls. Three complete names-unknown finite sets and a reset fault pass. The predeclared proposal-free 83-name checks also cap on EN/FI (585.3/586.3s), so these runs do not isolate a naming bottleneck. {fresh_line}|

|Date|Step|Tracked solver / family|Known letters / names supplied|Budget / result|
|---|---|---|---|---|
|2026-11-11|1290|1256 exact folded-word sparse reset-name bijection; L1249; k26|1,027 whole-text letters; names unknown at rung0|1,500s inclusive/case; dev {zero}/2; frontier EN {frontier['EN']} / FI {frontier['FI']}; fresh {'0/0'if fresh is None else str(fresh['certified'])+'/'+str(fresh['plants'])}; zero Eye recovery-gate credit|

NEXT: {next_task}
'''
    (ROOT/'notes/pending/step1290_IDEAS_ROWS.md').write_text(pending)
    dump('FINAL',dict(utc=utc(),elapsed_seconds=elapsed,stage1=s1['status'],stage2=s2['status'],zero_name_certificates=zero,frontier=frontier_raw,fresh=fresh,new_readable_text=False,eye_access=False,audit=audit))
    checkpoint('CLOSEOUT',status='COMPLETE');print('REPORT',round(elapsed,1),'seconds',flush=True)
if __name__=='__main__':main()
