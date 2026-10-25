"""Compact receipts/report, keeping generated artwork and frozen bytes ignored."""
import argparse, collections, csv, hashlib, io, json, os, platform, subprocess, sys, time
from pathlib import Path
import environmental_keys_20261025 as t
EXT=t.OUT/'material_addendum'
NEXT='Bounded def-use audit of the native Eye-suppression counter and its save/reset/New Game+ lifecycle, with an early boundedness preflight.'
def read(root,name):return json.loads((root/name).read_text(encoding='utf8'))
def total():
    roots=[t.OUT,EXT];rows=[]
    for root in roots:
        for n in ['LITERAL_main.json','LITERAL_extra.json','PROCEDURE_NATIVE.json','SEEDED_RESULT.json','CESSATION_RESULT.json']:assert read(root,n)['status']=='COMPLETE'
        for n in ['LITERAL_main.json','LITERAL_extra.json']:assert read(root,n)['all_openings_valid']==0
        assert read(root,'PROCEDURE_NATIVE.json')['complete_E1']==read(root,'PROCEDURE_NATIVE.json')['capped_decodes']==0
        assert read(root,'SEEDED_RESULT.json')['opening_survivors']==read(root,'SEEDED_RESULT.json')['opening_caps']==0
        assert read(root,'CESSATION_RESULT.json')['complete_E1']==0
    candidates=read(t.OUT,'generated/CANDIDATES.json')+read(EXT,'generated/CANDIDATES.json');keys=[k['key'] for root in roots for k in read(root,'generated/KEYS.json')['keys']];seeds=[r['seed'] for root in roots for r in read(root,'generated/SEEDS.json')['entries']];assert len(keys)==len(set(keys));assert len(seeds)==len(set(seeds))
    s=dict(utc=t.utc(),status='COMPLETE_FINITE_MENU_NEGATIVE',start_utc=t.START.isoformat(),hard_deadline_utc=t.DEADLINE.isoformat(),base_candidates=len(candidates),base_by_kind=dict(collections.Counter(c['kind'] for c in candidates)),candidate_origins=sum(len(c['origins']) for c in candidates),contributing_image_hashes=len({o['sha256'] for c in candidates for o in c['origins']}),literal_keys=len(keys),uint32_seeds=len(seeds),literal_jobs_per_key=1807,literal_nominal_settings=sum(read(root,n)['nominal'] for root in roots for n in ['LITERAL_main.json','LITERAL_extra.json']),literal_supported_settings=sum(read(root,n)['supported'] for root in roots for n in ['LITERAL_main.json','LITERAL_extra.json']),procedure_new_decks=sum(read(root,'PROCEDURE_NATIVE.json')['decks'] for root in roots),procedure_configurations=sum(read(root,'PROCEDURE_NATIVE.json')['configurations'] for root in roots),procedure_bank_deck_pairs=sum(read(root,'PROCEDURE_PROTOCOL.json')['bank_deck_pairs'] for root in roots),seed_executions=sum(read(root,'SEEDED_RESULT.json')['new_seed_executions'] for root in roots),seed_bank_settings=sum(read(root,'SEEDED_RESULT.json')['new_seed_bank_settings'] for root in roots),Cessation_bit_keys=sum(read(root,'CESSATION_RESULT.json')['bit_keys'] for root in roots),Cessation_configurations=sum(read(root,'CESSATION_RESULT.json')['configurations'] for root in roots),Cessation_unsupported_integer_views=sum(read(root,'CESSATION_RESULT.json')['first_stop_reasons']['NOT_A_SOURCE_GLYPH'] for root in roots),literal_selected_settings=sum(read(root,'LITERAL_INSPECTION.json')['settings'] for root in roots),literal_prefix_reencryptions=sum(read(root,'LITERAL_INSPECTION.json')['source_checks']['prefix_reencryptions'] for root in roots),procedure_selected_settings=sum(read(root,'PROCEDURE_INSPECTION.json')['selected'] for root in roots),procedure_selected_label_assignments=sum(read(root,'PROCEDURE_INSPECTION.json')['selected_label_assignments'] for root in roots),procedure_label_prefix_reencryptions=sum(read(root,'PROCEDURE_INSPECTION.json')['label_variant_prefix_reencryptions'] for root in roots),Cessation_selected_settings=sum(read(root,'CESSATION_RESULT.json')['selected_settings'] for root in roots),Cessation_independent_prefix_checks=sum(read(root,'CESSATION_RESULT.json')['independent_prefix_checks'] for root in roots),readable_passages=0,unresolved_target_caps=0,unknown_key_fits=0,original_key_gate_credit=0,next_agent_task=NEXT)
    s['total_declared_screen_settings']=s['literal_supported_settings']+s['procedure_configurations']+s['seed_bank_settings']+s['Cessation_configurations'];s['total_settings_inside_source_grammar']=s['total_declared_screen_settings']-s['Cessation_unsupported_integer_views']
    for root in roots:
        for n in ['LITERAL_INSPECTION.json','PROCEDURE_INSPECTION.json','CESSATION_RESULT.json']:
            rec=read(root,n);rec['reading_pending']=False;rec['reading_verdict']='NOTHING: all selected verified prefixes and distinct label variants, all literal contiguous six-character-or-longer segments, and all distinct Cessation byte displays were read. No sustained Finnish/English, complete messages or multi-message readable continuation. Invalid positions/stops remain in full diagnostics.';t.save(str((root/n).relative_to(t.OUT)),rec)
    t.save('SUMMARY.json',s)
    t.save('READING.json',dict(utc=t.utc(),verdict='NOTHING',selection='Top2 opening-score settings per57 literal ranking groups; top200 procedure longest-prefix settings plus every distinct literal-key label assignment; top200 Cessation settings. Base and four-profile material addendum read separately. Repeated identical nine-prefix tuples deduplicated only for human display.',literal_settings=s['literal_selected_settings'],literal_messages=s['literal_prefix_reencryptions'],procedure_settings=s['procedure_selected_settings'],procedure_label_assignments=s['procedure_selected_label_assignments'],procedure_label_prefix_checks=s['procedure_label_prefix_reencryptions'],Cessation_settings=s['Cessation_selected_settings'],Cessation_prefix_checks=s['Cessation_independent_prefix_checks'],base_reading=t.pin(t.GEN/'MANUAL_READING.txt'),material_reading=t.pin(EXT/'generated/MANUAL_READING.txt'),limitation='These are selected partial diagnostics, not every raw string in the large menu. No complete all-nine opening survivor exists. Isolated ordinary words and repeated prefixes do not authenticate language.',gate_credit=0))
    return s,candidates

