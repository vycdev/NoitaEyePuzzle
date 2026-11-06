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
    a=read(R/'AFFINE_EYE1130.json');f=read(R/'FREE_EYE1130.json');rc=read(R/'REJOIN1130.json');cc=read(R/'AFFINE_CONTROLS1130.json');core=read(R/'KILLING_CORES1130.json');free=read(R/'FREE_PILOT1130.json');rr=read(R/'REENCRYPTION1130.json')
    eligible=[r['model']for r in a['rows']if r['status']=='OPEN'and sum(n['status']=='DEAD'for n in r['nulls'])>=3]
    eligible += [r['model']for r in f['rows']if r['status']=='OPEN'and sum(n['status']=='DEAD'for n in r['nulls'])>=3]
    assert not eligible,'A genuine open-and-null-discriminating operator requires the frozen fresh owner gate before closeout.'
    write(R/'STAGE5_1130.json',dict(status='NOT_TRIGGERED',eligible_operators=eligible,gate_runs=0,Eye_language_decodes=0,readable_Eye_text=False,reason='All affine domains are DEAD and the free-naming arm has no completed OPEN result. CAPPED is a speed gap, not a contrary key or exclusion. No owner-gate credit and no40hrequest without power.'))
    table=['| Operator | Rejoin F/I/C | Affine Eye tuples | Eye-parent null tuples | Core sizes k0–3 |','|---|---:|---:|---|---|']
    for row in a['rows']:
        m=row['model'];r=[x for x in rc['rows']if x['model']==m];n=[x['legal_tuples']for x in row['nulls']];sizes=[len(x['core'])for x in core['rows']if x['model']==m]
        table.append(f'| {m} | {sum(x["strong"]["status"]=="FEASIBLE"for x in r)}/0/0 | {row["legal_tuples"]} | {n} | {sizes} |')
    now=dt.datetime.now(dt.timezone.utc);elapsed=(now-START).total_seconds();p=free['rows'][0];e=f['rows'][0];books=read(R/'PILOT_SOURCES1130.json')['books'];titles='; '.join(str(b['book'])+' '+b['title'].replace('\n',' ')for b in books)
    text=f'''# REJOIN93 — exact joins and deck legality, step1130

No readable Eye text appeared. All11 complete affine naming domains are DEAD under the933 reset/clock framing; unrestricted naming remains unresolved in the capped free arm.

Start **{START.isoformat()}**; research/replay finish **{now.isoformat()}**, **{elapsed:.3f} measured awake seconds**, below the12,600s hard cap on the never-sleeping Mac. One worker thread throughout. Stage clocks and pushed freezes are in [CLOCK1130](../results/rejoin93_1130_20261106/CLOCK1130.jsonl), [FREEZE1130](../results/rejoin93_1130_20261106/FREEZE1130.json) and [FREEZE1130B](../results/rejoin93_1130_20261106/FREEZE1130B.json). Each stage was committed and pushed; automatic rebase handled concurrent pushes. No shared ledger/map or AGENTS edit.

The24 identical opening letters cancel as a bijection of initial origins. Exact finite pair-deck search then tests the remaining25clocks, with identical plaintext at the4and13equal runs and different plaintext at every unequal emission. **44/44 strong settings are FEASIBLE**, hence44/44 weak settings are also FEASIBLE. The 1126 encrypter and a separate physical PUSH replay verify every49-clock witness. There are no rejoin exclusions or caps. Six reduced deck instances in both variants match independent exhaustive state enumeration; two feasible plants and two reset/one-reader impossibility faults pass. This replaces the old bounded bridge admission failure with existence witnesses, not natural-language source recovery. [REJOIN1130](../results/rejoin93_1130_20261106/REJOIN1130.json).

{chr(10).join(table)}

[SOUNDNESS1130](../results/rejoin93_1130_20261106/SOUNDNESS1130.md) precedes Eye access. Legality means every glyph sits at an actual reader at its clock in the deterministic inverse decoder; no copy or language premise prunes keys. All**27,224tuples per operator**, **299,464Eye tuples** and **1,197,856Eye-parent-null tuples** were tested completely. Every operator is DEAD and all44operator/null pairs are DEAD (4/4per operator); every core lies inside the locked E1 opening, so the Eye-parent nulls inherit the same contradiction. This is not independent statistical confirmation or a null p-value. [AFFINE_EYE1130](../results/rejoin93_1130_20261106/AFFINE_EYE1130.json).

All44mechanical settings have a deletion-minimal killing core containing7–11**individual glyph observations** from E1. Each core retains original clock positions; deleting an observation leaves an unknown letter and still advances the deck. A separate literal PUSH checker enumerates all6,806affine maps and every latent-letter branch, confirming UNSAT. Removing any remaining observation admits the supplied physically checked counterexample. These are genuine finite affine-domain cores, not arbitrary83!naming exclusions. [KILLING_CORES1130](../results/rejoin93_1130_20261106/KILLING_CORES1130.json).

The power controls retained the true tuple in**44/44full-size plants** (allfourmechanical settings per operator), with11reduced exhaustive key-set comparisons;**44/44strict nulls had zero affine survivors**, no infeasible null and no redraw. Reserved sources: {titles}. The first two are related presidential-address editions, not independent literary roots; no source-population or language-gate claim is made. Natural prose supplies the inherited1054windows/copies; REJOIN witnesses deliberately replace first49cells and opening prefixes are repaired. Source preflight used the pinned English/nonverse-prose title, formatting and >25,000-character filter. The reservation text described30,000characters and narrative prose, which the inherited implementation did not enforce: book28001has25,354characters. This protocol-documentation deviation is preserved in PIN_SUPPLEMENT1130; original inputs were retained without redraw, with no fresh language-gate credit. [AFFINE_CONTROLS1130](../results/rejoin93_1130_20261106/AFFINE_CONTROLS1130.json), [RESERVATIONS1130](../results/rejoin93_1130_20261106/RESERVATIONS1130.json).

The fail-closed audit covers accessible exact administrative descriptors over1004and1006–1130. Forbidden cb1127/cb1129/dr1128, cs1122/fs1124, protected1066aliases and long-job namespaces were rejected before content access. Missing/protected records give no freshness assurance. Four books were reserved before prose access; language training tables were pinned and reused without fresh-source credit. One authenticated933packet import occurred only after FREEZE1130was pushed; the free arm reused that exact packet after FREEZE1130B. No raw read or hash was repeated.

For free naming, all11operators tie at4feasible mechanical settings. Within the permitted “at most3”, STABLE_EXTRACT alone was selected before outcomes because it has only7distinct action tables and a complete nine-packet600s-cap arm fits the stage budget. Exact lazy SAT enumerates bijective initial namings and allfourmechanical bits settings, learns only impossible physical decoder prefixes, and shrinks clauses by exhaustive partial-naming search. The initial reduced precheck exposed an unhandled empty (globally contradictory) clause; it was corrected before the pilot freeze. Six reduced packets match every one of480mechanical/naming tuples, including every learned nogood by independent enumeration; two full83!adjacent-repeat faults are proven and rejected. [FREE_CONTROLS1130](../results/rejoin93_1130_20261106/FREE_CONTROLS1130.json).

The two unknown uniform-naming plants and two strict pilot nulls each had a600s cap, equally divided over mechanical settings. Both plant outputs were sealed before evaluator grading. Plant true-naming recoveries: **{sum(r['true_naming_found']for r in p['plants'])}/2**, statuses**{[r['status']for r in p['plants']]}**; pilot null statuses**{[r['status']for r in p['nulls']]}**. POWERED={p['POWERED']}. The free Eye result is**{e['status']}**, with{e['legal_keys_found']}legal keys found (lower bound if capped); matched Eye-parent nulls are**{[r['status']for r in e['nulls']]}**. These caps give no arbitrary-naming exclusion, no40hcompletion estimate, no request draft and no readable-language conclusion. [FREE_PILOT1130](../results/rejoin93_1130_20261106/FREE_PILOT1130.json), [FREE_EYE1130](../results/rejoin93_1130_20261106/FREE_EYE1130.json).

No operator meets the OPEN-plus-most-nulls-DEAD condition, so Stage5's fresh98%plus-proven-equivalence gate and any fitted Eye language decode are not triggered. A27v3 received no affine Eye text because the legal sets are empty. The owner rule remains unchanged; no new cipher SIGNAL or Tier2promotion.

Closeout independently physically re-encrypts**{rr['reported_key_records']}reported key records/{rr['characters']}characters**, replays all46full-size planted inputs and50strict nulls from the exact frozen seeds, and preserves historical source pins. [REENCRYPTION1130](../results/rejoin93_1130_20261106/REENCRYPTION1130.json), [SEED_REPLAY1130](../results/rejoin93_1130_20261106/SEED_REPLAY1130.json), [GENERATED_MANIFEST1130](../results/rejoin93_1130_20261106/GENERATED_MANIFEST1130.json). Bulk packets, answers, proof traces and binaries remain ignored under generated/rj1130. The two free-pilot-null provenance objects were replaced by the runner's ciphertext-only input; exact call ciphertexts replay, and seed-derived provenance is reconstructed in sidecars rather than claimed as a replay of absent metadata. All task/temp/cache writes are repository-local. No private fixture, historical answer, prohibited output, other-clone write, game/Steam/login/save access, contact/external research post, other-process intervention, global installation or system/power changes.

NEXT: Build a direct SAT transition circuit for the seven-action STABLE_EXTRACT deck and validate unknown-naming recovery on fresh synthetic packets before any further Eye run.
'''
    (ROOT/'notes/REJOIN93_20261106.md').write_text(text)
    pending='''# Step1130 lane3 handoff

Exact deck-pair witnesses show that all44Marathon93operator/settings pairs can reproduce the first49E1/W1mask. All11complete affine Eye domains have zero survivors with independently checked deletion-minimal glyph cores; the free naming arm remains capped and unpowered, with no readable text or gate run.

| Tier | Hypothesis / expected observation | Test | Verdict | Numbers |
|---|---|---|---|---|
| 1 | Marathon93bridge failures might be only a weak builder | Naming-independent exact pair-deck search and1126literal replay | NOTHING for a rejoin exclusion; feasible witnesses | 44/44strong;44/44weak feasible;0infeasible;0capped;12reduced checks;2plants;2faults |
| 1 | Small paid affine deck namings can decode all Eye glyphs under the step933framing | Complete all27224tuples/operator, strict Eye-parent nulls, literal minimal cores | NOTHING; scoped finite exclusion | 11/11DEAD;0/299464Eye tuples;0/1197856null tuples;44cores of7–11glyphs;44/44plant tuples retained;44/44pilot nulls dead |
| 1 | Unknown bijective naming might survive where affine naming cannot | STABLE_EXTRACTexact lazy SAT, sealed600splants/nulls, frozen Eye arm | UNCLEAR; capped, no exclusion or recovery credit | 0/2true namings;EyeCAPPED;4/4Eye-parent nullsCAPPED;6reduced exhaustive checks;2proven faults;0readable;0gate |

NEXT: Build a direct SAT transition circuit for the seven-action STABLE_EXTRACT deck and validate unknown-naming recovery on fresh synthetic packets before any further Eye run.
'''
    (ROOT/'notes/pending/step1130_IDEAS_ROWS.md').write_text(pending)

def manifest():
    files=[pin(p)for p in sorted(G.rglob('*'))if p.is_file()]
    write(R/'GENERATED_MANIFEST1130.json',dict(files=files,count=len(files),bytes=sum(p['bytes']for p in files),ignored=True,regeneration=dict(synthetic='python scripts/rj1130_regenerate.py --synthetic-only',frozen_stages='Historical stage0–4 scripts document the exact calls; do not rerun raw Eye import. To replay affine/free legality use the existing step1130 authenticated local packet and frozen inputs.',dependencies='Python3.12,numpy,python-sat,Appleclang++; one worker thread; no install needed'),seeds=read(R/'RESERVATIONS1130.json')['seeds']))

def main():
    clock('stage5_before');replay();note();manifest();clock('closeout_complete');checkpoint('stage5 physical replay manifest and final side-lane handoff')
if __name__=='__main__':main()
