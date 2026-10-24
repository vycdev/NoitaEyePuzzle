# Mechanism-source lane, 2026-10-01

No independently authored Eye-body operation or key was recovered in this
lane. A concrete provenance improvement was recovered: the installed release
and development executables and WAK exactly match their named records in the
local Steam depot manifest. This does not satisfy the all-nine-message solve
goal.

## Cached distributor records

The read-only probe is `python scripts/mechanism_probe.py`. It reads only
`88110*.manifest` files from the local `Steam/depotcache`, the three named game
files below, and the root's separately produced `results/game_assets.json`
constructor span. It writes `results/mechanism_probe.json`. It neither runs
Noita nor accesses Steam credentials, owner IDs, login state or account
configuration.

The original format references are the pinned
[SteamKit manifest parser](https://github.com/SteamRE/SteamKit/blob/84c990c3982eedb5abd733116b987c9870a0dccb/SteamKit2/SteamKit2/Types/DepotManifest.cs)
and [ValvePython protobuf schema](https://github.com/ValvePython/steam/blob/26166e047b66a7be10bdf3c90e2e14de9283ab5a/protobufs/content_manifest.proto).
The new parser independently implements bounded protobuf wire reads and the
four section markers; it validates the length-prefixed payload CRC, filename
hashes, file sizes, content SHA1s and every file chunk. Positive wire-format
controls pass; four malformed-input controls are rejected.

`881101_1707227655636660075.manifest` has depot ID 881101, creation time
2025-01-25 14:03:29 UTC and 753 file mappings. Its clear payload CRC matches.
The [independent manifest history](https://steamdb.info/depot/881101/manifests/)
reports this same manifest and creation time for public build 17130612; that
page requires authentication to view its file hashes, so it is not an
independent hash check.

| Named file | Expected and installed SHA1 | Size | Chunk matches |
|---|---|---:|---:|
| `noita.exe` | `00c11fea7e9a6100e120dfcacbb684457f6d6782` | 15,460,864 | 15/15 |
| `noita_dev.exe` | `e855f10cf48ae260d2db8705228275dc165cc67b` | 17,007,104 | 17/17 |
| `data/data.wak` | `5b5b5e5fc66446b1a62e71d4bc6d0eeead69f29b` | 42,467,033 | 52/52 |

Every chunk covers its corresponding file exactly without gaps. The complete
Eye constructor is within the matching release-executable chunk at file
offset 2,097,152, size 1,048,576, SHA1
`c738c103e3baeed0389a38e1333b43ca1de6978b`.

The executable's `.detour` sections therefore coexist with a complete cached
distributor-record match. Their presence alone does not establish a local
binary patch. All five cached manifests have **empty signature sections**;
no Valve signature can be verified from these files. The precise claim is
*the named installed files match the cached Steam manifest*, with additional
independent agreement on manifest identity and date. Do not upgrade this to
cryptographically verified Valve-signed provenance.

The four cached depot-881100 records contain none of the three named targets;
the earliest is dated 2020-12-16. They do not supply a pre-release Noita
executable or WAK. No old payload was downloaded.

## Operation selectors inspected

The pinned workbench's
[Petri source census](https://github.com/mvelzel/eye-vibe/blob/0ba8ca9ed4660d74f68abafa3e4743935222e885/docs/forty-ninth-petri-triangle-order-freeze-2026-07-26.md)
already bounds the literal alternating-triangle vertex order and several
pre-2020 card/game experiments. Its
[historical audit](https://github.com/mvelzel/eye-vibe/blob/0ba8ca9ed4660d74f68abafa3e4743935222e885/docs/historical-eye-authoring-audit-2026-07-30.md)
does not supply an offline authoring transform. Its
[source-deck screen](https://github.com/mvelzel/eye-vibe/blob/0ba8ca9ed4660d74f68abafa3e4743935222e885/docs/source-deck-family-results-2026-07-30.md)
covers only its declared source orders and 14 small dynamic updates. These
reports are researcher tests, not instructions from the Eye author, and their
negative results are not a blanket exclusion of every game or cipher route.

I independently read two small Petri-authored implementations that were not
named in the startup summary:

- [MemoBinTester](https://github.com/gummikana/MemoBinTester/blob/f0b8570541acefd1038e33fee57b3a3ec5d8187f/source/main.cpp),
  committed 2015-06-06: `GetAsNum` extracts three red/black bits at cyclic deck
  positions, and `FindHelpers` searches offsets producing eight distinct
  three-bit values over an eight-position run. This is a concrete cyclic
  observation rule over a memorized 52-card deck. It does not consume text,
  Eye labels, a five-direction alphabet or nine panels. Extending its two-bit
  colors to five Eye directions or changing its deck size would be a new
  fitted hypothesis without an authored selector, so no Eye scan was run.
- [CombinatorialsAbstractGame](https://github.com/gummikana/CombinatorialsAbstractGame/blob/f9efeee5380e44dc329dd3161fbb7ad1e2e160d6/run_me.py),
  committed 2015-01-18: counts two-, three- and four-number subsets that sum
  to each value in a fixed small multiset. It exposes no cipher transition,
  key, string codebook or Eye-facing rule.

The [salakieli editor author's reverse engineering](https://www.lightbourn.net/games/Noita/editor.html)
identifies ordinary saved XML encryption as AES-CTR128 with executable key
material; it explicitly reports no Eye discovery. It provides no selected
connection to the 83-symbol stream or recurring equality contexts. This is
an independently authored reverse-engineering artifact, not a developer hint.

The local `tools_modding` inventory and selected plain-text API documents
contain no exposed Eye generator/decryptor command. The documented material
conversion preserves original material name IDs; no cipher operation is
inferred. This is only an inspection of those named documents, not all native
engine routines.

## Provenance and decoder implications

The pinned
[direct author-attribution report](https://github.com/mvelzel/eye-vibe/blob/0ba8ca9ed4660d74f68abafa3e4743935222e885/docs/forty-eighth-petri-eye-attribution-2026-07-26.md)
points to NollaArvi's original developer message of 2021-04-02:
[message 827647292805742683](https://discord.com/channels/453998283174576133/626180507323072512/827647292805742683).
This lane read the pinned researcher's transcription and surrounding-context
account; it did not independently retrieve the Discord original. That source
supports targeting Petri's work but selects no body operation, plaintext
language or Gate-asset author.

The new cached-manifest result strengthens the reproducibility of the local
binary/WAK substrate and removes `.detour` presence as standalone evidence of
local patching. It supplies no new key and does not identify the authors'
pre-storage cipher. A useful next source must specify an operation with an
Eye-facing interface or supply original offline generator/codebook material;
themes and numerical overlaps cannot choose one.

## Current primary-source refresh, 2026-10-02

A fresh, bounded read-only GitHub API check found the same public heads for
[mvelzel/eye-vibe](https://github.com/mvelzel/eye-vibe/commit/0ba8ca9ed4660d74f68abafa3e4743935222e885),
[GarethLowe/Noita-Eyes](https://github.com/GarethLowe/Noita-Eyes/commit/bedbd990b89ad8fa398dcf3bdf197b71fed5e8d5)
and [hansborr's scratchpad](https://github.com/hansborr/noita-eye-puzzle-scratchpad/commit/9751313b6a68758e5f033689014514b88bf0bc7f).
Their respective commit dates are July 31, August 10 and July 21, 2026. Each
returned one public branch and an empty release list. These are the same
research revisions already inspected; no closed experiment was repeated.

The current pinned Gareth notebook still describes the previously covered
H6 collision update as inconclusive and supplies no all-nine plaintext or
developer-selected operation. Its decoded 36,059 bytes have SHA256
`2c5aaeba8e36076607ef3f75f14e5ebe853851d2dbcd264f6bf12f53f81b63e0`.
Petri's poro head remains `70162aca06ca5a1d4f92b8d01728e1764e4c6873`
(September 17, 2019); the named checksum implementation/header hashes match
the prior authored-source audit exactly. No new Eye configuration follows.

Selected API records are saved locally in `scratch/current_primary_audit.json`,
SHA256 `d43366f97cc206f21171f3fd322f12cbda3adb37fff1cafa1e94d6b14847a3ae`.
The selected content capture has SHA256
`fd59e11cf15727671ac3c312fc09ce5386c018c40f2c1675c450a93094fe7373`;
full HTTP/source bodies were processed in memory rather than archived.
These hashes record capture provenance, not replayable complete responses.
This refresh covers named repositories and files, not all online research,
Discord or private code. The lane stops without a new operation, parameter
adaptation, Eye inference or calibration. The solve remains open.

## Prepared historical payload access, October 8

The [published historical audit](https://github.com/mvelzel/eye-vibe/blob/0ba8ca9ed4660d74f68abafa3e4743935222e885/docs/historical-eye-authoring-audit-2026-07-30.md)
did not obtain a pre-1.0 depot payload. It established agreement between the
April 2021 decompilation and the modern constants, leaving an earlier binary
comparison open. The user's Steam ownership offers a legitimate access path;
it does not guarantee that Steam still serves the requested old manifest.

The prepared request selects app `881100`, depot `881101`, manifest
`9165522404945525395`, indexed as May 20, 2020, 14:29:05 UTC. The exact mapping
was checked in the [pinned historical index](https://github.com/acidflow-noita/noita-wayback-machine/blob/8b8a87508508b1e6b42bb0f1b7417359dcfeae96/README.md)
and its selection source. Those are index evidence, not proof of downloaded
payload identity. Only `noita.exe`, `noita_dev.exe` and `data/data.wak` are
requested; the game's normal installation is not a destination.

[Get-NoitaHistoricalPayload.ps1](../scripts/Get-NoitaHistoricalPayload.ps1)
defaults to a dry-run plan. Its `-Download` mode is for the owner to run in a
local PowerShell console from the repository folder:

```powershell
.\scripts\Get-NoitaHistoricalPayload.ps1 -Download
```

Steam password and Steam Guard interaction happen directly in that console,
not in chat. The pinned SteamRE tool may save refresh tokens/guard data in
Windows per-user .NET isolated storage even without `-remember-password`;
the working folder does not isolate that state. Research scripts do not inspect
it. The wrapper rejects redirected paths and existing nonempty destinations,
validates the exact file allowlist and release-file hashes, captures no login
output, and never launches the game. A completed command still requires a
manifest/file audit before any historical or Eye-content conclusion.

The official framework archive is 2,661,253 bytes, stored only in ignored
`generated/`. Release `3.4.0` is pinned to source
`c553ef4d60c00a4f5fd16c9fe017f569001589ff`; provenance is in
[TOOL_PROVENANCE.json](../results/historical_payload_access_v1/TOOL_PROVENANCE.json).
The upstream `--version` check succeeded, but later source inspection showed it
loads its own account settings before printing. No Steam authentication occurred
and no account values appeared in output; whether prior settings existed was
not checked. Therefore the check is not described as zero account-store access.
The wrapper's separate syntax/default dry-run checks also pass.

**State at initial preparation: awaiting owner authentication; no historical
payload had been downloaded or analyzed.** See the
[access protocol](../results/historical_payload_access_v1/ACCESS_PROTOCOL.json),
[preparation receipt](../results/historical_payload_access_v1/PREPARATION_RECEIPT.json)
and [review](../results/historical_payload_access_v1/REVIEW.json). This is access
preparation, not a decoder or a new cryptographic finding.

The follow-on [static comparison protocol](../results/historical_payload_access_v1/COMPARISON_PROTOCOL.json)
is now frozen, with [13 synthetic controls](../results/historical_payload_access_v1/COMPARISON_CONTROLS.json)
passing. It first verifies cached manifest identity, file hashes and complete
chunk coverage, then reports whole-file identity, a limited initializer
instruction fingerprint, or **unknown**. Payload bytes are read for integrity
checks before binding finishes; executable/WAK parsing waits for a successful
binding. An unsupported instruction layout cannot prove missing Eye data.
Four zero-high initializations and full execution semantics remain outside the
fingerprint check. WAK contents are not inspected beyond the archive index.

After the selected files arrive and the source hashes are rechecked, the
prepared command is:

```powershell
python scripts/compare_historical_payload.py --analyze --output results/historical_payload_access_v1/HISTORICAL_COMPARISON.json
```

The controls use literal synthetic bytes and are not key-recovery calibration.
Previously public all-nine constants supply the modern reference; there is no
fresh ninth-message holdout. The historical command subsequently ran once after
the successful download described below.

### Historical payload obtained and checked, October 8

The user requested assistant execution, then approved a Steam mobile QR login.
`Get-NoitaHistoricalPayload.ps1 -Download -Qr` downloaded the same three selected
files successfully: **72,750,749 uncompressed bytes**. Two preceding sessions
ended before authentication completed. The final session exited successfully;
the temporary QR image was removed. Login output included the QR and ordinary
account-name output in the tool/chat transcript, but no raw login output, account
identifier or authentication token is committed to the repository. The frozen
pre-QR access protocol is preserved; the source change and execution are recorded
in [EXECUTION_REVIEW.json](../results/historical_payload_access_v1/EXECUTION_REVIEW.json).

All four comparison source hashes still matched their freeze. The
[historical comparison](../results/historical_payload_access_v1/HISTORICAL_COMPARISON.json)
verified depot `881101`, manifest `9165522404945525395`, the cached manifest SHA1
and clear CRC, all three file sizes/hashes, and **71/71 contiguous chunk hashes**.
A second agent independently reproduced these checks. The manifest's creation
time is **2020-05-20 14:14:02 UTC**; the community index's 14:29:05 timestamp is a
separate field. The cached manifest has no signature bytes; this is consistency
with the requested downloaded manifest, not cryptographic signature verification.

Both executables return **UNKNOWN_NO_COMPLETE_FINGERPRINT**. An independent
`.text` scan found 235/269 stores using the recognized low-word instruction form,
but none storing an expected modern low word. Whole-file raw literal hits are
only 1 low word in each executable and 2/1 nonzero high words respectively.
These misses do not establish whether Eye data is absent, changed or represented
differently. The WAK has 10,609 indexed entries and differs from the archived
modern WAK; no asset contents were inspected. No game execution, plaintext/key
recovery or fresh ninth-message test occurred.

The download dependency is resolved. The next source/layout investigation must
specify which historical assets or function references it will examine before
opening additional contents; neither another depot request nor a cipher sweep
follows automatically from this fingerprint miss.

### October release: the known packed data is already present

The next manifest was selected from the pinned
[historical index](https://github.com/acidflow-noita/noita-wayback-machine/blob/8b8a87508508b1e6b42bb0f1b7417359dcfeae96/README.md):
public manifest `2326595580679356504`, indexed October 15, 2020 at 16:59:04 UTC.
Its own metadata says **15:10:36 UTC**, a different timestamp. The
[codewarrior0 question](https://puzzling.stackexchange.com/questions/119923/noita-eye-glyphs)
attributes the Eye's addition to October 2020 without citing an introduction
build. That motivated this fixed comparison; it did not establish the date by
itself. No original first-sighting record or community novelty was established.

The owner approved fresh Steam QR authentication. The client subsequently
failed its auth polling; retrying its normal saved-token flow succeeded. The
earlier saved-token attempt had returned AccessDenied. Persistent-session
behavior was disclosed before the original saved-token attempt. Research code
never read the authentication store. Temporary QR images were removed after
the session; account identifiers and raw login output are not committed.

The download returned **60,108,600 uncompressed bytes** in exactly three requested
files. All file hashes, cached manifest CRC and **59 contiguous chunk hashes**
match, independently replayed. The cached signature is empty and unverified.
The retail executable matches all 150 low stores and all 146 nonzero high pairs.
The dev executable's fingerprint is unknown. The WAK has 12,144 indexed entries;
no asset contents were opened. See the
[frozen protocol](../results/historical_first_release_v1/PROTOCOL.json) and
[comparison](../results/historical_first_release_v1/COMPARISON.json).

A separately frozen 4,608-byte retail disassembly window begins at `0x5a7c20`.
The function returns at `0x5a8d39`. The four zero high words converge on the
explicit store at `0x5a8b9c`. A compact, post-inspection local trace follows each
selector 0..8 to the recorded calls and compares all nine ordered argument
sequences to the pinned reference. Each of the **150 complete pairs matches**.
Instruction bytes are checked against the downloaded executable; pointed-to
locals and volatile registers are forgotten after each unexecuted call. An
independent reviewer checked the selector paths, shared zero store and audit.
This establishes caller-side constant sequences, without assuming callee
copying, caller reachability or complete runtime output. It provides a dated
source anchor; it does not recover any earlier cipher operation or plaintext.

The [execution record](../results/historical_first_release_v1/EXECUTION_REVIEW.json)
and [generated-file manifest](../results/historical_first_release_v1/GENERATED_MANIFEST.json)
preserve exact hashes, dependency versions and regeneration commands. The
[audit source](../scripts/audit_first_release_initializer.py) was written after
instruction inspection and is verification code, not a fresh blind prediction.
No game binary, WAK, auth artifact or generated disassembly is committed.

The May-build locator follow-up remains unknown. Its known-modern 65-byte
fragment, masking only relative call operands, had zero combined matches.
One weaker pair in the dev binary takes three arguments and returns pointers
used by NUL-terminated scans, unlike the specified division pattern. Only its
frozen 384-byte window was disassembled, with a second capture of the same
window to save output. See the
[locator review](../results/historical_decoder_locator_v1/REVIEW.json).
Compiler-specific misses cannot establish an introduction date or absence.

## October 8: tracing the glyph builder

The October initializer calls `0x5a7b20` with the already decoded and reversed
digit string. Two bounded follow-up windows identify a glyph builder at
`0x5a7740` and a digit/row parser at `0x5a79b0`. All **1,248 inspected instruction
bytes** were rebound to the pinned executable; no game code was executed.

The builder stores five explicit 64-bit words and transforms each by

```text
bitmap = ((encoded XOR 0x00c3250eb6c51db5) + 0x003163f62062820b) mod 2^64
```

The results, in digit order, are `0031888a38a22318`, `0031880a10a72358`,
`0031890a70a42318`, `003589ca10a02318`, and `0031884a1ca12318` (hex).
They reconstruct the five 11-by-7 eye pictures. Interior rows use bits 1..55
because the loop shifts **before** testing; boundary rows are set separately.
Bit 0 and bits 56..63 are zero in every decoded word. These 45 unused bit
positions supply no additional nonzero data. This is a check of these specific
bitmap words, not a general absence claim about hidden channels.

A frozen locator searched the two already downloaded May executables for the
five encoded low words and both low-word transform constants, requiring all
seven in one 1,024-byte `.text` window. The October positive control has one
anchor, whose first immediate byte is at `0x5a778d`; that is not a function
entry. Neither May executable has even one of these seven exact words in
`.text`. Both remain **UNKNOWN_NO_GLYPH_ANCHOR**. Different storage or code can
evade the locator; a match would still require caller and instruction review.

An independent reviewer reproduced the PE offsets, all word hits, transformed
bitmaps and unused-bit calculation. The
[compact review](../results/historical_renderer_v1/REVIEW.json) includes exact
hashes, pixel masks and regeneration commands for the ignored disassembly.
The [locator source](../scripts/locate_historical_eye_renderer.py) and
[frozen protocol](../results/historical_renderer_v1/LOCATOR_PROTOCOL.json)
reproduce this pass. The earlier base-7 decoder locator is a separate frozen
test; neither miss is upgraded to absence or an introduction date.

These XOR/add constants construct pictures downstream of stored-message
decoding. They do not establish a body cipher or key. The historical pass
supplies no alternate ciphertext, and does not justify widening the missed
patterns. No new download, WAK asset, plaintext test or ninth-message holdout
was used; no community-first finding is claimed.

## May archive source inspection, October 9

The already downloaded May WAK was checked for selected source assets after
the executable locator passes. Before reading asset bodies, the
[index scope](../results/historical_wak_source_v1/INDEX_SCOPE.json) fixed a
filename token query and four exact biome bootstrap candidates. The archive
again matches SHA-256 `9219b1453a011d1f4a60ee5c1dc091a59ddfe04cf0b0a89c59eda3e69e18ce26`
and has 10,609 entries. The [index receipt](../results/historical_wak_source_v1/INDEX_RESULT.json)
contains the eleven token hits and one present bootstrap candidate. Its
`member_content_reads: 0` describes that initial index phase only.

The separately frozen [content scope](../results/historical_wak_source_v1/CONTENT_SCOPE.json)
selects those twelve members, totaling 24,098 bytes. The three biome XML files
and corresponding Lua scripts configure terrain, spawns and temple/shop scenes.
The potion entity and script select and fill a potion. The three eye/treble-eye
assets define sprites or a particle entity. The common biome script contains
ordinary spawn helpers and a commented rune-spawn reference. None supplies an
identified Eye-message generator, packed-message table or cipher operation.
No extra referenced asset was opened; these dependencies supply no specific
Eye-facing reason to expand the pass.

The post-inspection [replay source](../scripts/historical_wak_source.py) uses
Python 3.11 or later's standard library and reproduces the
[selected metadata](../results/historical_wak_source_v1/CONTENT_RESULT.json):

```powershell
python scripts/historical_wak_source.py
```

This verifies hashes, sizes, index selection and literal path references;
references in comments are included and do not imply runtime reachability.
It does not automatically prove the semantic assessment. Source bodies remain
in the ignored downloaded archive. An [independent review](../results/historical_wak_source_v1/REVIEW.json)
agrees on every selected member hash and the scoped semantic findings.
The May build's Eye status is still unknown:
twelve inspected assets are not the complete archive or executable. No new
download, game execution, key recovery or fresh ninth-message test occurred.

## October 9: tracing the placement caller

This pass followed an actual October caller dependency. It did not retune the
failed payload, division or glyph signatures. The two earlier May executables
remain unknown; no game was run or additional version downloaded.

The verified October initializer starts at `0x5a7c20`. A frozen scan of E8/E9
relative byte forms in `.text`, plus literal address references in `.text`,
`.rdata` and `.data`, found one candidate: the call at `0x5a8fe9`. Disassembly
confirms its target and the caller beginning at `0x5a8d40`. The caller's code
ends at `0x5a8ffb`; later neighboring code in the bounded window is not used.

The local ID/index iterates from zero through eight. Its explicit side check
skips even IDs when the saved original ECX argument is -1, and odd IDs when it
is +1. Selected IDs use the same coordinate-search and constructor-call path.
There is no dedicated control-flow branch for IDs 0,4,8 (E1,E3,E5). This is
limited to the inspected caller: it does not prove global behavioral equality,
identify a plaintext, or explain why those three full-message sums close.

At `0x5a8f12`, EDX receives the literal at `0xcf4ba8`:
`data/weather_gfx/background_cave_02.png`. The following call to `0x43e500`
returns an AL value that gates entry into the initializer path. We have not
decoded that callee or proved runtime reachability; describing a terrain-path
predicate is a static interpretation, consistent with the earlier published
spawning description. ECX/EDX at the initializer call come from coordinate
calculations, while the local ID is the stack argument. No body transform or
key is supplied by this caller inspection.

Before any May lookup, a second scope fixed that exact NUL-terminated ASCII
path and its absolute32 code references. The October positive control has
one path and one pointer reference (`0x5a8f13`, the operand byte). Both May
executables have zero path hits in `.text`, `.rdata` and `.data`; all three
sections exist. Different storage, generated strings or a changed interface
remain possible. A terrain string alone would not establish Eye presence.
No miss has been promoted to absence, and the search is not widened.

An independent reviewer parsed the PE sections, verified all three executable
hashes, reproduced the exact hits and reviewed the caller's control flow.
Root also rebound every disassembly row to the pinned executable: 263 rows,
1,027 bytes. LLVM completed the last instruction starting inside the requested
1,024-byte interval, so its output includes three additional bytes; those
belong to the uninterpreted neighboring constructor. The frozen scope remains
unchanged and this tool behavior is disclosed in the review.

Scripts, exact scopes, the ignored disassembly's hash and replay commands are
in the [review](../results/historical_eye_callers_v1/REVIEW.json). This provides
a checked placement path, not a decoder or a community-first claim. There is
no new Eye input, checksum fitting, key-recovery run or fresh holdout. Without
a separate source clue, this missed interface supplies no reason for another
May signature or version search.

## Bounded discovery beyond the known repositories, 2026-10-02

One batch of four targeted queries followed exactly three authored pages.
No inspected page supplies a reproducible all-nine solution or a
developer-authored operation selector. This is a bounded discovery result,
not a census of public or private research.

[Thimble's September 10 expedition post](https://moltstack.net/thimble/all-hands-eyes-three-principles-for-a-swarm-across-websites)
describes a hoped-for future solve. Its byline is not verified as a developer.
The inspected [Lymm37/noita-telescope overview](https://github.com/Lymm37/noita-telescope)
describes a seed/world tool and gives no Eye decoder; no source-code census
or pinned latest revision was obtained. The
[original Steam solve claim](https://steamcommunity.com/app/881100/discussions/0/4852155152090234980/)
is dated September 20, 2024, with displayed timezone unspecified. Its author
declines disclosure and supplies no key, plaintext or method. Recent index
crawl dates were not treated as publication dates.

The local selected-evidence capture is
`scratch/new_primary_solution_discovery.json`, SHA256
`5a6fc665d3755812885d1cef0d6ccb33243a25e8c1efdce386a0397c91e27b3b`.
It records queries, triage and scope rather than complete page bytes. Linked
hubs, further repositories, Discord and video narration were not followed.
No new cipher configuration or inference was derived from this discovery.

## May 2020 wand selector: the 83/101 rule predates the release

October 9, 2026. The [public wand-architecture report](https://github.com/mvelzel/eye-vibe/blob/0ba8ca9ed4660d74f68abafa3e4743935222e885/docs/procedural-wand-architecture.md)
already identified a `Random(0,100) < 83` action-type choice and the nearby
26/9 capacity conditions. Its earliest independently timestamped public copy
was February 2021. The newly inspected May payload supplies earlier, separate
source evidence; no priority claim about that evidence is made.

The [scope](../results/historical_wand_selector_v1/SCOPE.json) selected exactly
`data/scripts/gun/procedural/gun_procedural.lua` and
`data/scripts/gun/gun_enums.lua` before member access, using paths from the
public report's companion script. The archive's 35,934,365 bytes again match
SHA-256 `9219b1453a011d1f4a60ee5c1dc091a59ddfe04cf0b0a89c59eda3e69e18ce26`.
Its [existing manifest binding](../results/historical_payload_access_v1/EXECUTION_REVIEW.json)
records creation at **2020-05-20 14:14:02 UTC**; the community index's 14:29:05
is a different timestamp. This is an owner-downloaded payload matching its
cached manifest, not a verified digital signature or a date for Eye authorship.

The [two selected members](../results/historical_wand_selector_v1/RESULT.json)
total 24,676 bytes. In `generate_gun`, line 842 contains the active 83 threshold.
Its two branches call `GetRandomActionWithType` with modifier or draw-many
type, followed by `AddGunAction` with the separately chosen card identifier.
The enum file defines these types as 2 and 3. The roll itself is neither kept
as the card value nor emitted by this branch. Thus the familiar 83/101 number
pair already existed before the October release, but it is a type-selection
rule, not a supplied 83-symbol codebook or mod-101 checksum.

The capacity-26 clamp at line 736 sits inside
`Random(0,10000) <= 9999`; it is not an unconditional maximum. The capacity-9
test at line 503 is one unshuffle eligibility path; lines 725-726 separately
force unshuffle for a parameter or perk. Those qualifications matter before
treating these numbers as exact dimensions of a hypothetical cipher.
The projectile branch can reuse `bullet_card` on successive loop iterations;
there is no explicit adjacent-repeat prevention in this construction loop.
This describes Lua control flow, not a proof of which native RNG seeds reach
each possible path. Native helper implementations were not opened or run.

The [independent review](../results/historical_wand_selector_v1/REVIEW.json)
checks the archive/index, both member hashes and these source roles. The
reproduction command is
`python scripts/historical_wand_selector.py --output <fresh-result-path>`.
Only hashes, locations and interpretation are committed; no game source is
redistributed. No Eye corpus, plaintext scoring, key recovery or ninth-message
test was used. May Eye presence remains unknown. The chronology gap for this
specific wand rule is closed; a connection to Eye encoding remains missing.
No spell-name mapping or hidden-record permutation search follows from it.


## October 24: editable records and bounded CPU rendering equivalence

The [new source report](TYPOGRAPHY_AND_RENDER_TRACE_20261024.md) checks both local artwork archives and the missing downstream cell/raster semantics. No stored character or inscription label identifies the altered altar runes; six distinct PSDs contain one editable trailer slogan, unrelated to the target artwork. The native initializer, division, five glyphs, wrapper, row parser and alpha/clipped blitter are interpreted under explicit standard allocation/string/decimal contracts. All 150 packed pairs, 3,108 cells, 86 rows and nine complete CPU rasters match the retained reconstruction. This strengthens the earlier caller-only/copying result within those contracts; it does not verify complete native runtime output.

Cell origins are x=12*column+6*(row modulo 2), y=6*row; digits 0..4 use the fixed centre/up/right/down/left bitmaps and ASCII5 breaks a row. No c0, fifteen-symbol header, triangle grouping, east/west flip or message-ID operation appears in the resolved renderer. Upstream placement still selects side by ID parity, and message ID selects its packed list. The stored raster order alone does not establish a cipher reading or triangle-digit order. Native texture/cache/sprite/virtual graphics implementations and the terrain gate/reachability remain **UNKNOWN**. No game process, unknown-key fit, original-key gate change/credit or external post occurred. Historical receipts are unchanged. [Compact trace and exact limits](../results/typography_render_trace_20261024/RENDER_SUMMARY.json).