def compact():
    t.clock('compact artifact metadata; preserve complete frozen files')
    migrations=[]
    for root in [t.OUT,EXT]:
        gen=root/'generated'
        for name in ['ART_INVENTORY.json','SCENE_REFERENCES.json','LITERAL_PROTOCOL.json']:
            path=root/name
            if not path.exists() or path.stat().st_size<=1024*1024:continue
            raw=path.read_bytes();data=json.loads(raw);dest=gen/(path.stem+'_FULL.json');dest.write_bytes(raw);assert dest.resolve().is_relative_to(t.ROOT) and dest.read_bytes()==raw
            link=t.pin(dest);migrations.append(dict(original_path=path.relative_to(t.ROOT).as_posix(),preserved=link))
            if name=='LITERAL_PROTOCOL.json':
                jobs=data.pop('jobs');summary=dict(data,jobs=len(jobs),full_protocol=link,by_family=dict(collections.Counter(j['family'] for j in jobs)),compaction='Complete original protocol preserved byte-for-byte in generated. No model or trial changes.')
            elif name=='ART_INVENTORY.json':
                summary=dict(created_utc=data['created_utc'],archives=data['archives'],eligible_topology_definitions=len(data['eligible_topologies']),referenced_source_files=len(data['files']),referenced_images=sum('size' in r for r in data['files']),full_inventory=link,limits=data['limits'],compaction='Complete inventory from first target release preserved byte-for-byte; root source table below is compact.')
                with (root/'ART_SOURCES.csv').open('w',encoding='utf8',newline='') as f:
                    w=csv.writer(f);w.writerow(['build','file','bytes','sha256','width','height','reason'])
                    for r in data['files']:
                        if not('size' in r and (r['file'].startswith(('data/biome_impl/','data/weather_gfx/','data/materials_gfx/','data/particles/image_emitters/','native/')) or r['file']=='data/buildings_gfx/runes.png')):continue
                        w.writerow([r['build'],r['file'],r['bytes'],r['sha256'],*r['size'],r['reason']])
            else:summary=dict(depth=data['depth'],edges=len(data['edges']),missing_literal_targets=len(data['missing']),full_reference_graph=link,limits=data['limits'])
            path.write_text(json.dumps(summary,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
    t.save('COMPACTION.json',dict(utc=t.utc(),files=migrations,policy='New task artifacts only. Every large original JSON is preserved with the same SHA256 in ignored generated. Historical inputs/receipts are unchanged.'))
    print('large JSONs compacted',len(migrations),flush=True)

def report():
    t.clock('report, Tier1 ledger and five-sentence daily summary')
    s,cs=total();fmt=lambda n:f'{n:,}';counts=s['base_by_kind'];kindtable='\n'.join(f'| {k} | {v} |' for k,v in counts.items());wall=read(t.OUT,'WALL_CONTEXT.json');native=read(t.OUT,'NATIVE_ART.json');primary=read(t.OUT,'CANDIDATE_SUMMARY.json');materials=read(t.OUT,'MATERIAL_TEXTURES.json')
    imagehashes={r['sha256'] for r in materials['images']}
    art=read(t.OUT,'ART_INVENTORY.json')
    if 'full_inventory' in art:art=json.loads((t.ROOT/art['full_inventory']['path']).read_bytes())
    # Full-inventory pointer paths are repository-relative, whereas OUT-load is
    # task-relative; use the explicit path if compaction preceded this command.
    if 'files' not in art:raise ValueError('Run report before compact, or use preserved full inventory')
    for r in art['files']:
        if 'size' in r and (r['file'].startswith(('native/','data/biome_impl/','data/weather_gfx/','data/materials_gfx/','data/particles/image_emitters/orbrooms/')) or r['file'] in ['data/buildings_gfx/runes.png','data/particles/image_emitters/animated_emitter_large.png','data/particles/image_emitters/heart_effect.png','data/particles/image_emitters/mana.png']):imagehashes.add(r['sha256'])
    s['distinct_selected_images_inspected']=len(imagehashes);t.save('SUMMARY.json',s)
    def example(kind):return next(c for c in cs if c['kind']==kind)
    ca=example('cauldron-frieze-binary-cells');tg=example('temple-panel-binary');ag=example('altar-glyph-area')
    def digits(c):return ''.join(str(int(v)) for v in c['values'])
    note=f'''# Environmental keys, October 25, 2026

**No readable Finnish or English appeared. The puzzle remains unsolved.** The source-pinned inventory contains **{fmt(s['base_candidates'])} patterns**, producing **{fmt(s['literal_keys'])} distinct literal keys** and **{fmt(s['uint32_seeds'])} distinct integer seeds**. The finite screens cover **{fmt(s['total_declared_screen_settings'])} declared settings**; {fmt(s['Cessation_unsupported_integer_views'])} direct-integer Cessation views are outside that source grammar. No complete shared opening, complete procedure first message, seeded opening survivor, multi-message plaintext or unresolved target cap remains. This is a finite menu negative, not an exclusion of environmental keys or the cipher families.

Owner/orchestrator-authorized Tier1. Start **2026-10-25 11:17:32 UTC**; hard deadline **14:17:32 UTC**. One agent, no delegation. Checkout base `2adb090aebf164fbc93a13587ad27cba0054ed89`. [Scope](../results/environmental_keys_20261025/SCOPE.json), [stage clocks](../results/environmental_keys_20261025/CLOCK.jsonl), [summary](../results/environmental_keys_20261025/SUMMARY.json), [first target release](../results/environmental_keys_20261025/TARGET_RELEASE.json). All nine canonical messages were already exposed; no blind or fresh held-out claim, unknown-key fitting, original-key gate credit or gate change.

## What surrounds the eye walls

The native placement trace supplies a background predicate, not a separate authored eye-room scene. Both builds select cells whose background is exactly **`data/weather_gfx/background_cave_02.png`**. That unchanged 256×256 image has 63,649 dark pixels and 1,887 light pixels, with no independently identified rune row or calendar. The preceding CPU renderer makes the eye raster itself from fixed glyphs. Final terrain/graphics adjacency is not simulated here.

The default October map has **1,500 eligible cells in25 biome definitions**; the pinned current map has **1,517 in33**. October's largest groups are solid wall953, lake233, tower solid wall127 and clouds66; current's are solid wall941, deep lake159, tower solid wall155 and lake74. Materials include dense/static rock, their borders, soil/sand, coal/metals, snow/ice and temple brick, depending on the selected biome. Literal Lua scene/entity links and material/edge textures are retained in [WALL_CONTEXT](../results/environmental_keys_20261025/WALL_CONTEXT.json), [material definitions/textures](../results/environmental_keys_20261025/MATERIAL_TEXTURES.json) and the compact source/reference inventories.

For the previously documented seed1249563923, both builds give the following *initializer-cell* contexts. Each eastern/western pair shares its map cell. A different seed can choose other eligible art; these are not universally adjacent rooms.

| Messages | Map cell i,j | Biome | Authored surroundings selected by source |
| --- | --- | --- | --- |
| E1/W1 | 8,2 | `clouds.xml` | Shared cave background in the cloudscape cell; no dedicated eye-room entity |
| E2/W2 | 67,42 | `solid_wall.xml` | Dense rock and its material/edge textures |
| E3/W3 | 68,4 | `solid_wall.xml` | Dense rock and its material/edge textures |
| E4/W4 | 68,26 | `solid_wall.xml` | Dense rock and its material/edge textures |
| E5 | 36,19 | `temple_wall.xml` | Temple-wall source art; no western fifth message |

Named other-room art includes the trailer altar and demonic altar; orb-room basins, columns/frieze and material-triggered creation-rune images; temple left/main/right/top rooms and their rectangular panel grid; meditation/hourglass/buried-eye scenes; liquid-cave hole panels; pyramid inscriptions; moon backgrounds; and achievement-pillar symbols. Their presence in the survey does not establish shared individual authorship or physical adjacency to a wall. Generic UI/entity dependencies were captured for provenance but excluded from artwork-key extraction.

## Cauldron source correction and embedded artwork

The verified Cessation key is associated with the **liquid/air schedule**. This run independently binds it to the native calendar table: the January1–30 **air=1** view is `110011110100111100101001010110`; native **void=1** bits are its complement. It is not evidence of a painted calendar. [Native association](../results/environmental_keys_20261025/NATIVE_ART_ASSOCIATION.json); [community calendar description](https://noita.wiki.gg/wiki/Cauldron_Room). The full64-byte schedule is source context here; no additional calendar-key campaign was started.

Three complete512×512 Cauldron PNGs were recovered from the current PE's data bytes, by the same XOR0x2a observed in loader0x633c90. Every PNG chunk CRC and bound is checked before offline decoding. Function0x6342e0 calls that loader and consumes the calendar at0x634538. The blank rear slate, foreground pillar carvings, pedestal and cauldron rim were inspected. No calendar picture or complete font-authenticated inscription was recovered.

| Role | Current PE file offset | Native address | Decoded PNG bytes | Loader call |
| --- | --- | --- | ---: | --- |
| Foreground | 0x00d54da0 | 0x1155ba0 | 315,130 | 0x63489f |
| Material map | 0x00da1cd0 | 0x11a2ad0 | 27,029 | 0x634870 |
| Background/slate | 0x00da8680 | 0x11a9480 | 169,164 | 0x6344b8 |

[NATIVE_ART](../results/environmental_keys_20261025/NATIVE_ART.json) binds source executable hashes, storage/decoded hashes, dimensions and chunks. The same raw/XOR42 PNG-signature scan finds none in the pinned October PE; this does **not** prove absence in every possible historical representation. No game or game DLL was executed, and no installed bytes were modified.

## Reusable candidate inventory

**{fmt(s['base_candidates'])} base patterns /{fmt(s['candidate_origins'])} source-coordinate origins /{s['contributing_image_hashes']} contributing distinct images**, from **{s['distinct_selected_images_inspected']} distinct selected images inspected**. The base survey contributes969 patterns; the material addendum contributes4. The complete numerical table, exact coordinates, palettes, scale, reading order and threshold alternatives are in [CANDIDATES.csv](../results/environmental_keys_20261025/CANDIDATES.csv) and [four material profiles](../results/environmental_keys_20261025/material_addendum/CANDIDATES.csv). Full multi-origin records and extracted images stay ignored with hashes and regeneration commands.

| Extraction kind | Distinct base patterns |
| --- | ---: |
{kindtable}

The exact extraction grammar is deliberately finite. A regular strip is a complete row/column profile shared by at least two adjacent scanlines, using two or three exact colours, at least four runs, with6–96 cells after common integer run-width scaling. Exterior *dominant-background* runs are trimmed; internal gaps remain. Every full256-pixel cave-background row/column is additionally considered. Nominated rectangular grids include all corner/axis scans and snake alternatives, with all binary/ternary label permutations. Material profiles use that same grammar; no new image transform was introduced after base outcomes.

Representative entries make the subjective mask choices explicit:

| Candidate | Source/window | Literal measurement |
| --- | --- | --- |
| {ag['id']} | `altar_visual.png`, x44..139, y72..75;17 selected glyph slots | Ink areas: `{' '.join(map(str,ag['values']))}`; full raster and width/hole alternatives retained |
| {tg['id']} | `temple/altar_background.png`, [149,44,309,92),10×3 grid | Fixed RGB-sum<60 counts, then median threshold12: `{digits(tg)}`; this is an exploratory darkness reading, not an authenticated glyph translation |
| A0778 | `liquidcave/background_panel_big_01.png`, [0,0,90,70) | Blue-dominant connected-hole areas, both row and column orders; all exact values in CSV |
| {ca['id']} | Native Cauldron foreground, [185,335,332,349),21 cells | Luminance-count median4 view: `{digits(ca)}`; the21-cell split is a declared reading assumption |
| M0001/M0002 | `edge_temple_hor.png`, rows[0,2)/[22,24), two-pixel units | `1000010000001` / `1000000100001`, reversals of one another |
| M0003/M0004 | `edge_temple_ver.png`, matching alternate edge, and `templebrick_alt.png` | Exact21-/32-cell ternary profiles, palettes/coordinates in the addendum table |

The available installed normal rune font was consulted by exact raster comparison. It does not authenticate a complete key for the altered compact altar row, the differently drawn orb creation alphabet, or the textured moon inscriptions. Their shapes, counts and byte/bit readings remain candidates; no guessed word or repaired alphabet was substituted. The initial altar17-slot metric excludes its uncertain leading border-like form; the exact measured window is retained rather than claiming a complete inscription. Earlier exhaustive altered-glyph work remains historical evidence, not rerun as a new identification.

Binary/ternary sequences become exact digits and A/B(/C) strings, under all label permutations and forward/reverse readings. Count sequences use spaced decimal values, compact decimal only for single digits, and A=0 letters only within A–Z. Seed readings are explicit low/high32-bit integers and CRC32 of exact UTF8 spellings. Raw numeric-value and ASCII/columnar deck constructions are both included. Complete source/variant origins are in the ignored key material; distinct strings, seeds, bit keys and initial decks are deduplicated. These choices do not establish an intended key derivation.

## Cipher screens and calibration

| Menu | New source-supported or declared settings | Result |
| --- | ---: | --- |
|51 inherited literal families plus6 CRC recipe groups;1,807 settings per literal before source/history skips | **{fmt(s['literal_supported_settings'])}** supported of {fmt(s['literal_nominal_settings'])} nominal |0 joint complete opening sets; selected full diagnostics contain0 complete messages |
|2,359 magician +2,970 classic/Elmsley banks ×{fmt(s['procedure_new_decks'])} new decks ×83 slots ×2 timings ×2 marker frames | **{fmt(s['procedure_configurations'])}** ({fmt(s['procedure_bank_deck_pairs'])} bank/deck pairs before slot/timing/frame factors) |0 complete E1/all-nine decodes;0 caps; longest E1 prefix17 |
|Frozen2,268-cell seeded-deck menu: seven RNGs,50 streams, XGAK/class/in-faro/magician rules | **{fmt(s['seed_executions'])}** new seed executions / **{fmt(s['seed_bank_settings'])}** declared seed/bank settings |0 opening survivors, caps or all-nine numeric decoders; longest first opening19 |
|Cessation-style transfer: {fmt(s['Cessation_bit_keys'])} distinct bit keys ×2,886 routes/maps/views | **{fmt(s['Cessation_configurations'])}** |0 complete E1/all-nine routes; longest E1 prefix19 events; {fmt(s['Cessation_unsupported_integer_views'])} direct-integer views unsupported |

These counts describe configurations of a finite menu, **not independent statistical trials or entire-family exclusions**. Seeded magician triple indexes and procedure action aliases are exact necessary-condition quotients. Standard/keyword-mixed plaintext labels have identical feasibility; selected distinct labelings are re-encrypted separately. Exact prior dictionary settings, the18 historical decks/developer-key decks, and every already completed seed range/extra set are skipped and itemized. The four material profiles additionally skip all base artwork strings, bit keys, seeds and physical initial decks.

Before each target release, all57 language-ranking groups put the natural-text plant first with one top-score spelling, followed by4,341 new-domain source comparisons (1,080 unsupported source constructors remain unsupported). The original-key gate receives **zero** credit. Procedure controls independently compare10,624 scalar cases and34 positive complete configurations; every literal initial-deck construction agrees with the old source helper. Seed controls pass repeated published/source vectors and all83-label comparisons on actual artwork-derived high/low seeds, with supplied-key full-message roundtrips. Cessation reproduces the published482 events/456 bits/57 ASCII characters,18,562 tiny Python roundtrips and4,000 compiled/source comparisons per release. The historically failed H6 language scorer remains **ineligible**; no uncalibrated H6 target campaign was reopened.

[Literal calibration](../results/environmental_keys_20261025/CALIBRATION.json), [literal main](../results/environmental_keys_20261025/LITERAL_main.json), [literal extensions](../results/environmental_keys_20261025/LITERAL_extra.json), [procedure result](../results/environmental_keys_20261025/PROCEDURE_NATIVE.json), [seed trials](../results/environmental_keys_20261025/SEEDED_TRIALS.csv), [Cessation result](../results/environmental_keys_20261025/CESSATION_RESULT.json), and the separate [material addendum](../results/environmental_keys_20261025/material_addendum/SCOPE.json) retain exact coverage and source-domain/historical skips.

## Actual reading, verification and corrections

The selected {s['literal_selected_settings']} literal settings give {fmt(s['literal_prefix_reencryptions'])} independently re-encrypted message prefixes. The400 selected procedure settings give {s['procedure_selected_label_assignments']} standard/mixed label assignments and {fmt(s['procedure_label_prefix_reencryptions'])} source re-encryptions. Cessation's400 selected settings give {fmt(s['Cessation_independent_prefix_checks'])} independent Python prefix/stop replays. All selected prefixes/label variants, every distinct Cessation byte display and all literal contiguous segments of at least six characters were read. There is no sustained Finnish/English continuation. Isolated words inside invalid streams do not supply a plaintext. [Reading receipt](../results/environmental_keys_20261025/READING.json).

The independent source audit binds every candidate origin to an exact image hash, rereads all base regular-profile pixel bands (2,711 scanlines), and checks16 corner/axis/snake routes on a nonsquare labelled grid. Material origins have the same independent pixel expansion check in final verification. No claim is made that every target trial was independently decoded a second time. Thresholds, the speculative Cauldron frieze subdivision, unresolved glyph identities, literal-only dependency resolution, unavailable historical loose fonts and unexecuted runtime world composition remain limitations.

Corrections are preserved: a numeric supplied-key control caught the inherited physical-Solitaire port's digit-count mismatch **before target input**, so the existing digit-preserving dictionary port is used; the original source is unchanged. A display-only adapter guards explicit invalid-position `None` values. The final material audit follows nested Graphics/EdgeGraphics instead of only cell opening tags; its four profiles were tested additively, without altering base receipts. An initial material-adapter source path pointed at the dictionary receipt directory; this failed before its target release, then the correct frozen RNG directory was used. The native-calendar text locator initially omitted two zero literal stores; the final byte-bound constructor audit verifies all64. None changes a cipher rule, scorer, fitted-key gate or historical result.

## Artifacts, reproduction and boundaries

All images, source bodies, model packets, bit/literal keys, compiled programs, complete displays and caches stay under this task's ignored `generated/` directories. Large JSON inventories/protocols are preserved byte-for-byte there, with compact tracked pointers. The manifest pins their hashes/sizes and the exact search sources. No images or executables are committed. Python3.12, existing local Pillow/NumPy/Numba and the already-local Capstone package are used; no installation or game/software/media download occurred. TEMP/TMP, pip cache and numerical caches are repository-local before research tools run. No game process, saves, private fixture, historical Eye answer, Steam login, contact, external post, unrelated-process intervention, power/event-log access or persistent settings change occurred. Authorized Git commit/push closes this task.

Recorded regeneration stages, using a fresh output/checkout and preserving the receipts, are:

```powershell
python -B scripts/environmental_keys_20261025.py scope
python -B scripts/environmental_keys_20261025.py survey
python -B scripts/environmental_keys_20261025.py expand
python -B scripts/environmental_keys_20261025.py supplement
python -B scripts/environmental_keys_20261025.py native_png
python -B scripts/environmental_keys_extract_20261025.py
python -B scripts/environmental_keys_sweep_20261025.py calibrate
python -B scripts/environmental_keys_decks_20261025.py controls
python -B scripts/environmental_keys_decks_20261025.py prepare
python -B scripts/environmental_keys_cessation_20261025.py controls
python -B scripts/environmental_keys_seeded_20261025.py controls
python -B scripts/environmental_keys_seeded_20261025.py prepare
# Run the two literal groups, procedures, Cessation and seeded targets;
# exact interpreter paths/timeouts are in RUN_*.json and TARGET_RELEASE.json.
python -B scripts/environmental_keys_inspect_20261025.py literal
python -B scripts/environmental_keys_inspect_20261025.py procedure
python -B scripts/environmental_keys_inspect_20261025.py selection
python -B scripts/environmental_keys_audit_20261025.py context
python -B scripts/environmental_keys_audit_20261025.py native_context
python -B scripts/environmental_keys_audit_20261025.py verify_inventory
python -B scripts/environmental_keys_audit_20261025.py materials
python -B scripts/environmental_keys_material_addendum_20261025.py
```

Numerical scripts need the existing task-local scientific interpreter specified in their run receipts; standard-library/image stages use the local Pillow paths in the survey script. Future replay requires new owner direction, a new deadline/output and the retained safeguards. No further search is started during this run's closeout.

**Single best next agent-only task:** {NEXT} Requires new owner/orchestrator direction; it is not started here.
'''
    path=t.ROOT/'notes/ENVIRONMENTAL_KEYS_20261025.md';path.write_text(note,encoding='utf8')
    daily='\n'.join(['On October 25, 2026, we searched the artwork around the eye messages and other secret rooms for possible keys.','No readable Finnish or English appeared in the eye messages.','Three pictures of the Cauldron room were recovered from the current game program without running the game.','The reusable inventory records 973 patterns, and the completed tests checked their literal, card and numerical key readings.','The best next step is to trace the unknown game counter that can prevent the eye messages from appearing.'])
    ledger=f'''\n\n## Environmental artwork keys - October25\n\nOwner/orchestrator-authorized Tier1; start **11:17:32 UTC**, hard deadline **14:17:32 UTC**. [Report](ENVIRONMENTAL_KEYS_20261025.md), [summary](../results/environmental_keys_20261025/SUMMARY.json), [969 base patterns](../results/environmental_keys_20261025/CANDIDATES.csv), [four material additions](../results/environmental_keys_20261025/material_addendum/CANDIDATES.csv), [reading](../results/environmental_keys_20261025/READING.json). One agent; no unknown-key fitting or original-key gate credit/change.\n\n| Tier1 hypothesis | Expected observation / test | Result and numerical line |\n| --- | --- | --- |\n| Each eye wall has a fixed key-bearing room. | Bind selected map cells, background, biome materials and source scene/entity links in both builds. | **UNCLEAR for an intended key:** one common256×256 background;1,500/1,517 eligible cells in25/33 biome definitions. The example walls occupy cloud, dense-rock and temple-wall cells; no unique per-message room is supplied. |\n| Secret-room art supplies a short literal key. | Exact regular strips, binary/ternary grids, holes, glyph/row counts and declared directions; include native Cauldron pictures. | **NOTHING in the finite menu:**973 patterns from122 contributing images among419 selected distinct images;7,630 literal keys /11,190 integer seeds. No authenticated new rune word key. |\n| Literal artwork keys decode under dictionary/card rules. |57 calibrated ranking groups,1,807 configurations per literal before domain/history skips; standard opening filter and source re-encryption. | **NOTHING:**{fmt(s['literal_supported_settings'])} supported settings,0 complete joint opening sets.228 selected settings /2,052 verified message prefixes have no sustained language. |\n| The patterns key magician/Elmsley initial decks. |5,329 unchanged banks,4,126 distinct new decks,83 slots,two timings,two marker frames; exact action/label quotient. | **NOTHING:**{fmt(s['procedure_configurations'])} configurations,0 complete E1/all-nine/caps; longest prefix17.400 selections /703 label assignments have6,327 exact source prefix checks. |\n| The artwork numbers seed the existing decks. |Entire frozen2,268-cell menu, excluding every previously completed seed and exact base/addendum overlap. | **NOTHING:**{fmt(s['seed_executions'])} new seed executions /{fmt(s['seed_bank_settings'])} declared seed/bank settings;0 opening survivors/caps/numeric decoders; max first prefix19. |\n| Cessation-style skip decoding transfers to artwork keys. |21,103 distinct bit keys under2,886 traversal/direction/map/integer views; exact E1 necessity then all-nine survivors. | **NOTHING:**{fmt(s['Cessation_configurations'])} declared settings;0 complete E1/all-nine.126,618 direct-integer views are unsupported; selected3,600 independent prefixes/stops agree. |\n| The source and implementations support the negative counts. |Supplied-key/source controls before each release; pixel provenance and selected physical re-encryptions. | **PASS for implementation only:**57 ranking groups rank the plant first;10,624 procedure scalar cases /34 positives per release; source image and grid-route checks pass. A pre-target numeric-Solitaire port mismatch is corrected with the existing digit-preserving port. |\n\nNumerical line: **973 patterns /7,630 literals /11,190 integer seeds /{fmt(s['total_declared_screen_settings'])} declared screen settings /0 readable passages or unresolved target caps**. Counts include exact quotients and are not independent statistical trials or whole-family exclusions;126,618 Cessation integer views are outside grammar. The native30-bit Cessation association is the liquid/air schedule, not a located calendar painting. Three XOR0x2a embedded PNGs are recovered from the pinned current executable; no matching raw/XOR42 PNG is found in October, with other historical formats UNKNOWN. The nested-material source omission is closed by a separately controlled four-profile addendum; base and historical receipts stay unchanged. H6 remains unreleased under its failed scorer. No private fixture, historical Eye answer, save, game process, login, installation, contact, external post, unrelated-process intervention, power/event-log access or persistent setting change occurred.\n\nSingle proposed next agent-only task: **{NEXT}** Requires new direction; stop after map/checks, staged artifact budget, commit and push.\n\n## Previous daily summary: developers' prior puzzles\n\n'''
    ideas=t.ROOT/'notes/IDEAS.md';old=ideas.read_text(encoding='utf8');assert not old.startswith(daily);ideas.write_text(daily+ledger+old,encoding='utf8')
    agents=t.ROOT/'AGENTS.md';old=agents.read_text(encoding='utf8');header=f'''# Completed: environmental artwork keys, October25,2026.\n\nOwner/orchestrator-authorized Tier1; start11:17:32 UTC, hard deadline14:17:32 UTC.\nThe common cave background permits1,500/1,517 default-map cells in25/33 biomes;\nthere is no fixed authored room for each Eye. Three current native XOR0x2a\nCauldron PNGs are recovered offline with full PNG CRC checks; the known Cessation\nkey is the air/void schedule, not an identified calendar painting.973 patterns\nproduce7,630 literal keys /11,190 integer seeds. All finite menu screens finish:\n{fmt(s['literal_supported_settings'])} supported literal settings;{fmt(s['procedure_configurations'])} procedure settings;\n{fmt(s['seed_executions'])} new seed executions /{fmt(s['seed_bank_settings'])} seed/bank settings;\n{fmt(s['Cessation_configurations'])} Cessation settings (126,618 unsupported integer views).\nZero complete joint openings, procedure E1s, seeded survivors, readable passages\nor unresolved target caps. Selected prefixes/label variants re-encrypt exactly.\nFour nested-material profiles are tested additively; no base/historical result is\nregraded. Source controls catch/correct a numeric-Solitaire adapter mismatch\nbefore target access. No unknown-key fit, original-key gate credit/change,\nprivate fixture, historical Eye answer, saves, game process, login, installation,\ncontact, external post, unrelated-process intervention, power/event-log access\nor persistent settings change. Research/temp/cache writes stay repository-local.\nExact inventory, controls, coverage/limits and receipts: notes/ENVIRONMENTAL_KEYS_20261025.md\nand results/environmental_keys_20261025/. Images/large material stay ignored.\nSingle proposed next agent-only task: bounded def-use audit of the native\nEye-suppression counter and its save/reset/New Game+ lifecycle. Requires new\ndirection; do not start another task here. Finish checks, artifact budget, commit/push.\n\n''';agents.write_text(header+old,encoding='utf8')
    readme=t.ROOT/'README.md';old=readme.read_text(encoding='utf8');prefix='# Noita Eye Messages\n\n';assert old.startswith(prefix);brief=f'''**Unsolved; the October25 artwork-key survey is complete.** The [report](notes/ENVIRONMENTAL_KEYS_20261025.md) inventories973 source-pinned patterns from the shared eye background, secret rooms, embedded Cauldron pictures and material textures. Their7,630 literal keys and11,190 integer seeds produce no readable message under the calibrated finite menus. Exact coverage, source corrections and limits are retained; no unknown key was fitted or gate changed. The next proposed task traces the unresolved native Eye-suppression counter, after new direction.\n\n## Earlier October25 native placement trace\n\n''';readme.write_text(prefix+brief+old[len(prefix):],encoding='utf8')
    print('report and ledger written; totals',json.dumps(s),flush=True)

def manifest():
    t.clock('generated artifact manifest and exact source/dependency pins')
    entries=[]
    for gen in [t.GEN,EXT/'generated']:
        for p in sorted(gen.rglob('*')):
            if p.is_file() and p.name!='GENERATED_MANIFEST.jsonl':entries.append(t.pin(p))
    p=t.GEN/'GENERATED_MANIFEST.jsonl';p.write_text(''.join(json.dumps(x,separators=(',',':'))+'\n' for x in entries),encoding='utf8')
    source_names=['dictionary_key_sweep.py','dictionary_cipher_core.py','dictionary_fast_paths.py','dictionary_followup_20261024.py','dictionary_extra_families.py','dictionary_legacy_families.py','dictionary_purho_families.py','dictionary_spritz.py','dictionary_crc_recipes.py','dictionary_noita_sweep.py','card_trick_key_sweep.py','purho_card_magic.py','magician_procedures_20261024.py','elmsley_and_classic_20261024.py','developer_prior_literals_20261025.py','developer_passphrase_procedures_20261024.cpp','rng_seeded_decks_20261024.cpp','rng_seeded_decks_20261024.py','noita_native_rng.py']
    sources=[t.pin(t.ROOT/'scripts'/n) for n in source_names]+[t.pin(p) for p in sorted((t.ROOT/'scripts').glob('environmental_keys*20261025.py'))]
    t.save('MANIFEST.json',dict(utc=t.utc(),python=sys.version,platform=platform.platform(),generated_files=len(entries),generated_bytes=sum(e['bytes'] for e in entries),full_manifest=t.pin(p),task_and_inherited_sources=sources,dependencies='Existing Python3.12, Pillow12.0.0 and local NumPy/Numba scientific interpreter; existing Capstone5.0.9 for native source binding. No packages installed during this run.',generated_roots=[g.relative_to(t.ROOT).as_posix() for g in [t.GEN,EXT/'generated']],regeneration='Exact staged scripts, source pins, report commands, and RUN_*.json interpreter/timeout arguments. Fresh authorized output/deadline only; never overwrite historical receipts.',hash_scope='Only this task generated directory and the named material addendum generated directory; exact named inherited sources. No scratch/raw/truth/private tree traversal.'))
    print('manifest files',len(entries),'bytes',sum(e['bytes'] for e in entries),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['report','compact','manifest']);a=p.parse_args();globals()[a.stage]()
