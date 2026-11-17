"""Close the completed PREFIX83 development pilot; no puzzle search is run."""
import sys
sys.dont_write_bytecode = True
import json
import re
from pathlib import Path
from p83_1371_run import ROOT, G, R, read, write, pin, clock, checkpoint

NEXT = 'Index the 83-card legal rows by forced support sites, verify exact toy text-set equality, and retest full-prefix completion on the same open development plants.'

def finish():
    clock('close_start')
    s0=read(R/'STAGE0.json');s1=read(R/'STAGE1.json');s2=read(R/'STAGE2.json')
    assert s2['status']=='NO_GO', 'A GO requires the conditional50% rung before this negative close.'
    rows=s2['rows'];plants=[r for r in rows if r['plant']!='null75'];nulls=[r for r in rows if r['plant']=='null75']
    assert len(plants)==4 and len(nulls)==1 and all(not r['accepted'] for r in nulls)
    assert not any(r['accepted'] and r.get('accuracy',0)>=.98 for r in plants)
    assert all(not r['certified'] and not r['accepted'] for r in plants), 'Describe any certified below98% output explicitly before closing.'
    checkpoint('STAGE3',status='SKIPPED_RULE',reason='No accepted98% development plant inStage1 orStage2; no50% packets, fresh gate, handoff or long-job request.')
    en=[r['unknown_correct'] for r in plants if r['plant']=='en75'];fi=[r['unknown_correct'] for r in plants if r['plant']=='fi75']
    names=[r['naming_consistency_depth'] for r in plants]
    fullblank=' / '.join(str(r['distinct_texts']) for r in s1['rows'])
    start=read(R/'START.json')
    disk=read(R/'START_DISK_RECEIPT.json') if (R/'START_DISK_RECEIPT.json').exists() else start
    free=disk['free_bytes']/1024**3
    st1='\n'.join(f'|{r["plant"]}|{r["distinct_texts"]}|No|N/A|{r["deepest_emissions"]}|{r["deepest_fixed_rows"]} / {r["deepest_fixed_names"]}|' for r in s1['rows'])
    st2='\n'.join(f'|{r["tag"].replace("anneal_","")}|{str(r.get("unknown_correct","—"))}|{r["prefix_depth"]}|{r["naming_consistency_depth"]}|{r["suffix_mean"]:.6f}|{r["accepted"]}|' for r in rows)
    accepted=sum(r['accepted'] for r in plants)
    note=f'''# PREFIX83 — step 1371, November 17, 2026

**No accepted 98% plant, and no fully prefix-consistent 75% start.** Full-blank refill certifies no text; seeded annealing remains uncertified. Readable complete synthetic text appears only in the supplied-true-row controls. No Eye input or fresh case is read or fitted.

L1249: 83 cards, 27 letters including space, unknown moves/names, readers **r_j=3j**, reset per message; nine lengths total1,027. Prefix floors give **766 known /261 unknown**. Only the already-open DECK83 English/Finnish plants and shuffled-suffix null are used. The unchanged1360 rule requires a legal physical decode, exact all-nine re-encryption and conditional suffix4-gram mean≥−2.46; its29-card7/16 calibration does not validate83-card75% accuracy.

**Correctness passes.** The copied1367 refill uses128-bit domains and a shared sparse representation of exactly the same identity/3-cycle/two-swap catalogue;83-card readers use3j, other sizes retain floor(nj/a). Partial exports are observational. The exhaustive7-card toy finishes with identical **2-text sets**. True rows/blank names exhaust with the exact English text at29 and83 cards in **0.136/2.612s**; one-character wrong prefixes are UNSAT. Independent EN/FI known-key round trips recover **1,027/1,027** over all nine lengths. Native parser and all six original endpoint language scores replay exactly (tolerance1e−7).

**Stage1,600s nominal per call:**

|Case|Certified texts|Finished?|Best/worst accuracy|Explained emissions|Fixed rows /names|
|---|---:|---|---|---:|---:|
{st1}

Calls measure600.065/600.074/600.839s; stage{s1['seconds']:.1f}s. Decoder: accept only an exhausted singleton, or exactly one certified text passing1360. All three abstain. Zero certificates means accuracy is undefined. No uniqueness conclusion follows. Explained emissions sum exact leading physical replays across bodies from a propagated partial; unresolved cells are unknown, without a full-prefix extension certificate. Row0 is included in fixed rows.

**Stage2,1,440 native seconds each:**

|Endpoint|Unknown right /261|Physical prefix sum|Move contradiction|Suffix mean|Accepted|
|---|---:|---:|---:|---:|---|
{st2}

Every endpoint key is legal; all fail exact re-encryption and certification. Correctness counts are projections including forced givens, not recovered physical plaintext. Original1366 unknown counts: EN20/18,FI56/48; physical prefix sums67/64/73/82; round-robin move/name contradictions87/87/90/90. The new move contradictions remain **{min(names)}–{max(names)}**. The null is unaccepted, uncertified and unreadable by the frozen rule.

Because neither plant partial exceeded90 emissions, the specified three extra120s calls per plant ran: all certify0 texts; selected extra partials explain **EN18/FI24**, below Stage1's88/42. Their legal random completions preserve every singleton and explain18/24 initially; round-robin naming contradictions are EN87,FI86/90. Null starts from Stage1:91 physical emissions, contradiction87. The extra seeds are recorded, but unchanged distinct DFS ignores them: these are repeated timed searches, not independent random starts. All selection uses emissions then singleton count, never answer accuracy.

Stage2 takes{s2['seconds']:.1f}s; **{accepted}/4 accepted plants,0/1 accepted null; NO GO**. Stage3 is SKIPPED_RULE: no50% rung, fresh gate/handoff or long job. No family exclusion or owner-gate credit.

Start **{start['start_utc']}**; initial free disk {free:.2f} GiB; four-hour measured-awake cap, 6 GiB launch floor, at most two one-thread numerical workers. Solver, completion and final independent certification children are timed and reaped. Bulk/cache/temp files stay ignored under `generated/p83_1371`; hashes, clocks, plans, checkpoints and replay receipts are in `results/prefix83_1371_20261117`. Historical input/source pins are preserved; no prohibited external or system action occurs.

NEXT: {NEXT}
'''
    for old,new in (
        ('total1,027','total 1,027'),('/261','/ 261'),('unchanged1360','unchanged 1360'),
        ('suffix4-gram mean','suffix 4-gram mean '),('its29-card7/16','its 29-card 7/16'),
        ('validate83-card75%','validate 83-card 75%'),('copied1367','copied 1367'),
        ('uses128-bit','uses 128-bit'),(';83-card','; 83-card'),('use3j','use 3j'),
        ('exhaustive7-card','exhaustive 7-card'),('at29 and83','at 29 and 83'),
        ('tolerance1e','tolerance 1e'),('Stage1','Stage 1'),('Stage2','Stage 2'),('Stage3','Stage 3'),
        ('Stage 1,600s','Stage 1, 600s'),('Stage 2,1,440','Stage 2, 1,440'),
        ('Calls measure600','Calls measure 600'),('; stage1201','; stage 1201'),
        ('passing1360','passing 1360'),('Row0','Row 0'),('Original1366','Original 1366'),
        ('EN20/18,FI56/48','EN 20/18, FI 56/48'),('sums67/64/73/82','sums 67/64/73/82'),
        ('contradictions87/87/90/90','contradictions 87/87/90/90'),('exceeded90','exceeded 90'),
        ('extra120s','extra 120s'),('certify0','certify 0'),('EN18/FI24','EN 18 / FI 24'),
        ("Stage 1's88/42","Stage 1's 88/42"),('explain18/24','explain 18/24'),
        ('EN87,FI86/90','EN 87, FI 86/90'),('Stage 1:91','Stage 1: 91'),
        ('contradiction87','contradiction 87'),('Stage 2 takes','Stage 2 takes '),
        ('plants,0/1','plants, 0/1'),('no50%','no 50%')):
        note=note.replace(old,new)
    (ROOT/'notes/PREFIX83_20261117.md').write_text(note)
    ledger=ROOT/'notes/IDEAS.md';text=ledger.read_text()
    folded=[]
    for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
        raw=p.read_text();mark='<!-- FOLDED_'+p.stem+' -->'
        moved=re.sub(r'\]\(\.\./([^/()]+\.md)\)',r'](\1)',raw)
        if mark not in text:text+='\n\n'+mark+'\n'+moved.rstrip()+'\n'
        else:text=text.replace(mark+'\n'+raw.rstrip(),mark+'\n'+moved.rstrip())
        refs=list(dict.fromkeys(re.findall(r'notes/[A-Za-z0-9_./-]+\.md',raw)))
        refs+=['notes/'+x for x in re.findall(r'\]\(\.\./([^/()]+\.md)\)',raw)]
        refs=[x for x in refs if x!='notes/IDEAS.md' and (ROOT/x).is_file()]
        prose=next((line.strip() for line in raw.splitlines() if line.strip() and not line.startswith(('#','|','<!--','NEXT:'))),'Finished research rows folded into the shared ledger.')
        folded.append(dict(source=pin(p),note=refs[0] if refs else None,summary=prose[:450]))
    for marker in ('DAILY_PREFIX83_1371','PREFIX83_1371'):
        text=re.sub(r'<!-- BEGIN_'+marker+r' -->.*?<!-- END_'+marker+r' -->\s*','',text,flags=re.S)
    daily=f'''<!-- BEGIN_DAILY_PREFIX83_1371 -->
## Daily summary — November 17, 2026, step1371

We tested whether an exact card-filling method can prepare a useful starting key for synthetic messages with eighty-three cards.
The small exhaustive check and the controls with true moves supplied recovered the expected texts, so the enlarged implementation passed its required checks.
With three quarters of each message given, ten-minute full searches found no fully checked text in English, Finnish, or the shuffled control.
Four searches from partial starting keys matched {min(en+fi)} to {max(en+fi)} of the two hundred sixty-one hidden characters, and none produced an accepted decode.
The shuffled control stayed unreadable, and the next useful task is to index the legal card moves so that exact prefix constraints can be explored faster.
<!-- END_DAILY_PREFIX83_1371 -->
'''
    block=f'''<!-- BEGIN_PREFIX83_1371 -->
## Step1371 — PREFIX83

|Date /Tier1 /ID|Hypothesis and expected observation /test|Result and numerical scope|
|---|---|---|
|2026-11-17 /1371-CORRECT|Wider domains and sparse row enumeration preserve exact puzzle texts.|PASS: exhaustive7-card sets2=2;29/83 true-row oracles exact with wrong-prefix rejection; EN/FI all-nine roundtrip1027/1027. [Report](PREFIX83_20261117.md).|
|2026-11-17 /1371-REFILL|Known75% prefixes alone certify a complete83-card text or give a deep consistent partial.|NOTHING within cap: EN/FI/null certified0/0/0, no exhaustion, accuracy N/A; deepest emissions88/42/88;600s each. No uniqueness or family-exclusion claim.|
|2026-11-17 /1371-SEED|Exact-refill partials give unchanged1298 a useful prefix-consistent75% start.|NOTHING: selected extra partials18/24 emissions, all six120s extra calls0certificates; EN unknown{en},FI{fi} of261;{accepted}/4 accepted or98% plants;null0/1 accepted/unreadable;1440s each. Original18–56unknown and87–90move contradictions remain the comparison;new contradictions{min(names)}–{max(names)}.|
|2026-11-17 /1371-RUNG|A passing75% arm transfers to50% and justifies a sealed fresh handoff.|SKIPPED_RULE: no accepted98% plant; no50% or fresh case generated/opened, no handoff or long job, no Eye/gate credit.|

|Date|Step|Solver|Version|Known fraction|Dev result|Budget per call|
|---|---|---|---|---|---|---|
|2026-11-17|1371|exact1367 refill plus unchanged1298/frozen1360 accept rule|names unknown, 83 cards|75%,766/1027|fullblank EN/FI/null0/0/0certificates; seeded EN{en},FI{fi}/261unknown;0/4accepted;nullclean|600s refill;3×120s fallback/plant;1440s annealer|

NEXT: {NEXT}
<!-- END_PREFIX83_1371 -->
'''
    ledger.write_text(daily+'\n'+block+'\n'+text)
    # Existing calibration node is updated rather than creating another broad route.
    mp=ROOT/'data/research-map.json';data=read(mp);node=next(n for n in data['nodes'] if n['id']=='tc-k0-unpowered-1234')
    evidence='notes/PREFIX83_20261117.md'
    if not any(e['path']==evidence for e in node['evidence']):
        node['evidence'].append(dict(path=evidence,label='PREFIX83 1371: exact83-card refill and seeded-start pilot'))
        node['observed']+=f' Step1371 PREFIX83: names/movesunknown83cards,readers3j,766/1027known; toy2=2 texts and29/83 true-row oracles/EN+FI roundtrips PASS. Fullblank600s EN/FI/null0/0/0certified texts,all capped,deepest physical partials88/42/88. Six extra120s calls0certificates; selected extra starts18/24emissions. Unchanged1440s anneals EN{en},FI{fi} of261unknown,0/4certified/accepted;null0/1accepted/unreadable;move contradictions{min(names)}–{max(names)} versus original87–90. NO GO;50%/fresh skipped by rule;open development only,no Eye or recovery-gate credit.'
    node['next']=NEXT
    for x in folded:
        if x['note'] and not any(e['path']==x['note'] for e in node['evidence']):
            node['evidence'].append(dict(path=x['note'],label=Path(x['source']['path']).stem+': folded lane ledger'))
            node['observed']+=' Shared pending record folded: '+x['summary']
    mp.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
    rp=ROOT/'README.md';text=rp.read_text()
    intro=f'**The 83-card exact refill found no certified text at 75% known, and search from its partial keys accepted 0/4 plants.** [PREFIX83](notes/PREFIX83_20261117.md) passed the required exact checks, then capped English/Finnish/null full-blank calls at 600s with 0/0/0 certified texts. Deepest partials explained 88/42/88 emissions; the prescribed extra calls supplied plant starts explaining 18/24. Five 1440s anneals matched EN{en}, FI{fi} of 261 hidden characters, with a clean null and no physical certificates. The 50% and fresh stages were skipped by the GO rule. Only controls with true rows supplied recovered readable complete text; no Eye input or owner-gate credit.'
    text=re.sub(r'(# Noita Eye Messages\n\n).*?(?=\n\n\[Ledger\])',lambda m:m.group(1)+intro,text,count=1,flags=re.S)
    text=text.replace('[Receipts](results/deck83_1366_20261117/)','[Receipts](results/prefix83_1371_20261117/)')
    text=re.sub(r'^\|2026-11-17 /1371\|.*\n','',text,flags=re.M)
    sep='|---|---|---|---|---|'
    text=text.replace(sep,sep+f'\n|2026-11-17 /1371|exact refill + unchanged1298; names unknown,83cards|75%,766/1027|0/4accepted;EN{en},FI{fi}/261;nullclean|600s refill;1440s annealer|',1)
    for x in folded:
        label=Path(x['source']['path']).stem.replace('_IDEAS_ROWS','')
        if x['note']:text=text.replace(f'[{label}](notes/IDEAS.md)',f'[{label}]({x["note"]})')
        if f'[{label}]' not in text:
            line=f'- [{label}]({x["note"] or "notes/IDEAS.md"}): {x["summary"]}\n'
            text=text.replace('\nNEXT:', '\n'+line+'\nNEXT:',1)
    text=re.sub(r'^NEXT:.*$', 'NEXT: '+NEXT,text,flags=re.M);rp.write_text(text)
    oldfolds=read(R/'FOLDED_PENDING.json')['rows'] if (R/'FOLDED_PENDING.json').exists() else []
    combined={x['source']['path']:x for x in oldfolds}
    combined.update({x['source']['path']:x for x in folded})
    write(R/'FOLDED_PENDING.json',dict(count=len(combined),rows=list(combined.values())))
    # Deletion follows durable ledger/map/README writes and is staged with them.
    for x in folded:(ROOT/x['source']['path']).unlink()
    write(R/'FINAL_DECISION.json',dict(status='NO_GO',accepted_plants=accepted,plant_calls=4,accepted_nulls=0,null_calls=1,unknown_correct=dict(en=en,fi=fi),fullblank_distinct=[r['distinct_texts'] for r in s1['rows']],enumerations_finished=[r['enumeration_finished'] for r in s1['rows']],stage3='SKIPPED_RULE',readable='Only supplied-true-row controls; no accepted unknown-key text',next=NEXT,report_words=len(note.split())))
    checkpoint('CLOSE_RECORDS',status='PASS',pending_folded=len(folded),report_words=len(note.split()))

if __name__=='__main__':finish()
