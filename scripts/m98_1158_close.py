"""Synthetic seed/provenance replay, compact report and owned artifact delivery."""
from m98_1158_models import *
def main():
    clock('stage5_start');import m98_1158_readability as lm
    lm.prepare();source_count=chars=held_keys=returned=0;scored=[];source_key_seeds=0
    res=read(R/'RESERVATIONS1158.json');bookpins={r['book']:r['normalized'] for r in read(R/'SOURCES1158.json')['books']}
    for bid,p in bookpins.items():assert pin(ROOT/p['path'])==p
    for p in sorted((G/'answers').glob('*.json')):
        z=read(p)
        if p.name.endswith('_heldkey.json'):
            n=p.name.split('_')[0];assert z['key']==key_draw(n,z['seed']);held_keys+=1;continue
        if not all(k in z for k in ('name','key','plaintext','ciphertext')):continue
        n=z['name'];pt=z['plaintext'];ct=z['ciphertext'];assert encode(n,z['key'],pt)==ct==independent_encode(n,z['key'],pt)
        for i,j,f in TREE:assert pt[i][:f]==pt[j][:f] and pt[i][f]!=pt[j][f]
        assert [a==b for a,b in zip(pt[0][:49],pt[1][:49])]==MASK
        for i,s,j,t,width in COPIES:assert pt[i][s:s+width]==pt[j][t:t+width]
        if z.get('grammar')=='G_NAT':
            rebuilt=[[None]*length for length in L]
            for w in z['windows']:
                text=(G/f'books/PG{w["book"]}.txt').read_text();chunk=[ABC.index(c) for c in text[w['offset']:w['offset']+w['length']]]
                rebuilt[w['body']][w['start']:w['start']+w['length']]=chunk
            assert rebuilt==pt
        if p.name.startswith('positive_'):
            assert z['key']==key_draw(n,z['seed']+z['trials']-1)
        input_path=G/'inputs'/p.name
        if not input_path.exists():input_path=G/'inputs'/(p.stem+'_source.json')
        if input_path.exists():
            spec=read(input_path)
            if spec.get('key') is not None:assert z['key']==spec['key'];source_key_seeds+=1
            elif 'seed' in z and 'trials' in z:assert z['key']==key_draw(n,z['seed']+z['trials']-1);source_key_seeds+=1
        source_count+=1;chars+=sum(map(len,pt));scored.append(dict(artifact=str(p.relative_to(ROOT)),A27_v3=lm.score(pt)))
    calls=[json.loads(s) for s in (R/'CHILDREN1158.jsonl').read_text().splitlines()];assert all(r['reaped'] and r['memory_cap_bytes']==6*1024**3 for r in calls)
    # Non-Eye returned selections are independently replayed again. Eye/random
    # selections were replayed inside Stage4and their seal is reused here.
    for c in calls:
        cmd=c['command']
        if len(cmd)<6 or not cmd[3].endswith('m98_1158_sourcesat.py'):continue
        ip,op=map(Path,cmd[-2:])
        if 'eye' in ip.name.lower() or not op.exists():continue
        spec=read(ip);out=read(op)
        if spec.get('mode')!='decode' or out.get('status')!='SAT':continue
        assert encode(spec['name'],out['key'],out['plaintext'])==spec['ciphertext']==independent_encode(spec['name'],out['key'],out['plaintext']);returned+=1
    nullreplays=[]
    for ip in sorted((G/'inputs').glob('*_nullbuild.json')):
        if 'eye' in ip.name.lower():continue
        original=G/'outputs'/ip.name.replace('_nullbuild.json','_nullbuild.json')
        if not original.exists():continue
        spec=read(ip);old=read(original)
        if old.get('status')!='PASS':continue
        dst=G/'outputs'/ip.name.replace('_nullbuild.json','_nullreplay.json');run=child('scripts/m98_1158_nulls.py',[ip,dst],180,ip.stem+'_replay')
        assert dst.exists() and read(dst)==old;nullreplays.append(dict(seed=spec['seed'],status='PASS'))
    epins=read(R/'EYE_STAGE_ARTIFACTS1158.json');emap={p['path']:p for p in epins['files'] if 'path' in p}
    random_replays=0
    for n in DESIGNS:
        for kind in ('iid','opening_conditioned'):
            for i in range(64):
                spec=dict(mode='decode',name=n,ciphertext=random_packet(1158250000+i,kind!='iid'));raw=(json.dumps(spec,indent=2,sort_keys=True)+'\n').encode()
                p=G/f'inputs/eye_{kind}{i}_{n}.json';assert hashlib.sha256(raw).hexdigest()==emap[str(p.relative_to(ROOT))]['sha256'];random_replays+=1
    write(R/'REPLAY1158.json',dict(status='PASS',source_packets=source_count,physical_source_characters=chars,uniform_held_key_seed_replays=held_keys,source_key_seed_or_held_key_checks=source_key_seeds,returned_non_Eye_key_replays=returned,random_seed_replays=random_replays,unique_random_strings=128,strict_synthetic_null_replays=nullreplays,Eye_parent_null_replays='Four inside Stage4; their receipt reused without reopening Eye files.',source_provenance='EveryG_NATpacket reconstructed exactly from its frozen book/windows. G_FREEpositive keys replay from seed and trial; all source packets independently reencrypt.',returned_Eye_keys='Every complete Stage4return was independently reencrypted before sealing; no originalEyeorEye-derivedfile is reopened here.',blindness='Single executor procedural input/output seals; no independent or OS-enforced evaluator blindness claimed.'))
    write(R/'RETURNED_TEXT_A27_REPORT1158.json',dict(rows=scored,report_only=True))
    # A clean-directory reproduction is intentionally synthetic only.
    manifest=[]
    for p in sorted(G.rglob('*')):
        if not p.is_file():continue
        rel=str(p.relative_to(ROOT))
        if 'eye' in p.name.lower():
            assert rel in emap,rel;manifest.append(emap[rel])
        else:manifest.append(pin(p))
    write(R/'GENERATED_MANIFEST1158.json',dict(files=manifest,total_bytes=sum(p['bytes'] for p in manifest),regeneration='python scripts/m98_1158_reproduce.py --destination generated/m98_1158/reproduction_NEW; stage scripts are archived commands, do not repeat the consumed Eye import.',dependencies='Python3.12,numpy,ortools,Appleclang++; all task-local caches; no packages installed.',source_urls=read(R/'SOURCES1158.json')['books']))
    kill=read(R/'KILL_TABLE1158.json');counts=read(R/'COUNTGATE1158.json');admission=read(R/'SOURCESAT1158.json');pilot=read(R/'PILOT1158.json');gate=read(R/'OWNER_GATE1158.json');eye=read(R/'EYE_VERDICTS1158.json')
    personas=read(R/'PERSONAS1158.json')['personas'];note=[]
    note.append('# Marathon98 — step1158, lane2\n')
    note.append(('Readable Eye text appeared; see READABLE_ALERT1158.json.' if eye['readable_outputs'] else 'No readable Eye text appeared.')+'\n')
    if eye['readable_outputs']:
        alert=read(R/'READABLE_ALERT1158.json');note.append('Exact returned text under '+alert['id']+', frozen commit '+alert['commit']+':\n\n```text\n'+'\n\n'.join(alert['plaintext'])+'\n```\n\nRule and legal key: READABLE_ALERT1158.json; full model/caps: FREEZE1158.json.\n')
    note.append(f'Start {START.isoformat()}; hard deadline {DEADLINE.isoformat()}. Every elapsed second was charged awake. Stages0–3used synthetic data only. Stage4used one pushed freeze and one original Eye import. Each solver child had a300–800second foreground budget as applicable, one thread, and an explicit6GiB RSSwatchdog. At most two numerical workers were active. No subagents were used.\n')
    note.append('The five professional perspectives were '+ '; '.join(p['name']+' ('+p['background']+')' for p in personas)+'. They are perspectives of one executor, with exact prior-title/stem searches recorded in PERSONAS1158.\n')
    note.append('There are16proposals,8new scoped encoder or representation axes. New means the exact local axis reviewed against Marathons90–97, IDEAS and the research map, not invention of the underlying mathematical primitive. The two retained models add independent phase slopes and independent projective poles to inherited public alignment/body charts. The other new axes concern norm/trace serialization, CRTchannels, permutation-index compression, Fibonacci integer coding, normalized entropy coding and multinomial type-class coding. Twelve proposals stop at support bounds, one is an explicit duplicate not rerun, and the free-row model fails counting after removing all-text aliases.\n')
    note.append('The prior kill digest is preserved in the Stage0commit and PINS1158. Its operative points are: small printed alphabets cannot emit83labels; greedy exhaustion is not a design rejection; finite partial copy maps are not universal commutants; nominal state bits need an alias proof; and the918cell opening trie changes iid accounting. The two active models are neither TC/K0slices nor contact rotors.\n')
    note.append('| Design | Keys | iid log10 Eclasses1027 | Conditional upper bound | Crib | iid first-death95%band |\n|---|---:|---:|---:|---:|---|')
    for row in counts['rows']:
        c=row['COUNTGATE1141'];note.append(f"|{row['id']}|{c['mechanical_count']}|{c['expected_random_alias_classes1027']['log10']:.6f}|{row['opening_conditioned'][0]['log10_expected_classes_upper']:.6f}|0|{row['random_horizon']['band95']}|")
    note.append('\nCOUNTGATE1141is unchanged. Every phase has exactly27images. Two bank points determine an affine map; three determine a projective map, so all paid phase tuples are distinct all-text functions. The actual sequential opening/mask/no-double law has901distinct cells, compared with918for the trie alone. Unlike TCactions, these maps need not exclude the preceding glyph; conservative bounds are reported instead of falsely applying27/82as an equality. Compatible12/24letter opening rungs have their own upper bounds in COUNTGATE1158. Neither model needs a crib by these bounds, which do not themselves demonstrate recovery power or actual Eye uniqueness.\n')
    note.append('Exact source admission uses the1151G_FREEand4character G_NATgrammar. Every returned witness is legal and reencrypted; finite grammar exhaustion, guided stratum exhaustion and caps have separate meanings. G_NATis joined verbatim pieces, not a claim of continuous natural plaintext. Uniform legal keys have opening-compatibility mass1because all bodies share an injective per-clock map and no carry primer; this is not the probability of full histogram/grammar admission. Held planted keys were never redrawn.\n')
    note.append('| Design | Grammar | Exact source outcome | Seconds |\n|---|---|---|---:|')
    for row in admission['rows']:note.append(f"|{row['id']}|{row['grammar']}|{row['verdict']}|{row.get('seconds',0):.3f}|")
    note.append('\nControls compare12complete reduced phase-key fibres with independent literal forward enumeration, include an injectivity fault and zero-slope mutant for each design, verify all18copied-phase alignments, and replay full-size supplied keys. The decoder intersects complete finite sets of legal phase functions and chooses the first canonical tuple without language scoring. The first empty phase gives an exact earliest death because every preceding nonempty phase has an independent legal completion.\n')
    note.append('| Design | Pilot correct /1027 | Pilot | Gate correct /1027 | Gate |\n|---|---|---|---|---|')
    for p in pilot['rows']:
        g=next(x for x in gate['rows'] if x['id']==p['id']);note.append(f"|{p['id']}|{[x.get('correct') for x in p['plants']]}|{p['status']}|{[x.get('correct') for x in g.get('plants',[])]}|{g['status']}|")
    note.append('\nInputs and outputs were sealed before evaluator grades. This is single-executor procedural sealing, not independent or OS-enforced blindness. A complete selected output must reencrypt all messages; every nontrivial residual is thereby certified in the ciphertext-equivalence class. Unique plaintext requires exact recovery. At least3/4owner successes is required; any3/4pass is marginal. Source or first-plant walls stop that design rather than selecting a new key. Exact null and per-plant receipts remain in the linked JSONfiles.\n')
    note.append('| Design | Eye route | Full1027verdict | First death | IID95%band | Opening-conditioned95%band | Inside conditioned band | Parent nulls |\n|---|---|---|---:|---|---|---|---|')
    for e in eye['rows']:note.append(f"|{e['id']}|{e['route']}|{e['parent']['status']}|{e['parent'].get('first_death')}|{e['random']['iid']['band95']}|{e['random']['opening_conditioned']['band95']}|{e['Eye_death_inside_conditioned_empirical_band']}|{[n['status'] for n in e['nulls']]}|")
    note.append('\nEvery design received64iid and64opening-conditioned random strings plus four strict Eye-parent nulls under the same300second per-call cap. Death-band comparisons are descriptive and dependent, not a selected significance test. Exact UNSATapplies to the frozen alphabets and key spaces; a cap is always UNKNOWNand excludes no key. Ungated legality supplies no recovery credit. No crib/template menus were opened because both selected routes were ciphertext-only. A27v3is unchanged and report-only on every returned complete text.\n')
    note.append('The initial Git wildcard audit error was corrected before any source plant:481safe committed reservation blobs were inspected and all tentative76000series books retired. The eight selected books are disjoint by IDand raw/normalized SHA256from that audit; inaccessible/protected/uncommitted metadata cannot provide freshness assurance. These are English books of varied genres, including a hymn-book, rather than eight continuous prose novels. The first exact metric guard cap, reporting error and unavailable Darwin rlimits are preserved in DEVELOPMENT_DISCLOSURES1158; none is treated as rejection. The RSScap samples every0.25seconds, so transient allocation between samples is not a strict virtual-address bound.\n')
    note.append(f'Replay passes {source_count}source packets/{chars}characters, {held_keys}uniform-key seed replays, {returned}returned non-Eye key replays, {random_replays}random seed replays, and {len(nullreplays)}strict synthetic null replays. Four Eye-parent nulls were replayed inside Stage4. Eye-stage returned keys were independently reencrypted before sealing, and closeout reuses their hashes without reopening the original or cached Eye bytes. The generated manifest records sizes, hashes, seeds, dependencies and reconstruction instructions.\n')
    note.append('No private fixture, scratch search, historical puzzle answer, protected long-job data, other-clone write, game/Steam/save/login, package installation, external research post/contact, unrelated-process intervention, persistent system/power change or power/event-log access occurred. Only fresh public books and authorized Gitdelivery used the network. Shared IDEAS, README, AGENTS, research-map and other pending files were not edited; lane1owns their updates. Owner98%plus proven-equivalence rule is unchanged.\n')
    note.append('Reproduce synthetic packets without an Eye import: `python scripts/m98_1158_reproduce.py --destination generated/m98_1158/reproduction_NEW`. The source inputs and stored window provenance are pinned. Source solver timing/search trajectories are not claimed bitwise stable.\n')
    nexttask='Build an exact unknown-global-naming consumer for AFFINE17 on synthetic packets, pricing83!aliases and opening-conditioned counts before a fresh pilot.'
    note.append('NEXT: '+nexttask+'\n');(ROOT/'notes/MARATHON98_20261107.md').write_text('\n'.join(note))
    pending=['Marathon98used five unused professional perspectives to screen16proposals, including8new scoped axes; two phase-alphabet models survived exact support and counting. Their sealed source, pilot/gate and single-import Eye outcomes are documented with matched random/null bands; '+('a complete returned Eye text passed the report-only A27v3screen.' if eye['readable_outputs'] else 'no readable Eye text appeared.'),'', '| Tier | Proposal | Hypothesis and test | Result |','|---|---|---|---|']
    for p in read(R/'PROPOSALS1158.json')['proposals']:
        k=next(x for x in kill['rows'] if x['id']==p['id']);er=next((e for e in eye['rows'] if e['id']==p['id']),None)
        status=k['status'] if er is None else f"{er['parent']['status']}; first death{er['parent'].get('first_death')}; conditionalband{er['random']['opening_conditioned']['band95']}"
        pending.append(f"|1|1158-{p['id']} /{p['novelty']}|{p['axis']}; exact support/count/source/consumer as reached.|{status}. [Report](../MARATHON98_20261107.md)|")
    pending_path=ROOT/'notes/pending/step1158_IDEAS_ROWS.md';pending_path.parent.mkdir(parents=True,exist_ok=True);pending_path.write_text('\n'.join(pending)+'\n')
    clock('stage5_complete',source_replays=source_count,random_replays=random_replays,readable=eye['readable_outputs']);checkpoint('stage5 replay manifests report and sixteen pending Tier1 rows')
if __name__=='__main__':main()
