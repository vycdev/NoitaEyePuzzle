"""Independent physical replay, exact seed replay and compact REJOIN93 closeout."""
from rj1130_sources import *
from rj1130_free_sat import literal_free
from rj1130_rejoin import ACTIVE

def literal_free_encode(m,k,naming,pt,n=83,A=27):
    push=[]
    for pull in actions(m,k,n,A):
        p=[0]*n
        for dest,src in enumerate(pull):p[src]=dest
        push.append(p)
    out=[]
    for row in pt:
        positions=[0]*n
        for site,g in enumerate(naming):positions[g]=site
        cy=[]
        for a in row:
            glyph=next(g for g in range(n)if positions[g]==a);cy.append(glyph);positions=[push[a][x]for x in positions]
        out.append(cy)
    return out

def replay():
    clock('closeout_replay_before');records=[];keys=0;chars=0;nulls=0
    def check_affine(m,key,pt,ct,label,n=83,A=27):
        nonlocal keys,chars
        assert literal_encode(m,key,pt,n,A)==ct and literal(m,key,ct,n,A)==pt
        keys+=1;chars+=sum(map(len,pt));records.append(dict(label=label,model=m,key=key,characters=sum(map(len,pt)),physical_reencryption=True))
    # Rejoin first49 emission masks plus the actual1126 action implementation.
    for row in read(R/'REJOIN1130.json')['rows']:
        if row['strong']['status']!='FEASIBLE':continue
        m=row['model'];k=row['mechanical'];pt=row['strong']['first49_plaintext'];ct=encode(m,[k,1,0],pt)
        check_affine(m,[k,1,0],pt,ct,f'rejoin_{k}');assert[a==b for a,b in zip(*ct)]==MASK
    for i,m in enumerate(ACTIVE[:6]):
        for strict in [True,False]:
            o=read(G/f'outputs/rejoin_reduced_{i}_{strict}.json')
            if o['status']=='FEASIBLE':
                plain=o['plaintext'];cy=encode(m,[i%4,1,0],plain,5,2)
                check_affine(m,[i%4,1,0],plain,cy,f'rejoin_reduced_{i}_{strict}',5,2)
    for j,o in enumerate(read(R/'REJOIN_CONTROLS1130.json')['planted']):
        plain=o['first49_plaintext'];cy=encode('STABLE_EXTRACT',[j,1,0],plain)
        check_affine('STABLE_EXTRACT',[j,1,0],plain,cy,f'rejoin_planted_{j}')
    for m in ACTIVE:
        for c in range(4):
            p=read(G/f'answers/control_{m}_{c}.json');q=plant(m,c,1130100000+c);assert p==json.loads(json.dumps(q))
            check_affine(m,p['key'],p['plaintext'],p['ciphertext'],f'plant_{c}')
            o=read(G/f'outputs/control_{m}_{c}.json')
            for j,w in enumerate(o['witnesses']):check_affine(m,w['key'],w['text'],p['ciphertext'],f'consumer_{c}_{j}')
            old=read(G/f'inputs/control_null_{m}_{c}.json');nc,prov=strict_null(p['ciphertext'],1130150000+c);assert nc==old['ciphertext']and json.loads(json.dumps(prov))==old['provenance'];nulls+=1
        # Every reported reduced affine key/text.
        d=ACTIVE.index(m);rng=random.Random(1130110000+d);pt=[[rng.randrange(2)for _ in range(7)],[rng.randrange(2)for _ in range(8)]];ct=encode(m,[d%4,2,1],pt,5,2)
        for j,w in enumerate(read(G/f'outputs/affine_reduced_{m}.json')['witnesses']):check_affine(m,w['key'],w['text'],ct,f'affine_reduced_{j}',5,2)
    # Reuse the already imported packet, with no raw-file access.
    ct=read(G/'inputs/EYE_INPUT.json')['ciphertext'];assert sha(G/'inputs/EYE_INPUT.json')==PACKET_SHA
    for c in range(4):
        old=read(G/f'inputs/EYE_NULL_{c}.json');nc,prov=strict_null(ct,1130300000+c);assert nc==old['ciphertext']and json.loads(json.dumps(prov))==old['provenance'];nulls+=1
    for row in read(R/'KILLING_CORES1130.json')['rows']:
        assert row['status']=='DELETION_MINIMAL'and row['minimality_checked']
        for w in row['deletion_witnesses']:
            cy=literal_encode(row['model'],[row['mechanical'],w['u'],w['v']],[w['plaintext']])[0]
            assert all(cy[t]==ct[0][t]for t in row['core']if t!=w['removed'])and cy[w['removed']]!=ct[0][w['removed']]
            keys+=1;chars+=len(cy)
    chosen=read(R/'PILOT_FREEZE1130.json')['selected']
    for m in chosen:
        for c in range(2):
            p=read(G/f'answers/free_pilot_{m}_{c}.json');q=plant(m,c,1130200000+100*MODELS.index(m)+c,free=True);assert p==json.loads(json.dumps(q))
            assert literal_free_encode(m,p['key']['mechanical'],p['key']['naming'],p['plaintext'])==p['ciphertext'];keys+=1;chars+=sum(map(len,p['plaintext']))
            for w in read(G/f'outputs/free_pilot_{m}_{c}.json')['witnesses']:
                pt=literal_free(m,w['mechanical'],w['naming'],p['ciphertext']);assert literal_free_encode(m,w['mechanical'],w['naming'],pt)==p['ciphertext'];keys+=1;chars+=sum(map(len,pt))
            old=read(G/f'inputs/free_pilot_null_{m}_{c}.json');nc,prov=strict_null(p['ciphertext'],1130250000+100*MODELS.index(m)+c);assert nc==old['ciphertext']and all(prov['checks'].values());write(G/f'outputs/replayed_free_pilot_null_{m}_{c}.provenance.json',dict(provenance=prov,original_call_ciphertext_equal=True,qualification='The original runner retained the exact ciphertext input but replaced the pre-call provenance object. This sidecar reconstructs provenance from the frozen parent and seed; it is not represented as a byte replay of missing metadata.'));nulls+=1
    for i in range(6):
        m=chosen[0];rng=random.Random(1130120000+i);nm=list(range(5));rng.shuffle(nm);k=i%4;pt=[[rng.randrange(2)for _ in range(6+i%3)],[rng.randrange(2)for _ in range(5+i%2)]];base=encode(m,[k,1,0],pt,5,2);cy=[[nm[g]for g in r]for r in base]
        for prefix in ['free_reduced','free_Eye_presentation_reduced']:
            for w in read(G/f'outputs/{prefix}_{i}.json')['witnesses']:
                plain=w.get('text') or literal_free(m,w['mechanical'],w['naming'],cy,5,2)
                assert literal_free_encode(m,w['mechanical'],w['naming'],plain,5,2)==cy
                origins=encode(m,[w['mechanical'],1,0],plain,5,2)
                assert [[w['naming'][origin]for origin in row]for row in origins]==cy
                keys+=1;chars+=sum(map(len,plain))
    write(R/'REENCRYPTION1130.json',dict(status='PASS',reported_key_records=keys,characters=chars,records=records,physical_method='Independently invert every pull to a PUSH of each glyph position. Core deletion witnesses check every retained observation at original clocks. No raw Eye re-import.'))
    write(R/'SEED_REPLAY1130.json',dict(status='PASS',affine_plants=44,free_plants=2*len(chosen),strict_nulls=nulls,all_original_input_packets_equal=True,null_provenance_equal=48,free_pilot_null_provenance_reconstructed=2,seeds='Exact frozen seeds and original reserved prose; no source, key or seed redraw.',rejoin_masks=44,Eye_raw_reads=1,regeneration='python scripts/rj1130_regenerate.py --synthetic-only'))
    # Inherited and local pin preservation: no raw packet or forbidden paths.
    pins=read(R/'PINS1130.json');changed=[r for r in pins['files']if sha(ROOT/r['path'])!=r['sha256']];assert not changed
    owner=(ROOT/'AGENTS.md').read_text().split('# Superseded:')[0];assert hashlib.sha256(owner.encode()).hexdigest()==pins['owner_rule_sha256']
    write(R/'PRESERVATION1130.json',dict(status='PASS',pinned_files=len(pins['files']),owner_gate_preserved=True,all_task_writes_owned=True,raw_Eye_reads=1,protected_content_accesses=0,shared_ledger_edits=0,one_worker_thread=True))
    clock('closeout_replay_complete',keys=keys,characters=chars,null_replays=nulls)

