"""Write compact marathon report and additive owner-facing closeout documents."""
import collections,csv,datetime as dt,hashlib,io,json,re
from pathlib import Path
import rapid_fire_marathon_20261025 as m

def write_new(path,text):
    with path.open('x',encoding='utf8',newline='\n') as f:f.write(text)

def main():
    m.guard();results={r[0]:json.loads((m.OUT/(r[0]+'_RESULT.json')).read_bytes()) for r in m.CATALOG}
    counts=collections.Counter(r['result'] for r in results.values());assert counts=={'NOTHING':23,'UNCLEAR':16,'SKIPPED':1}
    order=['26','22','27','02','01','39','30','29','33','25','24','28','13','35','31','40','03','06','07','08','04','05','17','19','16','15','21','14','37','34','32','18','09','10','11','12','20','38','23']
    assert set(order)==set(results)-{'36'} and len(order)==39
    ranks={idea:i+1 for i,idea in enumerate(order)}
    summaries={i:r['summary'] for i,r in results.items()}
    summaries['01']='Second ASR agrees on magic/world-boundary and archive-image context, but speech is unverified and a five-second silence control hallucinated one word.'
    summaries['02']='All four exact NUL-terminated phrases occur once in each cached May retail/dev and October retail binary, with candidate push/mov references; historical wrapper roles remain unproved.'
    summaries['11']='Corrected implicit CLOSE: seven closes, one polygon has fewer than three vertices (E3); zero joint all-nine parses of this fixed polygon syntax.'
    controls={i:', '.join(k for k,v in r['control'].items() if v) for i,r in results.items()}
    controls.update({'01':'Cached audio hash PASS; five-second silence FAIL ("You"); no verified listening.',
        '02':'Exact NUL-boundary positive/negative fixture; two distinct May binaries.',
        '03':'Physical scatter + inverse plants; separate position-state enumeration.',
        '04':'Physical pile dealing + inverse plants; separate position-state enumeration.',
        '05':'Physical scatter + inverse plants; separate position-state enumeration.',
        '06':'Permutation/cycle-walk + inverse plants; separate position-state enumeration.',
        '07':'Involution algebra + inverse plants; separate position-state enumeration.',
        '08':'Inverse exponent55 + inverse plants; separate position-state enumeration.',
        '11':'Implicit three-vertex close PASS; two-vertex polygon rejection PASS.',
        '14':'Known four-field reaction renders A+B=C+D.',
        '15':'NFC ÄITI has four code points/five UTF-8 bytes; ten mod-Finnish fields actually expand.',
        '16':'Planted literal eye-count field recognized.',
        '17':'All-equal seam plant; 999 same-stream circular seam shifts.',
        '18':'Known modular-sum and XOR arithmetic plants.',
        '19':'Positive/damaged trailers; 49 independent weighted-sum controls.',
        '20':'Signed decimal pair PASS; invalid code rejected.',
        '21':'Same-record newline-join fixture.',
        '34':'Three-byte string with four-byte source-endian prefix PASS; truncation FAIL.',
        '36':'Overlap check only; no new code/history scan.',
        '37':'CRC32, Adler32 and FNV1a vectors; exact-match/damage fixture.',
        '38':'Independent rational base83 expansion; pi prefix.',
        '39':'Every source A..Z lookup agrees with literal suffix; mapping collisions retained.',
        '40':'13,778 nonzero history checks; eight supplied-text roundtrips.'})
    table=[];csvrows=[]
    for row in m.CATALOG:
        idea,category,hypothesis,test,overlap=row;r=results[idea]
        link=f'../results/rapid_fire_marathon_20261025/{idea}_RESULT.json'
        extra=' ([correction](../results/rapid_fire_marathon_20261025/11_VECTOR_CORRECTION.json))' if idea=='11' else ''
        fields=[str(ranks.get(idea,'—')),idea,category,hypothesis,test+' Control: '+controls[idea],f"**{r['result']}** — {summaries[idea]} ([receipt]({link})){extra}"]
        table.append('| '+' | '.join(s.replace('|','\\|').replace('\n',' ') for s in fields)+' |')
        csvrows.append({'id':idea,'rank':ranks.get(idea,''),'category':category,'hypothesis':hypothesis,'test':test,'control':controls[idea],
            'result':r['result'],'summary':summaries[idea],'overlap':overlap,'receipt':str((m.OUT/(idea+'_RESULT.json')).relative_to(m.ROOT))})
    f=io.StringIO(newline='');writer=csv.DictWriter(f,fieldnames=list(csvrows[0]));writer.writeheader();writer.writerows(csvrows)
    write_new(m.OUT/'TRIALS.csv',f.getvalue())
    report='''# Rapid-fire idea marathon — October 25, 2026

**No self-evident readable text or independently confirmed structural break was found.** Forty hypotheses were considered: **39 tested, 23 NOTHING, 16 UNCLEAR, zero SIGNAL, one closed duplicate skipped**. The 39 comprise **22 numerical/syntax screens and 17 source/provenance preflights**; they are not 39 complete decryption campaigns.

Owner/orchestrator authorization: three wall-clock hours, **09:23:02–12:23:02 UTC**. One agent, no delegation, initially clean checkout at `3cd287f`. Research calculations ended by 09:58 UTC and independent verification by 10:01 UTC; documentation and Git closeout followed within the same deadline. Exact start and per-idea UTC checks are in [SCOPE](../results/rapid_fire_marathon_20261025/SCOPE.json) and each `NN_START.json`. All tests have a ten-minute computation cap. Receipt elapsed fields measure scripted checks; shared preparation and manual source/context review count in the overall wall window. Source bundles were prepared at 09:41:39 and their shared semantic/control pass ended at 09:49:50, an approximately eight-minute review envelope, not fourteen separate eight-minute runs. No sleep-excluding extension, power query or power-setting change was used.

The closed-scope brief, current ledger/map, and October 24/25 reports informed the overlap audit. [SKIPS](../results/rapid_fire_marathon_20261025/SKIPS.json) lists retired or exact duplicate directions. Initial catalog: 38 candidates; two new ideas were added when source review exposed computed flag identifiers and a nonlinear arithmetic alternative. Their dated scope addenda precede the new scripted checks. Candidate 36 was recognized as a closed history-audit duplicate and skipped. Historical scope is not a universal family exclusion, and no worldwide novelty is claimed.

## Most informative findings and follow-up ranking

1. **The remaining environmental-selector questions are native-code questions.** Lua checks of orb count, world wrapping and new-game loops found ordinary gameplay effects, with no explicit Eye selector. This leaves a concrete source boundary, not evidence that any such selector exists. The best next task is a bounded static dependency trace of the already pinned Eye placement caller at `0x5a8d40`, checking world position, orbs and progression before any further key search. Its terrain/reachability dependencies were left unresolved by the earlier rendering slice. Stop at an unbounded native dependency; no game launch or unknown-key fitting is implied.
2. **The four save phrases are older than the October packet.** All four occur once as exact NUL-terminated strings in each cached May 2020 retail/developer executable and the October retail executable. Each also has candidate push/mov references. This establishes earlier presence, not their original introduction date, Eye authorship or historical wrapper argument roles. Installed save encryption was already known; no saves were reopened here.
3. **The podcast does not currently supply an authenticated Eye instruction.** A new local base.en pass over only 19:55–27:05 and 1:51:10–1:53:50 agrees broadly with retained tiny.en text: coin magic, then assumptions about teleporters/connected levels/world boundaries; later, an archive-decryptor congratulations image and discoverability patch. These are ASR-based paraphrases of the [publisher episode](https://eggplant.show/into-the-depths-noita-part-5), not verified speech. The live page returned 502; cached publisher/feed/audio provenance remains pinned. The five-second silence control hallucinated “You”, so this stays **UNCLEAR** and proves no absence in the audio. No speaker attribution or spoken quotation is authenticated. [Review](../results/rapid_fire_marathon_20261025/01_REVIEW.json).
4. **Computed secret strings are ordinary quest names.** The authored `get_flag_name` lookup is many-to-one. Thirteen literal callers yield only `gourd`, `secret_fruit`, `special_mood` and `dead_mood`. Its computation was not a literal source-text match, but these names provide no Eye key or operation. No new phrase sweep followed.
5. **New action banks remain finite negatives.** Six substantially different action constructions give 42 literal banks and 27,888 E1 settings. Zero complete E1, zero caps; longest compatible prefix seven letters. All 48 selected short displays were read without sustained language. The quadratic history channel separately has zero complete messages in 24 settings/216 message trials. These do not exclude arbitrary nonlinear or deck ciphers.

Rank below is subjective **follow-up priority**, with source-access limits ranked above completed low-odds literal negatives. It is not a posterior probability or a statistical ranking. No statistical result was promoted to SIGNAL, and no positive source fact was mislabeled a structural breakthrough. There was therefore no SIGNAL requiring release or a fresh-control promotion.

## Every hypothesis, bounded test, control and result

| Rank | ID | Category | Hypothesis | Test and control | One-line result |
| --- | --- | --- | --- | --- | --- |
'''+ '\n'.join(table)+'''

## Scope details and corrections

The sole Eye input is the already exposed `data/derived/messages.json`, SHA-256 `b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08`. All nine and their properties were already known; no blind or fresh ninth-message claim is made. Deck trials discard c0 or use it as a literal initial left cut, start at c1, retain the fifteen header events and carry state. Ascending/descending decks, all 83 fixed slots and before/after reads are declared. English is A–Z plus SPACE; Finnish appends ÅÄÖ before SPACE. Numeric maps are zero-based rank, one-based rank and codepoint. Before-read timing has one unobserved final action. The decoder retains every distinct exact state, with a 256-state cap, and never guesses letters from language scores. Recorded texts are canonical compatible paths, not necessarily forced or uniquely recovered plaintext. E1 is a necessary filter: no complete E1 means other messages were not independently decrypted in that bank setting.

The per-letter RNG menu explicitly maps seed zero to one in **both** recurrences. This is a declared local convention; it is not native MSVC `srand(0)` behavior. The Feistel uses four alternating 4/3-bit rounds and cycle-walking inside 0..82. Reciprocal actions explicitly fix field zero; cubic actions use inverse exponent 55. Exact source definitions and seeds are committed, not inferred from a target fit.

The source preflights scan the pinned October/current archives and named public mirror objects. Semantic reading covers selected functions and directly relevant contexts, not every native implementation or every line of the large source bundles. Controls for these rows confirm that the intended source/API/field can be located; they do not measure power to find an unpublished encoder. In particular, a missing literal Eye reference cannot exclude an indirect, generated or native connection. Boss native phase logic and cauldron generation remain unresolved. Buried-eye teleport flags belong to a distinct secret. No contact, account crawl or private source was sought.

Material-reaction strings use the explicitly hypothesized `A+B=C+D` serialization of source fields, not an authenticated game text formatter. Tablet joins use one hypothesized newline; native title/body joining is not established. UTF-8 testing here is complete tablet-body fields, not arbitrary excerpts or all conceivable byte encodings. Ten Finnish-mod fields actually expand; unchanged ASCII aliases receive no novelty credit. The Finnish mod is a separately attributed installed supplement, not official developer Finnish. Hash-codebook trials use lexical source-order `id`/`CellData name` streams, not a claim about active runtime registry order; no inactive declaration was silently promoted to runtime evidence.

The initial vector rule required the last explicit point to equal the first before CLOSE. Review found that unnecessarily strict for an implicit close command. The original source/receipt is preserved; the corrected three-vertex polygon grammar has **one** too-short polygon rather than seven unclosed polygons. It still fails a joint all-nine parse under that particular grammar; general vector artwork remains open. [Correction](../results/rapid_fire_marathon_20261025/11_VECTOR_CORRECTION.json), [preserved source](../results/rapid_fire_marathon_20261025/REVIEW_AMENDMENT.json).

The seam diagnostic uses 999 circular seam offsets preserving each exact message stream. Its score is zero versus mean 0.955, upper tail 1.000; no power or family exclusion is claimed. The mathematical-constant test uses fractional base83 digits of pi, e and sqrt2, only 256 starts and 12-symbol exact matches. Direct MIDI, decimal coordinates, palette RLE, mesh triples, parity, Fletcher trailers and Poro length fields are negatives for those literal syntaxes only. Arbitrary encrypted payloads and other framings remain outside them.

## Verification, preservation and reproduction

[Independent verification](../results/rapid_fire_marathon_20261025/VERIFICATION.json) replays all **27,888** bank settings using inverse label positions/scatter updates rather than primary deck arrays. All six counts/maxima agree. Primary controls cover **8,400 physical scatter events** and **1,209 inverse-control events**, with 19 uniquely emitting control banks; ambiguous controls do not earn unique recovery credit. The verifier checks MSVC/Park–Miller vectors, involution/cubic/pile properties, 49 independent Fletcher weighted-sum controls, every trailer row, the corrected polygon parser and every named baseline pin before documentation edits. The ASR silence failure is explicitly retained. These are implementation controls, never original-key recovery/gate credit.

Compact per-idea starts/results, the ranked [CSV](../results/rapid_fire_marathon_20261025/TRIALS.csv), source bundle index, audio acquisition pins, amendments and verification are committed. New model/audio transcripts, source excerpts and source snapshots stay in this batch's ignored `generated/` directory, with SHA-256/size pins in [MANIFEST](../results/rapid_fire_marathon_20261025/MANIFEST.json). The existing audio, source archives, executable bytes, old scripts and prior receipts are unchanged. A public larger speech model was downloaded directly to the repository; no packages or global software were installed. Historical package environments were used read-only.

The historical stage commands are recorded in [REPRODUCTION](../results/rapid_fire_marathon_20261025/REPRODUCTION.json). Scripts intentionally retain this authorized deadline and refuse receipt overwrite. A future authorized replay needs a fresh owned output directory and a newly declared absolute UTC window; do not remove guards or overwrite this batch. Python standard library suffices except the audio stage, which uses the existing pinned faster-whisper/PyAV/NumPy environment. Model repository/revision/files are pinned in `01_AUDIO.json`.

No private fixture, historical answer, save contents, unknown-key fit, original-key gate credit/change, game process, Steam login, login-dependent download, external transcription upload, contact or external post occurred. All new writes are inside the repository. No other process, persistent power setting or tool setting was changed, and no power/event logs were read. The requested Git push is repository closeout. No Tier 2 promotion or new map node is warranted; required map/build tests and staged artifact-budget checks precede commit/push.

**NEXT:** Bounded static dependency audit of the pinned Eye placement caller, checking world position, orb count and progression; first-hour boundedness preflight, no game launch or fitted-key recovery. It requires new owner/orchestrator direction and is not started in this run.
'''
    write_new(m.ROOT/'notes/RAPID_FIRE_MARATHON_20261025.md',report)
    summary='''On October 25, 2026, we tested thirty-nine new ideas about how the eye messages were made and what they might contain.
None produced readable text or a confirmed structural breakthrough.
A second automatic transcription places the podcast discussion in general world design, but its failed silence control leaves the speech unverified.
The four save phrases were already present in the cached May 2020 files, and six new deck constructions produced only short fragments.
The best next step is to trace the message placement code for links to world position and game progress.
'''
    batch='''
## Rapid-fire idea marathon — October 25

Owner/orchestrator-authorized Tier 1, three-hour wall window **09:23:02–12:23:02 UTC**. [Every hypothesis/test/control/result/rank](RAPID_FIRE_MARATHON_20261025.md), [39-tested/one-skipped table](../results/rapid_fire_marathon_20261025/TRIALS.csv), [scope](../results/rapid_fire_marathon_20261025/SCOPE.json), [verification](../results/rapid_fire_marathon_20261025/VERIFICATION.json), [generated manifest](../results/rapid_fire_marathon_20261025/MANIFEST.json).

| Tier 1 hypothesis group | Test | Result and numerical line |
| --- | --- | --- |
| Newly declared literal deck actions decode text. | Per-letter RNG, pile deal, balanced ternary faros, cycle-walk Feistel, reciprocal and cubic physical-slot banks; exact E1 necessity and controls. | **NOTHING:** 42 banks/27,888 settings, no complete E1/caps, longest compatible prefix seven; 8,400 physical scatter and 1,209 inverse-control events pass. |
| Nonlinear history arithmetic gives a small-alphabet no-repeat channel. | Two nonzero quadratic multipliers, two alphabets/code maps and three frames. | **NOTHING:** 24 settings/216 message trials, zero complete messages, longest prefix three; 13,778 history checks/eight source-text roundtrips pass. |
| Typed payloads, source units or alternative framing supply structure. | Exact MIDI/mesh/polygon/RLE/coordinate grammars, UTF-8/tablet joins/material equations, c0 geometry, seam shifts, parity/Fletcher, Poro length fields, lexical identifier hashes and constant streams. | **NOTHING within finite scopes:** 999 seam controls p=1.000; zero complete joint formats; corrected polygon count is one short polygon, not seven. |
| Developer sources or other secret machinery specify a bridge. | 17 source/provenance preflights with positive locator controls. | **16 UNCLEAR/one NOTHING:** all four phrases occur in each cached May/October binary; 13 computed-name callers yield four ordinary quest identifiers; music checks named notes, not general intervals. |
| The podcast supplies an Eye-specific false-solution instruction. | Fresh local base.en on the two exact cached audio clips; old tiny.en comparison and five-second silence. | **UNCLEAR:** broad context concerns magic/world boundaries and archive-image discovery; no verified speech; silence hallucinated one word. |
| Card-tool directional authoring should be searched again. | Exact prior scope audit. | **SKIPPED duplicate:** already within October24 public-history semantic audit; zero new scan/credit. |

Numerical line: **40 considered/39 tested, 23 NOTHING/16 UNCLEAR/zero SIGNAL/one skipped; 22 numerical or syntax screens/17 source preflights; zero complete plaintexts, unknown-key fits or gate credit/change.** Source misses remain source limits. The original polygon grammar and ASR control failure are retained, not concealed. Historical sources/receipts remain unchanged. No private fixture, historical answer, saves, game process, Steam login, account-dependent download, contact, external post or power/event-log access occurred. Only a public speech model was downloaded into ignored repository storage.

Single proposed next agent-only task: **bounded static dependency audit of the Eye placement caller for world position, orbs and progression**, with a boundedness preflight. New owner/orchestrator direction is required; no follow-up begins here. Finish map/documentation checks, staged artifact budget, commit/push and stop.

## Previous daily summary: frozen RNG completion

'''
    ideas=m.ROOT/'notes/IDEAS.md';old=ideas.read_bytes();ideas.write_bytes((summary+batch).encode()+old)
    agents=m.ROOT/'AGENTS.md';old=agents.read_bytes();needle=b'# Completed: frozen RNG-seeded deck menu, October 25, 2026.';at=old.index(needle)
    entry='''# Completed: rapid-fire idea marathon, October 25, 2026.

Owner/orchestrator-authorized Tier 1, three-hour wall window 09:23:02–12:23:02 UTC.
Forty hypotheses considered; 39 tested, 23 NOTHING/16 UNCLEAR/zero SIGNAL,
one closed public-card-tool duplicate skipped. There are 22 numerical/syntax
screens and 17 source/provenance preflights, not 39 decryption campaigns.
Six new action families cover 42 literal banks/27,888 E1 settings; zero complete
E1/caps, longest compatible prefix seven. Independent position-state replay
agrees. Nonlinear quadratic history trials give zero complete messages.
All four save phrases occur in the cached May 2020 binaries; historical wrapper
roles/Eye use remain unproved. Fresh base.en podcast context concerns magic,
world boundaries and archive discovery, but silence hallucinated a word and
speech remains unverified. The polygon CLOSE correction preserves both scopes.
Exact table, controls, limits and ranking: notes/RAPID_FIRE_MARATHON_20261025.md
and results/rapid_fire_marathon_20261025/. No unknown-key fit, gate credit/change,
private fixture, historical answer, saves, game process, Steam login, contact,
external post, power-setting or power/event-log access occurred. A public speech
model was downloaded into ignored repository storage; no packages installed.
Historical source/receipt bytes remain unchanged. Single proposed next task:
bounded static dependency audit of the pinned Eye placement caller for world
position, orb count and progression, with a first-hour boundedness preflight.
It requires new owner/orchestrator direction; do not start it here. Stop after
documentation/map checks, staged artifact budget, commit and push.

'''
    agents.write_bytes(old[:at]+entry.encode()+old[at:])
    readme=m.ROOT/'README.md';old=readme.read_bytes();first=old.index(b'\n');body=old[first+1:].lstrip(b'\r\n')
    brief='''# Noita Eye Messages

**Unsolved; the October 25 rapid-fire marathon is complete.** The [ranked report](notes/RAPID_FIRE_MARATHON_20261025.md) records 39 tested hypotheses: 23 NOTHING, 16 UNCLEAR and no SIGNAL; one duplicate was skipped. Six new deck constructions and the other finite payload tests produced no complete readable message. The save phrases occur in cached May 2020 files; the podcast audit remains unverified after a failed silence control. Historical receipts and the original-key gate are unchanged. The next proposed task traces message placement dependencies on world position and progression, after new direction.

## Earlier October 25 frozen RNG completion

'''
    readme.write_bytes(brief.encode()+body)
    reproduction={'historical_commands':[
      'python -X utf8 scripts/rapid_fire_marathon_20261025.py prepare',
      'results/developer_audio_20261016/generated/venv/Scripts/python.exe -X utf8 scripts/rapid_fire_audio_20261025.py',
      *['python -X utf8 scripts/rapid_fire_marathon_20261025.py '+p for p in ['literal_banks','syntaxes','framing','source_material','provenance','typed_sources','secret_identifiers','source_checks','serializer','quadratic_channel','review_followups']],
      'python -X utf8 scripts/verify_rapid_fire_20261025.py','python -X utf8 scripts/finalize_rapid_fire_20261025.py',
      'python scripts/build_research_map.py','node tests/test_research_map.cjs','python scripts/check_artifact_budget.py'],
      'seed':2026102509,'independent_verifier_seed':2026102510,'runtime':'Python3.12 standard library; audio uses the existing pinned local faster-whisper/PyAV/NumPy venv.',
      'replay_boundary':'These commands describe this authorized window and refuse old receipt overwrite. A later authorized replay must declare fresh output/date globals and keep all original inputs/old receipts unchanged.',
      'manual_review':'Named source functions/contexts and selected ASR clips, not verified listening or a blanket native-code audit.'}
    m.save('REPRODUCTION.json',reproduction)
    manifest=[]
    # Recursion is confined to this new owned generated tree, never historical
    # scratch/results/raw/truth data or a private fixture path.
    for p in sorted(m.GEN.rglob('*')):
        if p.is_file():manifest.append(m.pin(p))
    m.save('MANIFEST.json',{'generated_files':manifest,'total_generated_bytes':sum(x['bytes'] for x in manifest),
       'source_pins':[m.pin(m.ROOT/'scripts'/n) for n in ['rapid_fire_marathon_20261025.py','rapid_fire_audio_20261025.py','verify_rapid_fire_20261025.py','finalize_rapid_fire_20261025.py']],
       'no_generated_bodies_staged':True,'reproduction':'REPRODUCTION.json'})
    m.save('SUMMARY.json',{'utc':m.utc(),'considered':40,'tested':39,'results':dict(counts),'numerical_or_syntax_screens':22,'source_provenance_preflights':17,
       'signal':0,'readable_plaintexts':0,'structural_breaks':0,'bank_settings':27888,'bank_complete_E1':0,'bank_caps':0,
       'original_key_gate_credit':0,'source_review_seconds_envelope':491,'next':'Bounded static dependency audit of Eye placement caller for world position/orbs/progression.',
       'no_followup_started':True,'hard_deadline_utc':m.DEADLINE.isoformat()})
    print(json.dumps({'report':'written','tested':39,'counts':dict(counts),'generated_files':len(manifest),'generated_bytes':sum(x['bytes'] for x in manifest)}))

if __name__=='__main__':main()