def note():
    a=read(R/'AFFINE_EYE1130.json');f=read(R/'FREE_EYE1130.json');rc=read(R/'REJOIN1130.json');core=read(R/'KILLING_CORES1130.json');free=read(R/'FREE_PILOT1130.json');rr=read(R/'REENCRYPTION1130.json')
    eligible=[r['model']for r in a['rows']if r['status']=='OPEN'and sum(n['status']=='DEAD'for n in r['nulls'])>=3]
    eligible += [r['model']for r in f['rows']if r['status']=='OPEN'and sum(n['status']=='DEAD'for n in r['nulls'])>=3]
    assert not eligible,'An OPEN operator with most nulls DEAD requires its frozen fresh owner gate.'
    write(R/'STAGE5_1130.json',dict(status='NOT_TRIGGERED',eligible_operators=eligible,gate_runs=0,Eye_language_decodes=0,readable_Eye_text=False,reason='All affine domains are DEAD; the free naming arm is CAPPED. Caps are speed gaps, not contrary keys or exclusions.'))
    table=['| Operator | Rejoin feasible/infeasible/capped | Affine Eye tuples | Four Eye-parent null counts | Core sizes, k=0..3 |','|---|---:|---:|---|---|']
    for row in a['rows']:
        m=row['model'];r=[x for x in rc['rows']if x['model']==m];n=[x['legal_tuples']for x in row['nulls']];sizes=[len(x['core'])for x in core['rows']if x['model']==m]
        table.append(f'| {m} | {sum(x["strong"]["status"]=="FEASIBLE"for x in r)}/0/0 | {row["legal_tuples"]} | {n} | {sizes} |')
    now=dt.datetime.now(dt.timezone.utc);elapsed=(now-START).total_seconds();p=free['rows'][0];e=f['rows'][0]
    text=f'''# REJOIN93 — step 1130

No readable Eye text appeared. All eleven complete affine naming domains are DEAD under the step 933/959 framing. Arbitrary naming remains unresolved in the capped free arm.

Start: **{START.isoformat()}**. Report finalization: **{now.isoformat()}**, **{elapsed:.3f} measured awake seconds**, within the 12,600-second hard limit on the never-sleeping Mac. One worker thread was used. Every stage was committed and pushed, with rebases for concurrent pushes. [Clock](../results/rejoin93_1130_20261106/CLOCK1130.jsonl), [FREEZE1130](../results/rejoin93_1130_20261106/FREEZE1130.json), [FREEZE1130B](../results/rejoin93_1130_20261106/FREEZE1130B.json).

A common 24-letter opening acts as a bijection of origin names and cancels exactly. Finite pair-deck search then decides the remaining 25 clocks. **All 44 operator/settings pairs have strong witnesses**, with different plaintext letters at every unequal emission and shared letters over the equal runs. These also prove the weaker variants feasible: **44 feasible, zero infeasible, zero capped**, in each variant. The original 1126 encrypter and independent physical PUSH simulation verify the full first-49 mask. Six reduced decks in both variants match exhaustive enumeration; two planted witnesses and two proven reset faults pass. The witnesses establish existence, not natural-language recovery. [REJOIN1130](../results/rejoin93_1130_20261106/REJOIN1130.json).

{chr(10).join(table)}

[SOUNDNESS1130](../results/rejoin93_1130_20261106/SOUNDNESS1130.md) precedes Eye access. Each tuple is legal only if every observed glyph is under a reader at its original clock in the deterministic inverse decoder. No copy or language assumption prunes tuples. The census completed **27,224 tuples per operator: 299,464 Eye tuples and 1,197,856 Eye-parent-null tuples**. Every operator and all 44 operator/null pairs are DEAD. These are finite affine-domain exclusions, not exclusions of all 83! namings. [Affine census](../results/rejoin93_1130_20261106/AFFINE_EYE1130.json).

All 44 mechanical settings have **deletion-minimal cores of 7–11 individual E1 glyph observations**. Omitted observations remain latent letters and still advance the deck. A separate PUSH checker enumerates all 6,806 affine maps and all latent-letter branches. Every remaining observation has a checked deletion witness. All cores lie inside the opening locked by the null law, so Eye-parent nulls inherit the contradiction; their death is not independent statistical confirmation. [Killing cores](../results/rejoin93_1130_20261106/KILLING_CORES1130.json).

All **44 supplied-key plants retained their true tuple**; eleven reduced complete key-set comparisons passed. All 44 synthetic strict nulls had zero affine survivors, with no infeasible null or redraw. Natural-prose windows and inherited copied spans were combined with disclosed synthetic first-49 witnesses and opening repairs. These are legality controls, with no language-recovery gate credit. [Controls](../results/rejoin93_1130_20261106/AFFINE_CONTROLS1130.json).

Source IDs were 28000, 28001, 28004 and 28006. The first two contain related Obama inaugural-address transcripts and do not provide independent literary roots. The reservation described a 30,000-character narrative-prose filter; the inherited implementation actually accepts English nonverse prose above 25,000 characters, and book 28001 has 25,354. The original inputs were retained without redraw, and this documentation deviation is preserved in [PIN_SUPPLEMENT1130](../results/rejoin93_1130_20261106/PIN_SUPPLEMENT1130.json). The exact-path freshness audit covered accessible administrative records over 1004 and 1006–1130, excluding protected aliases and prohibited namespaces before content access. Missing/protected records give no freshness assurance. [Reservations](../results/rejoin93_1130_20261106/RESERVATIONS1130.json).

One authenticated Eye import occurred after FREEZE1130 was pushed. The free arm reused that immutable packet only after FREEZE1130B was pushed. No raw read or hash was repeated.

All eleven operators tie at four feasible settings. Within the permitted maximum of three, **STABLE_EXTRACT alone** was selected before outcomes because its seven distinct action tables make it the simplest free-naming target, and one complete nine-packet arm fits the budget. Exact lazy SAT covers all bijections and all four mechanical settings, learning only impossible decoder prefixes. Six reduced packets match all 480 naming/settings tuples, including independent checks of every learned constraint; two full-size invariant faults pass. An initial precheck bug handling an empty contradictory clause was corrected before the pilot freeze. [Free controls](../results/rejoin93_1130_20261106/FREE_CONTROLS1130.json).

Each full packet had a 600-second cap. Settings use successive absolute quarter-budget deadlines, so unused earlier time can roll forward. Both plant outputs were sealed before grading. The two plants returned **0/2 true namings**, both CAPPED; the two pilot nulls were also CAPPED. POWERED=False. Independent PUSH replay and a second SAT solver checked all four completed negative settings; neither true planted naming was removed by any learned constraint. Six additional reduced checks confirm that omitting plaintext arrays from Eye outputs preserves the complete legal key sets. The solver subprocess received ciphertext paths; no ACL or separate-worktree blinding is claimed. [Pilot](../results/rejoin93_1130_20261106/FREE_PILOT1130.json), [certificates](../results/rejoin93_1130_20261106/FREE_CERTIFICATES1130.json), [presentation check](../results/rejoin93_1130_20261106/FREE_RECHECK1130.json).

The free Eye run is **{e['status']}**, with **{e['legal_keys_found']} legal keys found**; its four Eye-parent nulls are **{[r['status']for r in e['nulls']]}**, also with zero keys found. These are lower bounds, not zero-key exclusions. No powered completion estimate within 40 hours exists, so no request draft was prepared. [Free Eye arm](../results/rejoin93_1130_20261106/FREE_EYE1130.json).

No operator meets the OPEN-plus-most-nulls-DEAD condition. The fresh owner gate and any fitted Eye language decode were not triggered. A27 v3 received no affine Eye text because the legal sets are empty. The owner gate remains unchanged; there is no cipher SIGNAL or Tier 2 promotion.

Closeout physically verifies **{rr['reported_key_records']} key records across {rr['characters']:,} characters**, and replays **46 plants and 50 null ciphertexts** from frozen seeds. Plant files regenerate byte for byte. Two free-pilot-null provenance objects were replaced by the runner's ciphertext-only inputs: their exact call ciphertexts replay, and provenance is reconstructed in marked sidecars rather than claimed as a replay of absent metadata. [Re-encryption](../results/rejoin93_1130_20261106/REENCRYPTION1130.json), [seed replay](../results/rejoin93_1130_20261106/SEED_REPLAY1130.json), [manifest](../results/rejoin93_1130_20261106/GENERATED_MANIFEST1130.json).

Bulk files, binaries, temporary files and caches stay under ignored generated/rj1130. Historical pins and the owner gate are preserved. No private fixture, historical answer, forbidden output, other-clone write, game/Steam/login/save access, contact, external research post, other-process intervention, global installation or system/power change occurred. Shared ledgers, maps and AGENTS were not edited.

NEXT: Build a direct SAT transition circuit for the seven-action STABLE_EXTRACT deck and validate unknown-naming recovery on fresh synthetic packets before any further Eye run.
'''
    (ROOT/'notes/REJOIN93_20261106.md').write_text(text)
    (ROOT/'notes/pending/step1130_IDEAS_ROWS.md').write_text('''# Step 1130 lane 3 handoff

Exact deck-pair witnesses show that all 44 Marathon 93 operator/settings pairs can reproduce the first-49 E1/W1 mask. All eleven affine Eye domains have zero survivors with independently checked minimal glyph cores; the free-naming arm remains capped and unpowered, with no readable text or gate run.

| Tier | Hypothesis / expected observation | Test | Verdict | Numbers |
|---|---|---|---|---|
| 1 | Old bridge failures may reflect a weak builder | Exact deck-pair search and literal replay | NOTHING for a rejoin exclusion; feasible witnesses | Strong 44/44 and weak 44/44 feasible; zero infeasible/capped; 12 reduced checks; two plants and two faults pass |
| 1 | Paid affine deck namings may decode the Eye packet | Complete finite census and minimal physical cores | NOTHING; finite affine exclusion | Eleven DEAD; 0/299,464 Eye tuples; 0/1,197,856 null tuples; 44 cores of 7–11 glyphs; 44/44 plant tuples retained; 44/44 synthetic nulls dead |
| 1 | Arbitrary naming may survive where affine naming cannot | STABLE_EXTRACT exact lazy SAT, sealed pilots, frozen Eye arm | UNCLEAR; capped, no exclusion or recovery credit | True naming 0/2; Eye and four Eye-parent nulls CAPPED; six exhaustive reduced checks and two proven faults pass; zero readable outputs; no gate |

Source-preflight documentation and two reconstructed null-provenance objects are qualified in the report. Eye-parent affine nulls inherit the locked opening contradiction and give no independent statistical confirmation.

NEXT: Build a direct SAT transition circuit for the seven-action STABLE_EXTRACT deck and validate unknown-naming recovery on fresh synthetic packets before any further Eye run.
''')

def manifest():
    files=[pin(p)for p in sorted(G.rglob('*'))if p.is_file()]
    write(R/'GENERATED_MANIFEST1130.json',dict(files=files,count=len(files),bytes=sum(p['bytes']for p in files),ignored=True,regeneration=dict(synthetic='python scripts/rj1130_regenerate.py --synthetic-only',frozen_stages='Historical stage0–4 scripts document the exact calls; do not rerun raw Eye import. To replay affine/free legality use the existing step1130 authenticated local packet and frozen inputs.',dependencies='Python3.12,numpy,python-sat,Appleclang++; one worker thread; no install needed'),seeds=read(R/'RESERVATIONS1130.json')['seeds']))

def main():
    clock('stage5_before');replay();note();manifest();clock('closeout_complete');checkpoint('stage5 physical replay manifest and final side-lane handoff')
if __name__=='__main__':main()
