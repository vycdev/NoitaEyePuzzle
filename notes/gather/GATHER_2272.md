# Step 2272 · Fixed openings and indicators in cipher practice: what an analyst got before a break

Lane 2, gathering only, 2026-12-07. **Nothing was run**: no test, script, score, simulation, fit,
family narrowing, key or search over any cipher, and nothing at all was done to the eye files. No
eye input file was opened, hashed, searched or measured. Every statement below comes from a page
that was read. The two formulas met (a unicity distance and a key-space product) are written out and
**left unevaluated at any eye parameter**; no number in this note is computed at 83, at 1,027, at the
window lengths or at the panel counts.

Five-line plain summary. I read forty-five public accounts of how cipher services put a *fixed thing*
at the head of every message — a clear indicator showing where the machine should start, a fixed
five-letter group naming the key, a state pointer into a key book, or a routine opening sentence — and
what analysts did with it.
The consistent answer is that a fixed opening was worth more than a lucky guess: a clear indicator
pair could pin the machine's ring settings, a routine opening could be turned into a known piece of
text of a few dozen letters, and a re-used indicator produced a pair of messages that could be
subtracted against each other.
What such a thing cost the analyst varied enormously — from one message, when an operator's habit was
spotted, to about ten constrained messages a day, to knowing the weather where a boat was, which
needed a captured codebook and a broken weather broadcast; and in one army code, two routine
departure telegrams sharing eight symbols were enough to recover a whole transposition.
Against the eyes, the strongest single fact is now that real head fields are where services are
weakest — a five-digit Japanese indicator group, sent twice and disguised by the smallest table in
the system, had that table recovered 999 of 999 while the body key was sometimes barely a tenth
recovered — while the strongest fact against is that every such head was mirrored at the tail or
carried a known internal relation, and the eyes show neither.
No readable Eye text appeared, nothing was tested, and every proposed check is listed below as
deferred.

*Continuation (second sitting, 08:28–08:47 UTC).* The first sitting's eighteen bodies were all
European or Enigma-adjacent. This sitting added thirteen more where the question was still open: the
practitioners' own 1944 dictionary of the words *indicator*, *discriminant*, *preamble* and *depth*;
a non-European code service that put a state pointer at a fixed place in every message and sent it
twice; the two clearest cases of a *clear* fixed field actually being exploited (the Dutch break of
the Japanese Blue Code, and Venona's clear key groups); and the services that deliberately hid or
moved their openings (`Russian copulation`, padding, and the 1945 dropping of the German key group).
The counted total stays at **25 items**: three of the first sitting's weaker counted rows are now
demoted to noted-only (F2272-22, -27, -31) and three new rows take their place (F2272-35, -36, -37).
Thirteen more facts are printed but not counted; the cap is the reason, not their quality.

*Continuation (third sitting, 08:55–09:36 UTC).* This sitting read seven new bodies and closed reading
when the substantive material ran out, about six minutes short of the continuation's 110-minute mark. Two are primary documents. The 1940 Kriegsmarine
key instruction *Der Schlüssel M — Verfahren M Allgemein* (D. Dv. Nr. 32/1), which the first sitting
had logged as "scanned, no text layer", was rendered and OCR'd locally page by page and read: its
indicator chapter and worked message example are now in the note. TICOM I-12, the May 1945
interrogation of Korvettenkapitän Tranow of the German naval B-Dienst, states in the attacker's own
words which head fields his service exploited and what each change cost it. The other five are
TICOM's *History of the Security Section* on Japanese military-attaché systems, the Australian 1946
*Cryptographic Survey Report* on Japanese diplomatic cyphers, a 2013 account of the Japanese
military-attaché cipher, the B-Dienst article that led to the Tranow transcript, and Rijmenants's
page on the Kurzsignale short-signal format. Together they add
a *structural* answer the first two sittings could not give: every documented head that carried
information was (i) a fixed-length field with internal redundancy or a check, (ii) duplicated at the
tail, or (iii) a literal tag naming the system — and several services used all three at once. The eyes
show one constant glyph, no internal relation and no tail. The counted total stays at **25 items**:
five rows are promoted (F2272-57 to -60 and -80) and five demoted to noted-only (F2272-10, -11,
-16, -32, -33), with reasons given in the table's head note.

*Continuation (fourth sitting, 09:39–09:52 UTC).* The third sitting had closed its reading six
minutes short of its own mark, so this sitting added seven bodies in a corner the first three had not
touched at all: systems where the head is **not** key material. Two are live-practice catalogues — a
monitoring group's 2017 station list, which prints the exact grammar of dozens of real transmissions,
and the numbers-station literature on the identifying *prelude* — and two are cases where a fixed
element of the traffic was used as an **authenticator** rather than a key (SOE's security checks and
the Japanese "winds" phrase). The remaining three are the M-209's transmitted key-wheel setting, a
practitioner's page on re-used pads, and the U.S. Army's 1946 synopsis volume of European Axis
sigint, a 147-page system-by-system catalogue that states, per system, what the head field looked like
and whether the traffic was read. What they add is a *cost* answer the earlier sittings could only
guess at, and one documented case where changing the head alone ended reading. The counted total
stays at **25 items**; the new rows are printed as noted-only (F2272-99 to -110) because the cap is
full.

## Answer in short

- **What a fixed opening bought.** Four distinct things, all documented here: (i) a *state* — the
  clear ground setting plus its enciphered message key fixed the machine's ring settings once the
  body was read, turning a 26³ search into a check (S2272-6, F2272-19); (ii) *identification* — a
  five-letter group at the head named the key sheet or net in clear and was explicitly not part of
  the enciphered text (S2272-1, S2272-6, F2272-3, F2272-57); (iii) *depth* — two messages with the
  same indicator could be differenced, and partial depths could be found where indicators differed
  in only one or two positions (S2272-15, S2272-16, F2272-27, F2272-28); (iv) *a crib* — a routine
  opening or a routine report whose content could be inferred from outside gave known text
  (S2272-5, S2272-9, S2272-10, S2272-11).
- **How much known text.** Published figures span two orders of magnitude, and the spread is the
  useful part. A signature crib of about fifteen letters (`XROEMEINSBERTA`) fitted a menu but gave
  too few loops and needed 3,600 bombe stops and a hill climb (F2272-20). A seventeen-letter unit
  crib (`SIEGFRIEDSIEGFRIED`) let a software bombe recover ten steckers "within seconds" (F2272-23).
  A complete short weather report — a fixed-order series of eleven code letters behind a single
  clear index letter — plus a captured codebook and a broken weather broadcast, was enough to
  re-enter a fleet cipher that had been dark for over ten months (F2272-26; also F2272-32). At the other end, a
  modern ciphertext-only attack needs a few hundred letters and puts the breakability threshold near
  twenty-four (F2272-22). Between those poles, the working minimum in two services was not a length
  at all but a *short message whose content was already known* — a ship's departure (F2272-88) or a
  weather report reconstructed from another channel (F2272-26).
- **What a fixed indicator procedure leaked before any break.** Operator-chosen message keys
  ("cillies") were so predictable that whole days fell to pencil and paper; the Herivel tip turned
  lazy ground settings into a clustering problem that cut ring-setting options from 17,576 to
  "perhaps 6 to 30" (F2272-6); and the *alphabet* of the indicator itself disclosed the machine's
  wheel sizes (F2272-27). Every one of these is a leak from the *procedure*, not from the cipher.
- **For the eyes.** The shared opening is a real and common phenomenon, and the routine it most
  resembles is a *preamble with variants*: fixed signatures in the German traffic varied by a word
  or an abbreviation (F2272-20), and the eyes' nine bodies agree at some cells and split at 2, 5, 9,
  20 and 24. That reading makes the agreeing cells ordinary equal plaintext rather than key
  material. Against it: the one historical indicator of comparable length carried a guaranteed
  internal relation (positions 1–4, 2–5, 3–6 equal) and the eyes' agreement shows no such structure;
  and the one system whose head group really was a clear key reference had that group *outside* the
  encipherment, identified by a table, with the ciphertext beginning after it (F2272-3, F2272-32).
- **The practitioners' own categories (new).** The 1944 Bletchley dictionary separates exactly the
  things this step has been circling: a **discriminant** is "a group ... placed normally in front of
  the text ... indicating ... the particular code-book and reciphering key, and/or the cipher
  procedure" (F2272-38); an **indicator** is "one or more ... groups (either sent in clear or
  enciphered on a separate system and placed at the beginning and/or end of a message, or in the
  body of it) indicating the key ... or ... the starting-point or starting-point and finishing-point"
  (F2272-39); and a **preamble** is the whole introductory part, "either sent in clear before the
  cipher text, or partly in clear and partly in cipher, or wholly in cipher either at beginning of
  text or at some later point" (F2272-40). A shared leading glyph is therefore not one hypothesis but
  three: discriminant, indicator, or preamble text.
- **The strongest new facts, each way (new).** *For* an indicator reading: JN-25 put its indicator
  group "at a known point in the message", sent it **twice**, encoded a book position in it, and
  disguised it with a separate list — and the recovery tables show the disguising list was recovered
  **999 of 999** while the body key was often barely a tenth recovered (F2272-35, -42). A head field
  is where a code service is weakest. *Against*: the same service repeated the field and a date
  group at the **end** of the message too, and the eyes have no shared closing (F2272-41); and in the
  one case where a real head group was a clean pointer, the Dutch needed only a routine sentence
  repeated in two messages — the rest of the message, not the head, supplied the break (F2272-37).
- **A head is a *field*, not a cell (new).** Every documented indicator occupies a fixed number of
  characters and is longer than the thing it denotes: a three-letter `Buchstabenkenngruppe`, a
  five-letter FUJI/HINOKI group, a five-figure JN-25 page-line-column pointer sent twice, or a JAS
  start/end pair each expanded through a 26 × 26 chart of four-letter cells (F2272-57, -58, -59).
  The one documented *one-character* head is the short weather signal's clear letter `M`, and it
  works only because it indexes a table and *varies* from message to message (F2272-26); every field
  that carries its value within itself is at least three characters, and several services send a
  *pair* of fields (key group + procedure group; start + end). A single constant glyph is neither.
- **The head is normally mirrored at the tail (new, and now the strongest fact against).** The German
  navy's two enciphered key groups are placed "als erste und zweite" and "gleichlautend in gleicher
  Reihenfolge als vorletzte und letzte Gruppe"; JAS sent an end indicator that was "not technically
  essential but was added as a check on accuracy"; NE, SUPER-FUJI, SOSOS, JBD and the German long
  signal all repeat a head field or indicator at the end (F2272-57, -58, -59, -61). The eyes' nine
  bodies share no closing at all.
- **Literal head tags exist, but never alone (new).** `LA`, `XXXXX`, `9009`, `10101`, `SOSOS` and
  `50505` are constant groups that name a system, and `50505`/`10101` are immediately followed by
  indicators or enciphered serials (F2272-59, -49). A constant glyph can therefore be a *label*; but
  every labelled system also carries a varying field the eyes do not show.
- **The attacker's side (new).** Tranow's B-Dienst "tackled the INDICATORS, which we broke to a great
  extent — 40-50% in the North Sea and Atlantic areas", recognised a convoy cipher because "you were
  using the old 5-figure indicator", and when indicators were recyphered in December 1942 needed
  "approximately double" the 150–200 staff — while judging that "the system in itself did not present
  any insuperable difficulties" (F2272-60, -62). The head field was the entry; hardening it bought the
  defender staff cost, not immunity.
- **What the eyes lack, stated once.** No internal relation (no FUJI "self-checking cycle", no HINOKI
  permutation of `02468/13579`, no key-group/procedure-group pair), no tail twin, no second field,
  and no fixed field length beyond the single cell. The best-supported readings that survive are a
  *preamble in a fixed form* (F2272-40, ordinary text with variants) and a one-cell table index like
  the short weather signal's clear head letter (F2272-26); the full indicator-as-field reading is
  weaker at the end of this sitting than it was at the end of the second.
- **A head is not only a key: it can be an *authenticator* (new).** SOE agents inserted two
  deliberate errors into every message as a security check; their *presence* meant the sender was
  free, their *absence* was the duress code — and London ignored the absence for two years while the
  Germans ran the whole Dutch network, at a cost of some fifty agents (F2272-103). The Japanese
  "winds" phrase was a fixed sentence hidden in a routine news broadcast, **repeated twice**, one of
  three alternatives each carrying a single pre-arranged meaning; whether it was ever sent was argued
  for sixty years on testimony with no record, and the NSA's 2008 study concluded it was not
  (F2272-104). Both say the same thing about a constant opening: what carries information is the
  *defined variation*, and a fixed element with no defined variation carries none.
- **What a head change costs, measured (new).** The U.S. Army's synopsis volume prints, system by
  system, whether the Axis read the traffic; one British naval system is entered as "NOT READ AFTER
  1942 BECAUSE OF INDICATOR CHANGE" (F2272-107), which is the cleanest one-line statement in the
  record that hardening the head alone can end a read. The same volume prices the other end: Combined
  Naval Cypher No. 3 was read "almost 100 per cent" from late 1941 to mid-1943 with convoy losses
  "six times as great", low-grade U.S. Army codes were read "almost 100 per cent", the M-209 at
  10–30%, and SIGABA/SIGCUM/SIGTOT/SIGSALY were not read at all (F2272-105, -109).
- **How real heads actually look on the air (new).** A monitoring group's station list prints the
  grammar of live transmissions: a three-figure call repeated for four minutes, then a preamble of
  "3f DK x2, 2/3f GC x2", a null message written `nnn x3 00000`, the whole message repeated at 20 and
  40 minutes, and in one Morse family the call sent five times with "First and last 2 grps the same"
  (F2272-100, -101). The head is an *address* and a *count*, it is enormously redundant, and one
  field is deliberately left un-repeated ("the first 8 figs of TX has NO repeat figs", F2272-102).
  The eyes' single constant glyph is none of these things, and the absence of *any* repetition is now
  the second-strongest fact against an indicator reading.
- **What stays deferred.** Every check that follows from these readings is listed as I2272-1 to -12
  with a cost, and none was run.

## Stage 0 — Duplicate screen (2026-12-07 07:53–07:58 UTC)

Searched `notes/IDEAS.md`, `notes/EYE_FACTS.md`, `notes/DEV_STATEMENTS.md`,
`notes/GATHER_SHORTLIST.md` and every `notes/gather/*.md` for: `indicator`, `message key`, `ground
setting`, `cilli`, `Herivel`, `crib`, `known opening`, `discriminant`, `preamble`, `ADFGVX`,
`Painvin`, plus `QEP`, `Kenngruppe`, `stereotyped opening`, `weather report`.

**Bodies already read on indicators, message keys and fixed openings** (row IDs are from those
notes; none of them was re-read here):

| Where | What it already holds |
| --- | --- |
| [GATHER_2132](../2132/GATHER_2132.md) S2132-9, S2132-34; F2132-13 | Lasry's account of double indicators and the "7–9 double indicators instead of 70–90" old-settings figure; Rejewski's permutation paper; paired cycle structure from fixed-point-free involutions. |
| [GATHER_2134](GATHER_2134.md) F2134-20; S2134-25 | Kryha indicator fields; Lasry on double indicators. |
| [GATHER_2137](GATHER_2137.md) S2137-22; F2137-22 | Rockex and a *clear five-letter indicator* in a machine stream; key character output on reject. |
| [GATHER_2138](GATHER_2138.md) S2138-31 | Marathon 27's ternary indicators and cyclic key epochs. |
| [GATHER_2140](GATHER_2140.md) S2140-58, -101, -102, -232; I2140-2 | Community "indicator" usage (first-trigram sightings, E3/W3 indicator pairs, free message bases absorbing indicator variation) — the community sense of the word, not a cipher procedure. |
| [GATHER_2141](GATHER_2141.md) S2141-1, S2141-2, S2141-6, S2141-7, S2141-8, S2141-9, S2141-10; F2141-1, -2, -9, -12, -13, -14 | Sale's Zygalski sheets (doubly enciphered three-letter key, 234 intercepts, 34 females); Turing's Treatise Ch. VII; Tunny two-message retransmission; PURPLE sixes with "120 different indicators but only 25 different starting points"; Friedman's B-machine report and "six crucial messages"; Hebern's ten test messages with indicators *in clear*. |
| [GATHER_2147](GATHER_2147.md) S2147-12 | RS 44 stencil order; the six-letter encrypted indicator with 4+2 split (also S2160-11). |
| [GATHER_2148](GATHER_2148.md) S2148-32 | Affine message keys and contiguous support. |
| [GATHER_2151](GATHER_2151.md) S2151-16, S2151-17; F2151-20, F2151-22 | Rejewski's "around 60 specimens" from one day; Alexander's naval worked example with 2×675 relative starts. |
| [GATHER_2154](GATHER_2154.md) F2154-9 | Header/ciphertext supplying a key in a puzzle. |
| [GATHER_2158](GATHER_2158.md), [GATHER_2212](GATHER_2212.md), [GATHER_2214](GATHER_2214.md), [GATHER_2247](GATHER_2247.md), [GATHER_2249](GATHER_2249.md), [GATHER_2252](GATHER_2252.md), [GATHER_2255](GATHER_2255.md), [GATHER_2257](GATHER_2257.md), [GATHER_2260](GATHER_2260.md), [GATHER_2269](GATHER_2269.md) | Screened: none of these carries a body on indicator procedure. 2212 read card ciphers with a keying prefix at the head of the ciphertext (a *plaintext* prefix, not an indicator); 2214 read Delastelle/Friedman-Callimahos and ADFGX/Painvin already; 2260 covered non-European records; 2269 covered small-domain constructions. |
| [GATHER_2160](GATHER_2160.md) S2160-2, -7, -11, -15, -25, -28, -30, -31, -32, -35, -40, -42, -44; F2160-12, -13, -15, -35, -45, -48, -56 | The largest existing holding: JN-25 additive start under a disguised five-digit indicator; VIC's five-digit indicator; RS 44's six-distinct-letter encrypted indicator; Doppelkastenschlüssel's four alternate three-letter designators; German police discriminators whose last three letters can be permuted; Werftschlüssel's masked indicator in the last two groups; Barker's "every seventh group is the same" check group; a field vocabulary with separately reciphered trigrams; traffic analysis on indicators, callsigns, group counts. |
| [GATHER_2161](GATHER_2161.md), [GATHER_2163](GATHER_2163.md) F2163-2, [GATHER_2166](GATHER_2166.md), [GATHER_2178](GATHER_2178.md), [GATHER_2181](GATHER_2181.md), [GATHER_2191](GATHER_2191.md) F2191-1, -10 | Framing and codebook-indicator cross-references; "1,771 possible ground settings" from a fingerprint; an unchanged code-indicator; a course indicator before a letter action. |
| [IDEAS.md](../IDEAS.md) | `cilli` appears once, in an unrelated row; `Herivel` nowhere before this step. The ledger holds no Enigma-procedure row at all. |

**What is new, and why it is not another cipher name.** Five things, each a documented *practice*
with the data it took: (1) the exact Heer/Luftwaffe and Kriegsmarine indicator procedures, including
what is enciphered and what is sent in clear (S2272-1, S2272-2); (2) cillies and the Herivel tip as
*quantified* practices, with a 1941 message table, a chained indicator sequence and the ring-setting
reduction (S2272-3, S2272-6, S2272-18); (3) cribs taken from routine openings and routine reports,
with lengths, the self-encipherment confirmation test and the menu closure rule (S2272-4, S2272-5,
S2272-9, S2272-10, S2272-11, S2272-12); (4) a non-Enigma head-of-message indicator attacked by
homologising same-indicator traffic across days, with a recovered fraction (S2272-13, S2272-14);
(5) indicator *re-use* and its price, in three systems (S2272-6, S2272-15, S2272-16, S2272-13).
The screen therefore passes.

**Continuation screen.** A second screen (08:29–08:31) searched the same files for `JN-25`, `JN25`,
`Venona`, `VIC cipher`, `Hagelin`, `five-digit`, `additive`, `Japanese naval`, `Zimmermann`,
`Banburismus`, `Vengeance`, `Yamamoto`, `Hollow Nickel`, `Kasiski` and `Crib (crypt` before fetching.
Two candidates were dropped as covered: **JN-25 additive reuse and alignment** is the subject of
S2160-2, -3, -4, -26, -27 and -34, so no JN-25 *alignment* body was counted again (the fact sheet's
indicator-group design is a different question and is new); **Banburismus** is credited to S2244-22
and -25 with F2244-7, and was not reopened. **Kasiski** is already in five gather notes and its page
was skimmed, not counted. **Hagelin** depth attacks are S2244-19/-20; **VIC** is S2214-12/-25 with
F2214-25 and -118; **PURPLE** is S2141-7/-9 with F2141-9. What was genuinely absent from the record
was the *practitioners' definitions* (S2272-27), the *JN-25 head-field design and its recovery
table* (S2272-21), the *Dutch Blue Code break* (S2272-19), the *clear key-group discovery* in Venona
(S2272-23), and the *countermeasures* against fixed heads (S2272-29, -31).

## Stage 1 — The German Enigma message procedure (07:58–08:01 UTC)

**S2272-1** (Rijmenants) gives the whole chain. The key sheet held wheel order, ring setting, plug
connections and the day's `Kenngruppen`; an officer set the machine and the operator could only
choose the rotor start. The message opened with a five-letter `Buchstabenkenngruppe`: two random
letters plus one of the day's four three-letter groups, and this group "should not be encrypted with
the rest of the message" — the receiving operator recognised the key from its last three letters.
Before 1940 the operator enciphered his chosen message key *twice* at the daily ground setting; the
two trigrams were transmitted, and the author states the consequence exactly: "The message key is
encoded twice, resulting in a relation between first and fourth, second and fifth, and third and
sixth character." From 1940 the operator chose a random ground setting, sent it in clear, enciphered
the message key once and sent both, e.g. `WZA UHL`. A worked header is `1230 = 3tle = 1tl = 250 =
WZA UHL = FDJKM ...`: time, part count, length, ground setting, enciphered key, then the clear key
group. The Kriegsmarine variant is heavier: two trigrams chosen from a `Kenngruppenbuch`
(key-indicator plus procedure-indicator), the procedure trigram enciphered at the ground setting to
yield the message key, and *both* trigrams then enciphered through a reciprocal bigram table after
one dummy letter was added at the head and one at the tail, everything in four-letter groups.

**S2272-2** (Enigma machine) supplies the key sheet as an artefact — a Luftwaffe sheet for one day
reads wheel order IV II V, rings 15 23 26, ten plug pairs, a reflector wiring, and **"Indicator
groups: lsa zbw vcj rxn"** — plus the 250-character message limit, a fresh key for every part, and
the German name for the early flaw ("faulty indicator technique").

**What this stage answers.** The fixed procedure put four separable things into the transmitted
string: an unenciphered key-identifying group, an unenciphered start position, an enciphered message
key, and (for the navy) an enciphered indicator pair. Only the body was really secret. A reader
could separate the first two from the message by inspection, and the *relation* in the doubled key
was a mathematical leak that needed no plaintext at all.

## Stage 2 — Cillies and the Herivel tip (08:01–08:04 UTC)

**S2272-3** (John Herivel) sets out the tip and the square. Herivel reasoned in February 1940 that
lazy operators, having set the rings with the rotors already in the machine, might use the position
showing in the windows as the day's first ground setting. Hut 6 collected the first message of the
day from each station and entered its indicator into a grid — first letter as column, second as row,
third in the cell — so that a cluster around the ring setting would show. The reduction is stated
plainly: "narrow the options for the ring settings down from 17,576 to a small set of possibilities,
perhaps 6 to 30". The effect did not appear until 10 May 1940, when David Rees saw a cluster, and a
message of 20 May was read on 22 May — the first since the May procedure change made the sheets
useless. Herivel's own contribution covered ring settings only; wheel order and plugboard still had
to come from elsewhere, and he worked alongside the cillies.

**S2272-4** (Cryptanalysis of the Enigma) gives the cilli taxonomy: `AAA`/`BBB`, keyboard walks
("three keys that stand next to each other or diagonally"), four-letter names and German obscenities
on the Abwehr net, and the multi-part habit of leaving the rotors where the previous part ended so
that the old end position became the next message key. It also records Rejewski's fixed opening —
"the greater number of messages began with the letters ANX — German for 'to', followed by X as a
spacer" — and the mirror-image habit on the *receiving* side of the same period: message keys
repeated because clerks chose `AAA`, `BBB`, `CCC`, which "allowed Rejewski to solve each of the six
permutations used to encipher the indicator".

**S2272-6** (Sullivan and Weierud 2005) supplies the quantified 1941 case. Their Figure 7 prints
seventeen message settings for 22 August 1941 with key group, indicator pair, start and end position
and operator. The day opens with indicator `BMU`, identical to that day's ring setting. From 14:36 a
chain runs: the message ending at `CGL` is followed by one whose ground setting is `CGL`, ending
`XMS`, followed by `XMS`, `CNH`, `GUD`, `XLY` — six messages in which the previous end position
became the next start. Two operators were "each prone to use the first three letters of" their own
name, and `WAS`, `WER`, `QWE` recur as message keys. Their Appendix B then shows a *pencil and paper*
attack that runs off this practice alone: assume the first indicator is the ring setting and that the
five message starts look like keyboard cillies, and read the day by hand.

## Stage 3 — Cribs from routine openings (08:04–08:07 UTC)

**S2272-5** (Wilcox, NSA) gives the routine-report crib in its purest form: "a shore weather station
in the Bay of Biscay sent out a message every day at 7:00 P.M. which began, 'The weather in the Bay of
Biscay will be. …'", so intercepting that one daily message became a priority. The same appendix
gives the U-boat case (boats back from patrol asked for missed traffic; the retransmissions "were
identical to the previous one", so the analyst looked in the back files for messages with the same
number of letter groups), the two confirmation devices (no letter enciphers to itself; the menu must
have closures or the bombe returns too many stops), and a worked crib, `MARKWORTHXATTACKEDX…`,
dragged until only one alignment survives.

**S2272-9** (Sale, *The Bombe*) shows the same idea as a menu: the routine opening
`SPRUCHNUMMERXEINS` aligned under a ciphertext fragment gives six clicks, and the text explains that
menus were usually too loop-poor, which is why the diagonal board mattered.

**S2272-6** again supplies the lengths and the confirmation test at a real crib: messages "frequently
signed XROEMEINSBERTA", a unit signature that had "already made an appearance 11 times in the month";
fitted against two headers with "no letter crashes in either message"; the resulting menu had "no
closed loops" and produced 3,600 stops for a hill climb. It also records that such signatures vary —
`XGEZXHARTJENSTEINX`, `XHARTJENSTEIN`, `XHARTJENSTEINXHARTJENSTEIN` — and that "some cribs may have a
short lifetime and re-appear days later".

**S2272-10** and **S2272-11** give the strongest routine-opening case of all, the short weather
signal: the met station requested a report; the boat replied in three-wheel mode using the
`Wetterkurzschlüssel`, an eleven-letter code in an always-identical order, "preceded by a single
letter which referenced via a table, the three letter message start setting", that letter being left
unenciphered at the head. Bletchley reconstructed the content from the German met broadcast it had
already broken, so it knew what the boat had keyed in, and had a full-message crib for a three-wheel
configuration. The payoff is dated: after 1 February 1942 the Atlantic cipher was dark for over ten
months; a three-rotor bombe run on 60 combinations took about 17 hours instead of 442; from the
weather signals Hut 8 named "over 12 Atlantic U-boats" on 13 December 1942; a third edition of the
book on 10 March 1943 removed the crib, and sighting reports restored access on 19 March, with 90 of
112 days broken to 30 June.

**How much known text, and how it was confirmed.** A rough summary of the stage: a few dozen letters
of *guessed* text needs a confirmation device before it can program a machine (self-encipherment,
closures, no crashes, language), whereas a few dozen letters of *deduced* text — deduced because the
same content went out on another, already-broken channel — needs none, and was the more valuable
kind.

## Stage 4 — One indicator practice outside the German Enigma line (08:08–08:11 UTC)

**S2272-13** (Type B / PURPLE) documents the Japanese diplomatic head-of-message indicator. The
message indicator "also specified the initial positions of the twenties switches" and was "different
for each message or part of a message", while the plugboard alphabet changed daily. Three properties
were exploited. First, the sixes cipher was a 25-alphabet cycle whose only per-message variation was
the starting point, so 25 permutations were recovered by 10 April 1939. Second, because the daily
plugboard changed, traffic on *one* indicator was too thin — so the analysts built a transform that
made messages sent on different days with the same indicator homologous, "This provided enough
traffic based on the identical settings (6 messages with indicator 59173)". Third, after the break,
Raven found the Japanese "divided the month into three 10-day periods, and, within each period, they
used the keys of the first day, with small, predictable changes". The scale of the work is stated:
120 possible indicators, "one third of the indicator settings had been recovered" by October 1940.

This overlaps deliberately with F2141-9 and F2141-12 (Friedman's "120 different indicators but only
25 different starting points" and "six crucial messages"), and adds the 59173 example, the
homologising transform, the one-third figure and the 10-day key-reuse rule.

**Cross-checks, both non-Enigma.** **S2272-14** (Midway) gives the discriminant confirmed by a
controlled plaintext: the base was told by cable to broadcast in the clear that its water plant had
failed, and within 24 hours a Japanese message said "AF was short on water" — cost, one decoy
broadcast and a day; yield, the identity of a code group without a full break. **S2272-15** and
**S2272-16** (Lorenz) give the clearest case of an indicator that *is* the key: a twelve-letter clear
indicator of German forenames whose initials were the twelve wheel positions, later a `QEP` book
number of which only the last two digits were sent. Two messages of 31 August 1941 shared the
indicator `HQIBPEXEZMUG`, their first seven ciphertext characters were identical, and Tiltman
recovered both plaintexts over ten days from a guessed `SPRUCHNUMMER` opening, yielding "almost 4000
characters of key".

**What this stage answers.** Outside the Enigma line the fixed head group bought the same three
things — a small search (25 starting points), a way to pool sparse traffic (homologous messages), and
a depth (identical indicator) — and it cost a large organised effort over months, not a single
insight.

## Stage 5 — Message-key and indicator re-use, and the references it opened (08:11–08:19 UTC)

*Re-use.* **S2272-16** states the price of a procedure change in one sentence: when the rich
twelve-letter indicator was replaced by the `QEP` book, "only full depths could be recognised — from
identical QEP numbers — which led to a considerable reduction in traffic decrypted"; and it records
that the previous system "allowed the identification of partial depths where two indicators differed
only in one or two wheel positions", and that the twelve-letter indicator's own alphabet used 25
letters for eleven wheels but only 23 for the twelfth, a constraint Tutte turned into the 575/574
period search. **S2272-15** adds the other half: "The message settings should never have been re-used,
but on occasion they were, providing a 'depth'". **S2272-17** (Mavis Batey) gives the smallest possible
crib: a dummy Italian message contained every letter except L, because the operator had held one key
down; from that single absence the key was recovered, and the intelligence helped at Matapan.

*Followed references.* **S2272-7** (Ostwald and Weierud 2017) was reached from S2272-6 and answers the
length question: they re-used an authentic key with a seventeen-letter unit crib and their software
bombe "produces the correct ten Steckers ... within seconds"; they note "It was sufficient to break a
single message a day for a specific net"; and they put the unicity distance of Enigma at "around 23
letters", with ciphertexts "shorter than 20 letters ... virtually unbreakable" and the experimental
turning point "about 24 letters", writing the estimate as H/D with H the log of the key count and D
the plaintext redundancy — a formula this note leaves unevaluated. **S2272-8** (Friederes 2023)
collects the crib vocabulary actually used (spelling-alphabet names such as `anton`, `berta`,
`siegfried`, `toni`, plus routine words `frage`, `keine`, `besonderen`, `ereignisse`) and insists
cribs be longer than trigrams. **S2272-18** (the HistoCrypt 2018 paper on the newly analysed Polish
report) names the allied methods "Cillying" and "Herivelismus" together as "Method Kx", after Knox:
"Cillying assumes that the German operator has chosen a predictable six-letter word like HITLER, or
another predictable sequence like QWERTZ, for the indicator; the first three letters (transmitted in
clear) give a clue to the second three."

*The limits of the whole practice.* **S2272-6** ends with the hardening: by 1945 the key group had been
dropped from the head, the `CY` procedure and intra-day wheel rotation were in use, indicators were
generated by the Enigma itself, "Cillies had vanished", and cribs were harder "because the occurrences
of military units and place names ... were reduced". Their verdict, however, is that the new measures
"offered little increase in security and few problems for Bletchley Park" — the statistical attack
carried on. **S2272-7** explains why a crib and a statistic are different tools: for short texts no
scoring criterion reliably separates the true plaintext from a random one, so a crib is what makes a
short message tractable; for long texts the statistics do the work and the crib is a convenience.
That is the honest answer to the step's question: a fixed opening was worth most exactly where the
message was too short for anything else.

## Stage 6 — The practitioners' categories, and the case against a fixed head (read 08:41–08:47 UTC)

*The dictionary.* **S2272-27** is the Bletchley Park 1944 *Cryptographic Dictionary*, a primary text
formatted by Tony Sale. Its definitions are the most useful single page in this step because they
name the three things a fixed opening can be. **Discriminant**: "A group (or, rarely, two groups),
placed normally in front of the text of a cipher message, indicating — in the case of reciphered
codes — the particular code-book and reciphering key, and/or the cipher procedure, used ... and so
serving to indicate the degree of secrecy of the message or to distinguish one type or section of
traffic from another." **Indicator**: "One or more letter or figure or letter-and-figure groups
(either sent in clear or enciphered on a separate system and placed at the beginning and/or end of a
message, or in the body of it) indicating the key or subtractor used or, in the case of a long
subtractor, the starting-point or starting-point and finishing-point." **Preamble**: "Introductory
part of cipher or code including e.g. call-sign date, time, serial number, number of groups, address,
indicator, etc. either sent in clear before the cipher text, or partly in clear and partly in cipher,
or wholly in cipher either at beginning of text or at some later point." The same dictionary defines
**depth** as aligned groups forming "a 'column'" and has an entry for **cross-cribbing**: "two
versions of the same message, either reciphered with the same tables but differently thrippled, or
reciphered with different tables".

*The case against a head.* **S2272-29** (known-plaintext attack) records what services did once they
understood the risk: "various techniques were used to disguise the beginning and ends of a message,
including Russian copulation — cutting messages in half and sending the second part first — and
adding nonsense padding at both ends", with the "the world wonders" padding incident as the cost of
getting the padding wrong. **S2272-31** (Russian copulation) is the method itself: break the text in
two and invert the order so that "all endings and beginnings ... [are] 'somewhere in the middle'",
with the KL-7 quoted as the machine that let a clerk type a message "as written ... without cutting
the message in half and sending the last part first". **S2272-30** (gardening) is the positive side:
when a crib was missing it could be *caused*, by mining an area so that the enemy would report
`Minen` and the place, and the article is careful that this "is usually not considered a
chosen-plaintext attack ... because the choice was very limited and the cryptanalysts did not care
what the crib was so long as they knew it". Read together, the three say that a fixed opening is a
liability the sending service tries to remove, and that the receiving analyst's cheapest route is a
*source whose content he already knows* rather than a field whose value he can guess.

## Stage 7 — A non-European service that put a state pointer in every message (read 08:35–08:41 UTC)

**S2272-21** is Geoffrey Sinclair's *JN-25 Fact Sheet* (2004), read in the structure, diary and
recovery-table sections. It describes the Imperial Japanese Navy system in the terms the brief asks
for. The body was a code of five-digit groups "divisible by three" disguised by "a book of 5 digit
random numbers, additives"; and "another 5 digit code group was added at a known point in the message
to tell the receiver which pages the random numbers were taken from, this was called the indicator
group or key, it was sent twice in each message to insure against any garbles. The system had a
separate list of random numbers used to disguise the indicator group." Later versions encoded the
position arithmetically (page, line and column folded into the digits) and sent "the end point of the
selected additives ... as a third 5 digit group"; the `E15` layout is given field by field — "a
message begins with the relevant to/from information, a six digit plain text date/time group, a code
group indicating what version of JN-25 is being used and the indicator group repeated twice. The
final three groups of the message are an ending indicator, the last 5 digits of the date time group
and finally a repeat of the version indicator group." So this is a service that did exactly what the
eyes do — a fixed opening field — and mirrored it at the tail.

*What it leaked.* The same source's recovery table (as of 21 Aug 1945) is the sharpest number in this
step: **key additives recovered 999 of 999** for A-5, B-6, B-7 and B-8, **1,000 of 1,000** for E-14,
E-15, E-19 and E-22 — while **text additives** stood at 4,907 of 50,000 for A-5, 45,321 for B-6,
47,590 for B-7, 48,835 for B-8, and 5,800 of 100,000 for D-18. The small table that disguised the
head was recovered completely; the large table that disguised the body was not. Two operator habits
made the head useful: "From the start it is clear many clerks ignored the 'start in the middle of the
message' and 'work through the additive book' orders. When added to the stereotyped openings and
reports this became a way into the code", and "10,000 of the text additives were enough to read 60%
of the messages even when the additive book had 50,000 entries". A third lever was a fixed *pattern*:
in September 1941 it was noticed that the groups announcing an upper-case table "invariably began
with a thrice repeated digit, since these indicators appeared frequently in messages it gave a quicker
way to remove the text additives. The method was called the difference table". And the B version
carried a sum check: "a garble table for number and date groups ... a sum check for the first 3 digits
and also for the last 2 digits", which "proved to be a major weakness once it was recognised, and
recovery of the table was regularly used as the first step in breaking new versions of JN-25". The
volume is in the same source: 22,000 original messages and 70,000 duplicates a month by mid-1943,
11,000 read, 5,100 of them current, with 472 staff.

**S2272-20** (Japanese naval codes) corroborates the design in one line — the additive book's
"starting point ... being embedded in the transmitted message" — and gives the definition that
matters for a code service: "'Breaking' rather than 'solving' a code involves learning enough code
words and indicators so that a message can be read." It also records the pre-war state: JN-25b was
"not more than perhaps 10 per cent broken at the time of the attack, and that primarily in stripping
away its super-encipherment", and that it was the post-Pearl-Harbor rise in traffic that "provided
the cryptographic 'depth' needed to substantially break" the system — depth from volume, not from a
shared opening.

## Stage 8 — Two clear fixed fields, and two failures (read 08:32–08:35 UTC)

*Venona.* **S2272-23** (NSA *Cryptologic Almanac*, "VENONA: An Overview", 3 pp.) gives the decisive
sentence for this step: "Depth isolation was furthered in November 1944 by Genevieve Feinstein, who
figured out that the Soviets were sending groups of key from the one-time pads in the messages in the
clear, and if the same key group was found in the same correct position in two messages, these
messages were in depth." That is a fixed-position *clear* field, equal across messages, and it was
the whole entry: the first message was read in February 1946 and the work ran to 1980. **S2272-22**
(Venona project) supplies the scale: "around 35,000 pages of duplicate key numbers", "approximately
2,200 messages were decrypted and translated", and NKVD decryption rates of 1.8% (1942), 15.0%
(1943), 49.0% (1944), 1.5% (1945), with "under 3,000 ... partially or wholly decrypted" out of "some
hundreds of thousands".

*Two failures.* **S2272-26** (Hollow Nickel) is the counter-case: 207 five-digit groups, "There was
no key for the numbers. The FBI tried for nearly four years", and the cipher fell only when the
defector Reino Häyhänen supplied "the information that it needed to crack the cipher" — a fixed
in-band keygroup (the VIC's) was not by itself enough. **S2272-24** (Zimmermann telegram) is the
*cross-cribbing* case: the same text went by several routes and "another version of the telegram was
transmitted using the more secure two-part diplomatic code 75, which Room 40 had partially
reconstructed", while the older code 13040 was "readable to a fair degree"; the British released the
complete text from the weaker copy without exposing the stronger break, and had to spell `Arizona`
out in syllables "since the word Arizona was not in the German codebook". **S2272-25** (Operation
Vengeance) adds the confirmation route: the itinerary message "was first met with skepticism ... other
MIS linguists in Alaska and Hawaii had also intercepted the same message, confirming its accuracy".

## Stage 9 — The Dutch break of the Japanese Blue Code, and an army code's fixed field (read 08:31–08:32 and 08:44 UTC)

**S2272-19** is Joost Rijneveld's 2013 Radboud thesis on how the Dutch East Indies navy read the
Japanese "`.`" code (the USN's Blue Code) in the late 1930s, built on Nuboer's archived notes. It is
the best-documented *non-European* fixed-opening case read in this step, and it answers the "how much
known text" question with a very small number. Every telegram began with a fixed header: "The address
header always started with 'ate', which is loosely equivalent to 'to'", followed by call signs and
sender, and "Every telegram started with a group of nine digits that uniquely identified each
telegram", the digits carrying sequence number, day and time. The Dutch read those headers for
tactical intelligence before any break — a March 1935 example identifies a training squadron and two
tankers abroad from the headers alone.

The break itself came from two routine telegrams: "the last line of hone 1 of the April 1st telegram
(028101093) and the fourth line of hone 2 of the April 5th telegram (031005173) contained eight
identical symbols", the two lines being the same departure formula with one symbol moved. From that
one overlap Nuboer recovered a nine-column permutation, and "suddenly, groups of symbols started
recurring throughout the ciphertext at a spectacular rate". A second, near-identical pair (a ship
correcting an error) fixed the ten-or-eleven-column recipherment, and a series of Formosa telegrams
"at thirty minute intervals, showing many repetitions" gave the columns. The design details are as
instructive as the break: the reciphered code re-keyed every ninety symbols ("each sequence of ninety
symbols was encrypted using a new copy of the figure"); the figure contained "N-symbols (negation
symbols) ... fields where apparently random symbols were inserted"; each four-symbol code group ended
in a control symbol "found by adding the numerical value of each Kana symbol ..., subtracting one and
converting the value back ... (modulo 44)", so the fourth symbol is derivable from the other three;
and other systems were marked in a corner ("Telegrams written in these codes were marked with Sa and
I symbols in their bottom-right corner"). **S2272-28** (Japanese army and diplomatic codes) adds the
army's version of the same lever: Wilfrid Noyce "had realised that the first letter of the third group
of each message was not random and that other groups were paired in 'doublets'", which with Sgt Joe
Richard's observation that "the system for 2468 changed every three weeks" broke that code; the codes
were known "by their four-figure discriminant numbers"; and a diplomatic low-grade system was named
after its fixed opening — "The LA code was called that because every message began with the letters
LA. It was child's play." The same article records an in-band mode switch: "the code groups 1951 or
5734 indicated that the CTC follows".

## Stage 10 — A primary key instruction, the attacker's account, and four Japanese head systems (third sitting, 08:55–09:36 UTC)

*The primary German instruction.* **S2272-32** is the 1940 naval issue of *Der Schlüssel M —
Verfahren M Allgemein* (D. Dv. Nr. 32/1). It had no text layer; the 17 pages were rendered at 3×
and OCR'd locally; the indicator chapter (paras. 36–50 and 129–146) was read from that OCR, with
the worked example on p. 9 re-read line by line against its own arithmetic (`WEP`/`HFI`/`ULZNU`). Its rules are more explicit than the secondary account
in S2272-1:

- Every message takes **two** three-letter groups from the `Kenngruppenbuch`, the first a
  *Schlüsselkenngruppe* (which key means and key area) and the second a *Verfahrenkenngruppe* (which
  procedure, `M Allgemein`); they are entered on the key sheet as `Buchgruppen` and then enciphered by
  the `Kenngruppenverfahren` to become `Funkkenngruppen` (para. 44–45). **They are not sent in clear.**
- The enciphered groups are placed as the **first and second** groups of the message and, "gleichlautend
  in gleicher Reihenfolge", as the **last but one and last** group (para. 68). The head is therefore
  mirrored at the tail by rule, not by accident.
- The header itself "wird ... zweimal gegeben" — the whole head is sent twice (note to the worked
  example on p. 9).
- The message key is formed by tapping the plain `Verfahrenkenngruppe` at the day setting; the
  example on p. 9 prints `Grundstellung: WEP`, `Spruchschlüssel: XFR (verschlüsselt HFI)`,
  `Kenngruppenbuchstaben: NUZ`, and the resulting message `1755 - 129 - WEP HFI - ULZNU SGEXU ...`.
- Para. 130 bans weak message keys outright: "Es ist verboten, für die Grundstellung und den
  Spruchschlüssel drei gleiche Buchstaben, Wörter, Abkürzungen, ... Buchstaben in alphabetischer
  Reihenfolge oder in Reihenfolge der Tastatur des Schlüssel M zu verwenden." The navy wrote the
  cilli ban into the instruction; the army's cillies survived it (F2272-8, -18).

*The attacker's account.* **S2272-37** (TICOM I-12, Tranow interrogation, 24/25 May 1945) is the
other side of the same practice, against British naval ciphers. Tranow dates the entry to 1933
("we broke into the British operational systems"), says the 1939 change cost about eight days, and
then: "We tackled the INDICATORS, which we broke to a great extent — 40–50% in the North Sea and
Atlantic areas." On the 1941 convoy cipher: "we discovered that you were using the old 5-figure
indicator"; in June 1942 "the same indicating system as for the other Codes was introduced. This gave
us no trouble"; in December 1942 "recypherment of the INDICATORS was reintroduced ... now we came up
against terrible staff troubles ... we had hitherto needed a strength of only 150–200, now we needed
approximately double this number", but "the system in itself did not present any insuperable
difficulties." He also records a fallback: while the indicators were recyphered in 1942, the
Interdepartmental Cypher, read "up to 100%", "gave us an insight into the movements of some of the
heavy units and thus into convoy movements". And in the Soviet book cipher he describes the opposite
design: "The indicators only gave the page and line of the book. The indicator itself was buried
(verborgen) in the text and recyphered by the addition of another number."

**S2272-36** (B-Dienst) supplies the surrounding figures from the British review of security: by
October 1941 there was enough traffic that "one or two messages with overlapping super-enciphered
numbers were required", and "of 100 messages or more, the probability was more than half that two
would not merely overlap but would start at the same point in the number tables"; the Admiralty's
disguised starting-point indicators (January 1940) doubled B-Dienst's workload; and as a rule
B-Dienst "only concentrated on breaking the address portion of the message in order to discover the
location of major battle groups". Its own long signals carried "their first two and last two groups
being repeated indicators".

*The Japanese head systems.* **S2272-33** (TICOM, *History of the Security Section*, vol. 2,
section III.B) describes JAS, the military-attaché system. The key came from a 135,200-letter book in
338 pages; the clerk "must show by an indicator the point in the key book at which he began", and
"the Japanese also indicated (though this was not technically essential but was added as a check on
accuracy) where the encipherment stopped, by another indicator". Indicators were enciphered through
a 26 × 26 chart "each of the cells containing four letters chosen at random"; the serial had its own
10 × 8 chart. Entry came from isologs: a weekly stereotypic Saturday report duplicated in army
systems, and "some eighty messages" to one attaché who had missed the new circular procedure; the
section then recovered "144 overlap pages ... and 21,000 letters of key".

**S2272-34** is the Australian 1946 *Cryptographic Survey Report* on Japanese diplomatic cyphers
(ch. 3 of the ANU edition). Its head designs, in its own words: FUJI's indicator is "a
five-letter group immediately preceding the cypher text, the first three letters being invariably
consonant-vowel-consonant"; "the initial consonant classifies the message as (a) European, (b) Far
Eastern, (c) American, or (d) a Tokyo circular, while the remaining four letters progress in a fixed
self-checking cycle"; HINOKI's is "a five-figure group at the head of the text ... made up of all the
permutations of the groups 02468, 13579, 01234, 56789"; SAKURA is "indicated by the group XXXXX at the
head"; NE's indicators "are systematic, are used in alphabetical order and are repeated at the end of
the text", though "no relation exists between the order of the indicators and corresponding
starting-points"; SOSOS carries the group `SOSOS` at the head and "two figure indicators ... at the
beginning and end"; 10101 begins with the group `10101` and has front and rear figure indicators whose
controls are the 4th–7th figures of the ciphertext. The survey's verdict on indicator systems as a
target is a cost statement: "These were not broken by this section, as the great labour involved
requires either a machine or a very large staff." Its FUJI break used stereotyped beginnings
(Appendix B, missing) and a minimum length: "Messages under seventy cypher groups were not worked
upon if it could be avoided"; a "set of four or five lines was usually sufficient to determine the
width of the key" once the blanking pattern was known.

**S2272-35** (Burke, *New Twists on Old Tales*) adds the JMA/JAS exploitation figure and its caveat:
"the analysts in England were able to exploit a 'depth' of only five messages encrypted on the same
settings (keys) to arrive at their insights into JMA's fundamentals" — reported, not documented there
— and notes that JMA lacked both captured books and "the number and kind of publically available texts
that had served as cribs for the attack on Purple".

*The short-signal format.* **S2272-38** (Rijmenants, *Kurzsignale on German U-boats*) prints the
Beta signal's whole layout: (a) the introduction signal, (b) the `Kenngruppe` trigram
"non-enciphered", (c) the signal groups enciphered, (d) the enciphered signature, (e) "the repeated
non-enciphered Kenngruppe", giving a six-group message `RDF QRLZ ATMG SFPR ODT RDF`. The weather
signal is a fixed field list — `Sp` (message-key identification), `R` (sea area), `BB` (location),
`PPP` (pressure), `A`, `CWZ`, `v`, `DDD`, `K`, `L`, `TMG`, `UUU`, `E` — about 27 letters. This is
the same design as S2272-10/-11, in the practitioner's own format: a clear key group at *both* ends
and a body whose slots are named in advance.

*What this stage answers.* A fixed head was attacked in three distinct ways, and the eyes fit none of
them cleanly. (i) As a *label*, it names the system, and a label may be one constant group — but in
every documented case the label is followed by a varying pointer (`LA` + indicator, `10101` + two
indicators, `50505` + two groups). (ii) As a *pointer*, it is a fixed-length field, enciphered on a
separate small table, and duplicated at the tail; its recovery is the standard first step and its
hardening the standard countermeasure, paid for in staff. (iii) As *text*, it is a stereotyped opening
whose content the analyst can infer, and it is what actually supplied the cribs in the Japanese and
German cases. The eyes' single constant glyph with no second field, no internal check and no tail is
closest to (i) minus the pointer, which no service is documented as using.

## Stage 11 — Heads that are not keys: authenticators, addresses and a live format grammar (fourth sitting, 09:40–09:52 UTC)

*The live grammar.* **S2272-40** (ENIGMA 2000 *Active Station List* v1.3, September 2017, 45 pp.,
text-extracted) is a monitoring group's catalogue of real transmissions, and it prints the head
field by field. The English-language voice station E06: "3f call for 4mins / preamble – 3f DK x2,
2/3f GC x 2. Msg 5F grps, Ends – DK x 2, GC x 2, 00000"; its null message is written `nnn x3 00000`
and runs "for 4 mins". E07 adds "Call, 3f x 3, Number of messages, R2 / Preamble 3/4f ID, 2/3f GC
all x 2", with the message repeated "20 & 40 mins later". The Morse family M03 sends "Call / GC sent
for 3 mins … Rpt of msg single 5 fig grps", and M08a's "Call-up: 3 x 5 figure grps repeated for
3 mins, 1st grp sent 5 times" ends with "First and last 2 grps the same". One remark is a design
detail in the practitioners' own words: "the first 8 figs of TX has NO repeat figs". **S2272-39**
(Wikipedia *Numbers station*) generalises it: the prelude "includes some kind of identifier … for the
station itself, the intended recipient, or both", may use a phrase or a tune, "can also signify the
nature or priority of the message to follow (e.g., it may indicate that no message follows)", "often
repeats for a period before the body", and is followed by "the number of number-groups" or "the page
to be used from the one-time pad".

*The authenticator.* **S2272-41** (Wikipedia *Englandspiel*) documents the SOE practice and its
price: agents were required to insert "two security checks (deliberate errors)"; "the presence of
security checks in messages indicated that the sender was the legitimate agent and was acting under
free will. The absence of security checks represented a vitally-important duress code" — and London
"ignored the absence of the security checks and accepted the messages as genuine" for two years while
the Germans ran the network, at a cost of about fifty agents. Two details are diagnostics of a
sender rather than of a key: one operator closed with "HH" for *Heil Hitler* and the reply came back
"HH", and Leo Marks "sent a Dutch agent … a deliberately garbled message" knowing the German
cryptographers, not an agent, would ask for it again. **S2272-42** (Wikipedia *Winds Code*) is the
other half: a fixed phrase — "Higashi no kaze ame" — "Concealed within the meteorological reports,
and repeated twice", one of three alternatives each naming one adversary; it was set up by an
instruction the U.S. Navy broke, monitored for months, and whether it was ever transmitted "was
argued for decades" on testimony, the NSA concluding in 2008 that it "never reached Washington".

*The machine indicator that travels in clear.* **S2272-43** (Wikipedia *M-209*) states the design
choice in one sentence: "Since the initial key wheel setting is random, it is also necessary to send
those settings to the receiving party; these may also be encrypted using a daily key or transmitted
in the clear." The cost is in the same article: by early 1943 German code-breaking "was able to read
10–30 percent of M-209 messages", and a 1970s ciphertext-only attack needed "at least 2,000–2,500
letters". **S2272-44** (Rijmenants, *One-Time Pad*) gives the reuse arithmetic and the honest list of
unknowns that a depth attack must settle — "Is the one-time pad reused completely or only partially,
and do they start at the same position in both messages?" — and prices Venona as "more than 3,000 KGB
and GRU messages, just because of a distribution error".

*The catalogue with read status.* **S2272-45** (U.S. Army, *European Axis Signal Intelligence in
World War II*, Vol. I: *Synopsis*, 1946, Doc ID 3560861, 147 pp., locally text-extracted) prints per
system the head design and the result. Three entries matter here. (i) A British naval system is
entered "4-FIGURE 2-PART CODE. USED NON-REPETITIVE CIPHER KEY. **NOT READ AFTER 1942 BECAUSE OF
INDICATOR CHANGE**". (ii) The Japanese diplomatic two-letter/four-letter codes each carry a *literal*
two-letter indicator — `LA`, `IJ`, `HE`, `KO`, `IP` — and one entry lists the alternatives: "INDICATOR:
'IJ'. (OTHER INDICATORS: IG, AN, PA, KA)", i.e. the tag is drawn from a small named set, and several
of these systems are marked "READ". (iii) The British and U.S. combined assault codes were
*unenciphered* two-part codes whose head was a pronounceable part-selector — "PRONOUNCEABLE
INDICATORS: ADCO, AGOG, ALBA, AMID, AQUA" and, in the Mediterranean version, "BABY, BANK, BEEF, BIKE,
BOLO" — read extensively on captured books, with `AGOG` "COMPROMISED DURING INVASION OF FRANCE".
Two further designs: Italy 5 has a head where "FIRST GROUP WAS INDICATOR", and France 133 carries a
"5-FIGURE INDICATOR REPEATED AT THE BEGINNING IN REVERSE ORDER". The volume's summary numbers are the
cost side: Combined Naval Cypher No. 3 "read almost 100 per cent … from the end of 1941 through the
middle of 1943", with Allied convoy losses "six times as great"; Card Slidex, Codex, Bomber Code,
Assault Code and the M-94 "read regularly and almost 100 per cent"; M-209 at 10–30%; and SIGABA,
SIGCUM, SIGTOT, SIGSALY and CCM "completely secure".

*What this stage answers.* The three readings of a fixed opening that the 1944 dictionary named are
all attested in live or catalogued practice, and each has a different signature in the text: an
**address** (a call repeated for minutes, then a count — redundant, and *not* the key), an
**authenticator** (a fixed form whose defined variation means "free" or "captured"), and a
**pointer** (a field enciphered on its own small table, doubled, and mirrored at the tail). The eyes
have one constant glyph, no repetition, no defined variation and no tail, so of the three the only
one that survives on structure is the weakest: a label that names the system and nothing else — and
even that class, in every catalogue entry, is followed by a field that varies.

## Found, not read

- **A clean German text of the key instruction.** `schluessel_m.pdf` was OCR'd in this sitting and
  read as S2272-32, but the Fraktur/old-spelling page images defeat the recogniser in places, so the
  German quotations in that row are OCR readings checked against the worked example, not a critical
  edition. A human transcription, or the Heer `Schlüsselanleitung` (a different document from the
  naval `M` procedure read here), would still improve the primary wording.
- **Cryptologia 30(3) 2006, "The Indicators of Japanese Ciphers 2468, 7890, and JN-25A1"** — only the
  publisher's abstract was seen (it dates the breach of the 2468 indicator encryption to February–April
  1943). Paywalled; no body obtained.
- **Yardley, *The American Black Chamber*** — the Internet Archive copies (`americanblackcha00yard`,
  `americanblackcha0000herb`) returned HTTP 401 to the text route again in this sitting; the
  fixed-opening diplomatic case that book contains is still unread.
- **Wikipedia "Naval Cypher" and "Recyphering table"** — no such articles (HTTP 404) on the raw route;
  the British starting-point indicator procedure is therefore known here only at second hand, from
  B-Dienst's and Tranow's descriptions.
- **`DoppelTafeln_2499.pdf`** on the same site (bigram tables) — not read; images.
- **H. Dv. g. 14 English translation** — not located on any public route tried.
- **Welchman, *The Hut Six Story*** — archive.org copies (`hutsixstorybreak00welc`,
  `hutsixstorybreak0000welc`) are access-restricted; no readable copy was obtained. Its crib/menu
  chapter is the obvious next primary for stage 3.
- **Friedman, *Military Cryptanalytics* Part I on indicators** — already credited as S2136-2, so not
  re-read.
- **NSA "German Cipher Machines of World War II"** — `nsa.gov` answered 403 to every route tried.
- **Kahn, *The Codebreakers*** and ***Seizing the Enigma*** — no public text; not obtained.
- **TICOM "European Axis Signal Intelligence"** (the multi-volume series) — still not found under
  that title on archive.org; the *TICOM Archive* item did yield I-12 and the SSA history used here,
  so the gap is narrower but the series itself remains unread.
- **Benson, *The Venona Story* (NSA, 2001, 37 pp.)** — the citation URL on the Venona article
  (`nsa.gov/portals/75/.../venona_story.pdf`) returned a 534-byte HTML page, not a PDF; the three-page
  *Cryptologic Almanac* overview (S2272-23) was read instead.
- **Anttila (Virittaja 1989)** and other lane-2 gated places: unchanged, still gated.
- **Hanyok, *West Wind Clear* (NSA, 2008)** — the monograph behind the *Winds Code* article: no
  archive.org snapshot exists for either the `nsa.gov` or `www.nsa.gov` path (Wayback availability
  API, two queries), and the NSA host answers 403. The Wikipedia article was read instead.
- **USNI, "Pearl Harbor Warning that Never Was" (April 2009)** — HTTP 403, no body.
- **`cryptocellar.org/pubs/`** — the directory index answers 403 even though individual PDFs on the
  same host were fetched in the first sitting; no new bibliography could be enumerated from it.
- **HyperWar, *The Defeat of the Enemy Attack on Shipping*** — the UK index lists it but every path
  tried (`/UN/UK/UK-Defeat/…`) returned 404; the British official narrative remains unread here.
- **Wikipedia "Winds_code" (lower case) and "East_wind_rain"** — 404; only the title-case article
  exists.

## Sources

| ID | Source and sections read (2026-12-07) | What the reading gave |
| --- | --- | --- |
| S2272-1 | [Dirk Rijmenants, *Enigma Message Procedures*](https://web.archive.org/web/2019id_/http://users.telenet.be/d.rijmenants/en/enigmaproc.htm), whole page (Heer/Luftwaffe and Kriegsmarine sections) | Key sheet contents, the clear five-letter `Buchstabenkenngruppe`, the pre-1940 doubled message key with its 1–4/2–5/3–6 relation, the post-1940 clear ground setting plus single enciphered key, a worked header, the naval `Kenngruppenbuch` and bigram-table indicator. |
| S2272-2 | [Wikipedia, *Enigma machine*](https://en.wikipedia.org/wiki/Enigma_machine), "Details"/"Indicator" sections and the key-sheet image caption | A day's Luftwaffe sheet with "Indicator groups: lsa zbw vcj rxn"; the 250-character limit and per-part key; the early procedure named "faulty indicator technique"; total key counts (67 bits; 76 bits with known wiring). |
| S2272-3 | [Wikipedia, *John Herivel*](https://en.wikipedia.org/wiki/John_Herivel), "Herivel tip", "Herivel square", "Recognition" | The prediction, the square's construction, the 17,576-to-"perhaps 6 to 30" reduction, the 10 May 1940 cluster and 22 May decode, Herivel's scope (rings only) and Welchman's estimate of its importance. |
| S2272-4 | [Wikipedia, *Cryptanalysis of the Enigma*](https://en.wikipedia.org/wiki/Cryptanalysis_of_the_Enigma), "Rejewski's characteristics", "Operating shortcomings", "Crib-based decryption", "Zygalski sheet", "Italian naval Enigma" | Cilli taxonomy; the `ANX` fixed opening; repeated clerk-chosen keys enabling Rejewski; preamble fields indexed by the Crib Room; `WEUBYYNULLSEQSNULLNULL` and the `WETTER`/`TEWWER` stecker example; females "about one message in eight" and "about ten females ... required"; Knox's `PERX`→`PERS`→`PERSONALE`. |
| S2272-5 | [Jennifer Wilcox, *Solving the Enigma: History of the Cryptanalytic Bombe* (NSA)](https://archive.org/download/solving_enigma-nsa/solving_enigma_djvu.txt), Appendix I and the naval chapters | The Bay of Biscay 19:00 weather message; the U-boat resupply retransmission practice; the two confirmation tests; a worked crib with one surviving alignment; the captured-key intervals (two months read without bombes). |
| S2272-6 | [Geoff Sullivan and Frode Weierud, *Breaking German Army Ciphers*, Cryptologia 29(3), 2005](http://cryptocellar.org/pubs/bgac.pdf), pp. 193–235 including Figures 3, 7–11 and Appendices A–E | The 22 August 1941 indicator table and chained cillies; the ring-setting reconstruction from the indicator pair; dud-busting over 17,576 positions; the `XROEMEINSBERTA` signature crib and its 3,600 stops; the Kenngruppe confirmed as clear head group; 1943–45 hardening and "Cillies had vanished"; the 789-part/102,622-letter summary with 12 unbroken. |
| S2272-7 | [Olaf Ostwald and Frode Weierud, *Modern Breaking of Enigma Ciphertexts*, Cryptologia 41(5), 2017](https://cryptocellar.org/pubs/enigma-modern-breaking.pdf), §§1–6 | "It was sufficient to break a single message a day"; the seventeen-letter crib recovering ten steckers "within seconds"; unicity distance "around 23 letters", "shorter than 20 ... virtually unbreakable", turning point "about 24"; why no score works on short texts. |
| S2272-8 | [Fabian Friederes, *Breaking Enigma Ciphertext in 2023*](https://cdn.ciphereditor.com/archive/2023/breaking-enigma-ciphertext-in-2023.pdf), §4.2.3 | The crib vocabulary in use (spelling-alphabet names and routine words) and the rule that cribs must be longer than trigrams. |
| S2272-9 | [Tony Sale, *The Bombe* (Virtual Bletchley Park)](https://www.codesandciphers.org.uk/virtualbp/tbombe/tbombe.htm), whole page | A routine opening `SPRUCHNUMMERXEINS` as a menu with six clicks; clicks defined; the loop-poverty problem and the diagonal board's role. |
| S2272-10 | [Tony Sale, *Breaking Shark on the Short Weather Signals*](https://www.codesandciphers.org.uk/virtualbp/navenigma/navenig9.htm), whole page | The weather-signal chain end to end: request, eleven-letter fixed-order code behind one clear index letter, "Archery" reconstruction from the met broadcast, the menu, and the neutral fourth-wheel position. |
| S2272-11 | [uboat.net, *Allied breaking of Naval Enigma*](https://uboat.net/technical/enigma_breaking.htm), whole page | Dated crib history: rotor order changed every two days and a crib run took "under 20 minutes"; weather-signal cribs from Hut 10; 1 Feb 1942 blindness for over ten months; 17 h versus 442 h bombe runs; 13 Dec 1942 positions of over 12 boats; third edition 10 Mar 1943 and re-entry 19 Mar with 90/112 days. |
| S2272-12 | [Wikipedia, *Short Weather Cipher*](https://en.wikipedia.org/wiki/Short_Weather_Cipher) | The short weather cipher as a fixed-form condensation of a whole report, used with naval Enigma. |
| S2272-13 | [Wikipedia, *Type B Cipher Machine*](https://en.wikipedia.org/wiki/Type_B_Cipher_Machine), "Operation", "Weaknesses and cryptanalysis" | The per-message indicator specifying switch order and starts; 25 sixes alphabets recovered by 10 April 1939; six messages on indicator 59173 via a homologising transform; 120 indicators with one third recovered by October 1940; Raven's three 10-day periods with small predictable changes. |
| S2272-14 | [Wikipedia, *Battle of Midway*](https://en.wikipedia.org/wiki/Battle_of_Midway), intelligence section | The water-plant ruse and the "AF is short on water" reply within 24 hours; traffic analysis by call sign, frequency, location. |
| S2272-15 | [Wikipedia, *Lorenz cipher*](https://en.wikipedia.org/wiki/Lorenz_cipher), "Operation" | The clear twelve-letter indicator of forenames giving wheel positions; the `QEP` book and its two transmitted digits; "should never have been re-used ... providing a 'depth'". |
| S2272-16 | [Wikipedia, *Cryptanalysis of the Lorenz cipher*](https://en.wikipedia.org/wiki/Cryptanalysis_of_the_Lorenz_cipher), "Diagnosis", "Testery", "Depths" | The 1.6×10¹⁹ start-position count; partial-depth recognition from indicators differing in one or two positions; the 31 Aug 1941 same-indicator pair and Tiltman's `SPRUCHNUMMER` crib yielding almost 4,000 key characters; the indicator alphabet's 25/23 asymmetry and the 575/574 search; QEP change and "considerable reduction in traffic decrypted"; "formulaic starts" replaced by *quatsch* in August 1942. |
| S2272-17 | [Wikipedia, *Mavis Batey*](https://en.wikipedia.org/wiki/Mavis_Batey), Bletchley section | The dummy Italian message containing every letter but L, and its role before Matapan. |
| S2272-18 | [HistoCrypt 2018 proceedings, the paper on the newly analysed Polish Cipher Bureau report](https://uu.diva-portal.org/smash/get/diva2:1251386/FULLTEXT01.pdf#page=130), pp. 120–134 (only the passages on Cillying, Herivelismus and "Method Kx" were read; the rest of the paper was not) | "Method Kx" naming; Cillying as a predictable six-letter word (HITLER, QWERTZ) whose first three clear letters hint at the enciphered three; Herivelismus as the last-position habit; that these needed no special technology. |

| S2272-19 | [Joost Rijneveld, *How the Dutch broke the Japanese Blue Code in the late 1930s* (BSc thesis, Radboud, July 2013)](https://joostrijneveld.nl/theses/japanesebluecode/20130705_bsc_japanese_blue_code.pdf), abstract, Contents, §§2.3–2.4, 3.1–3.2, 4, 5.1–5.5, 6.2–6.3, 6.5–6.8 | The "ate" address header and nine-digit telegram number; the two-telegram eight-symbol overlap and the nine-column permutation; the 90-symbol re-key; the N-symbol filler fields; the four-symbol group with a mod-44 control symbol; the Sa/I corner marks and the shared scheme across systems. |
| S2272-20 | [Wikipedia, *Japanese naval codes*](https://en.wikipedia.org/wiki/Japanese_naval_codes), lead, "JN-25", "JN-40" | The additive book's starting point "embedded in the transmitted message"; "breaking rather than solving a code involves learning enough code words and indicators"; JN-25b "not more than perhaps 10 per cent broken" at Pearl Harbor, mainly "stripping away its super-encipherment"; depth from traffic volume. |
| S2272-21 | [Geoffrey Sinclair, *JN-25 Fact Sheet* v1.1 (2004), HyperWar](http://www.ibiblio.org/hyperwar/PTO/Magic/JN-25/JN-25.1.html), structure, diary and the 1945 recovery tables | The indicator group "at a known point", sent twice, disguised by a separate key-additive list, encoding page/line/column; the mirrored tail fields; the garble table's sum check; the "thrice repeated digit" difference table; clerks ignoring the random-start order; "10,000 ... enough to read 60%"; key additives 999/999 against text additives as low as 4,907/50,000. |
| S2272-22 | [Wikipedia, *Venona project*](https://en.wikipedia.org/wiki/Venona_project), "Results" and the cryptanalysis sections | 35,000 duplicate pad pages; ~2,200 messages decrypted; NKVD rates 1.8/15.0/49.0/1.5%; "under 3,000" partial or whole out of "some hundreds of thousands"; Trade traffic broken first, then the codebook. |
| S2272-23 | [NSA Center for Cryptologic History, *Cryptologic Almanac 50th Anniversary Series: VENONA: An Overview*](https://web.archive.org/web/20160304100650id_/https://www.nsa.gov/public_info/_files/crypto_almanac_50th/VENONA_An_Overview.pdf), whole 3-page text | Feinstein's November 1944 observation that key groups were sent in the clear at a fixed position, so equal groups in the same position meant depth; the duplicate-page manufacturing error; first message read February 1946. |
| S2272-24 | [Wikipedia, *Zimmermann telegram*](https://en.wikipedia.org/wiki/Zimmermann_telegram), background and decryption sections | The same text under code 13040 and the stronger code 75; 13040 "readable to a fair degree"; the weaker copy released as the complete text; `Arizona` spelled in syllables because it was absent from the codebook. |
| S2272-25 | [Wikipedia, *Operation Vengeance*](https://en.wikipedia.org/wiki/Operation_Vengeance), the intelligence section | The JN-25D itinerary message, its detail, and confirmation by three independent intercepts ("other MIS linguists ... had also intercepted the same message"). |
| S2272-26 | [Wikipedia, *Hollow Nickel Case*](https://en.wikipedia.org/wiki/Hollow_Nickel_Case), background | 207 five-digit groups with no key; nearly four years of FBI work; the break coming from Häyhänen's procedure, not from the numbers. |
| S2272-27 | [Bletchley Park 1944 *Cryptographic Dictionary*, formatted by Tony Sale](https://www.codesandciphers.org.uk/documents/cryptdict/cryptxtt.pdf), entries CRIB, CROSS-CRIBBING, DEPTH, DISCRIMINANT, EN CLAIR, INDICATOR, PREAMBLE (96-page PDF, entries read in the extracted text) | The practitioners' definitions of discriminant, indicator and preamble; depth as a "column"; cross-cribbing as two versions of one message. |
| S2272-28 | [Wikipedia, *Japanese army and diplomatic codes*](https://en.wikipedia.org/wiki/Japanese_army_and_diplomatic_codes), army and diplomatic sections | Noyce's "first letter of the third group ... was not random" and the "doublets"; 2468 changing every three weeks; four-figure discriminants; the LA code's fixed opening; the 1951/5734 CTC switch groups. |
| S2272-29 | [Wikipedia, *Known-plaintext attack*](https://en.wikipedia.org/wiki/Known-plaintext_attack), lead and examples | Bletchley's crib definition; the Qattara officer and `Heil Hitler`; gardening; the Eins catalogue; the note that services disguised heads by Russian copulation and padding. |
| S2272-30 | [Wikipedia, *Gardening (cryptanalysis)*](https://en.wikipedia.org/wiki/Gardening_(cryptanalysis)), whole page | Mining an area to provoke `Minen` reports; the Midway water-plant confirmation; why this is "not considered a chosen-plaintext attack". |
| S2272-31 | [Wikipedia, *Russian copulation*](https://en.wikipedia.org/wiki/Russian_copulation), whole page | Splitting and inverting the text so that beginnings and endings fall "somewhere in the middle"; padding as the alternative; the KL-7 quote. |
| S2272-32 | *Der Schlüssel M — Verfahren M Allgemein*, Oberkommando der Kriegsmarine, Berlin 1940, D. Dv. Nr. 32/1 — [cryptomuseum `files/schluessel_m.pdf`](https://www.cryptomuseum.com/crypto/enigma/files/schluessel_m.pdf), 17 pp., locally OCR'd (`generated/gather_2272/schluessel_ocr_de.txt`); paras. 36–50, 65–69, 129–146 and the worked example on p. 9 | The two `Kenngruppen` (Schlüssel- and Verfahrenkenngruppe), their encipherment into `Funkkenngruppen`, placement as first two **and** last two groups, the doubled header, the message-key derivation from the Verfahrenkenngruppe, the 1940 ban on repeated/alphabetical/keyboard message keys, and the worked `WEP/HFI/ULZNU` example. |
| S2272-33 | [TICOM, *History of the Security Section, Volume Two: The General Cryptanalytic Problems*, section III.B (JAS), Doc ID 6554247](https://archive.org/stream/ticom/SRH-361HistoryOfTheSignalSecurityAgencyVolumeTwoTheGeneralCryptanalyticProblems_djvu.txt), pp. 64–77 of the volume | The 135,200-letter key book and page/row/column indicator; the second, end-of-encipherment indicator added "as a check on accuracy"; the 26 × 26 four-letter-cell indicator chart and 10 × 8 serial chart; entry by isologs (weekly stereotypic report; ~80 circular messages); "144 overlap pages ... 21,000 letters of key". |
| S2272-34 | [Australian Military Forces, *Cryptographic Survey Report of Special Intelligence Section* (Melbourne 1946), ch. 3 "Japanese Diplomatic Cyphers"](https://press-files.anu.edu.au/downloads/press/p255071/pdf/ch034.pdf), Part II §§1–2, Part IV §§1–2 and the cypher notes on NE, SOSOS, 10101, 50505, JAO, HINOKI, SAKURA | FUJI's five-letter head (CVC + region discriminant + self-checking cycle); HINOKI's five-figure head as permutations of digit sets; literal tags `XXXXX`, `9009`, `10101`, `SOSOS`, `50505`; NE's alphabetical indicators repeated at the end; front and rear figure indicators with ciphertext-derived controls; "Indicator Systems ... not broken ... requires either a machine or a very large staff"; the 70-group working minimum. |
| S2272-35 | [Michael Burke, *New Twists on Old Tales, Crypto Triumphs and Political Meddling: Japanese Codes and the Election of 1944*](https://userpages.umbc.edu/~burke/newtwistsonoldtales.pdf), pp. 1–9 of the article (JMA sections) | The "depth of only five messages encrypted on the same settings" reported for the JMA entry; JMA lacked captured books and the public-text cribs that had served PURPLE; the weekly stereotypic report read as isologs. |
| S2272-36 | [Wikipedia, *B-Dienst*](https://en.wikipedia.org/wiki/B-Dienst), lead and the Naval Cypher/Combined Cypher sections | British starting-point indicators read "to a great extent"; "one or two messages with overlapping super-enciphered numbers"; the >50% collision expectation in 100+ messages; disguised indicators doubling workload; address-portion traffic analysis; the German long-signal head/tail repeated indicators. |
| S2272-37 | [TICOM I-12, *Preliminary Interrogation of ORR. Tranow of 4 SKL/III OKM*, Flensburg 24/25 May 1945](https://archive.org/download/ticom/TicomI-12Tranow_djvu.txt), pp. 1–12 of the transcript | Tranow's own account: the 1933 entry, the 8-day recovery after the 1939 change, indicators "broken to a great extent — 40–50%", recognition of the old five-figure indicator, the June 1942 "same indicating system ... gave us no trouble", the December 1942 doubling of staff, the Interdepartmental Cypher fallback, and the Soviet book cipher's *buried* indicator. |
| S2272-38 | [Dirk Rijmenants, *Kurzsignale on German U-boats*](https://www.ciphermachinesandcryptology.com/en/kurzsignale.htm), the Beta-signal and weather-signal sections | The Beta signal's strict format: introduction, non-enciphered `Kenngruppe` trigram, enciphered groups, enciphered signature, then the repeated non-enciphered trigram (`RDF QRLZ ATMG SFPR ODT RDF`); the weather signal's named field layout `Sp R B B P P P A C W Z v D D D K L T M G U U U E`. |
| S2272-39 | [Wikipedia, *Numbers station*](https://en.wikipedia.org/wiki/Numbers_station), "Formats" and "Identification and classification" (raw wikitext, 42,758 bytes) | The prelude as identifier of station and/or recipient; that it "can also signify the nature or priority of the message to follow (e.g., it may indicate that no message follows)"; that it often repeats before the body; that the group count or the pad page is announced after it; that groups are normally repeated. |
| S2272-40 | [ENIGMA 2000, *Active Station List* v1.3 (September 2017), 45 pp.](http://www.signalshed.com/docs/ENIGMA%202000%20Active%20Stations%20List%20V1.3.pdf), the format conventions and the E06/E07/E11/E17/M03/M08a entries | Live format grammar: "3f call for 4mins"; "preamble – 3f DK x2, 2/3f GC x 2"; null message `nnn x3 00000` for four minutes; repeats of the whole message at 20 and 40 minutes; "1st grp sent 5 times"; "First and last 2 grps the same"; "the first 8 figs of TX has NO repeat figs". |
| S2272-41 | [Wikipedia, *Englandspiel*](https://en.wikipedia.org/wiki/Englandspiel), "Bad beginning", "Playing England", "End" (raw wikitext, 24,918 bytes) | SOE's two security checks as deliberate errors; presence means free, absence is "a vitally-important duress code"; London ignored the absence for two years; the "HH" habit and Marks's deliberately garbled message as sender diagnostics. |
| S2272-42 | [Wikipedia, *Winds Code*](https://en.wikipedia.org/wiki/Winds_Code), whole article (raw wikitext, 8,053 bytes) | The fixed phrases "Higashi no kaze ame" / "Nishi no kaze hare" / "Kita no kaze kumori" concealed in routine broadcasts and "repeated twice"; the code set up after an intercepted instruction; the sixty-year dispute over whether it was sent, and the NSA's 2008 conclusion that it never reached Washington. |
| S2272-43 | [Wikipedia, *M-209*](https://en.wikipedia.org/wiki/M-209), "Basic operation" and "Security" (raw wikitext, 19,587 bytes) | "it is also necessary to send those settings to the receiving party; these may also be encrypted using a daily key or transmitted in the clear"; 10–30% of messages read by early 1943; Ritchie's ciphertext-only attack on "at least 2,000–2,500 letters". |
| S2272-44 | [Dirk Rijmenants, *One-Time Pad*](https://www.ciphermachinesandcryptology.com/en/onetimepad.htm), the pad-distribution, reuse and Venona sections (text-extracted, 86,183 chars) | The crib procedure against a reused pad; the open questions a depth attack must settle ("Do they start at the same position in both messages?"); Venona's "more than 3,000" messages recovered "just because of a distribution error". |
| S2272-45 | [U.S. Army, *European Axis Signal Intelligence in World War II*, Vol. I: *Synopsis* (1946), Doc ID 3560861, 147 pp.](https://web.archive.org/web/20170209211310if_/http://m.nsa.gov/news-features/declassified-documents/european-axis-sigint/assets/files/volume_1_synopsis.pdf), the summary chapters and the system-by-system chart (OCR text, sections on UK/US/French/Italian/Japanese systems) | Per-system head designs and read status: "NOT READ AFTER 1942 BECAUSE OF INDICATOR CHANGE"; Japanese `LA`/`IJ`/`HE`/`KO`/`IP` tags with alternative sets; pronounceable part-selectors `ADCO, AGOG, ALBA, AMID, AQUA` and `BABY, BANK, BEEF, BIKE, BOLO`; Italy 5's first-group indicator; France 133's reversed repeated indicator; the read percentages and the "completely secure" list. |

## Information

One hundred and ten rows are printed below. **Twenty-five are counted as information items.** The rest are
*noted, not counted*. The first sitting's nine (**F2272-2, -4, -5, -7, -8, -14, -24, -25 and -34**)
each supply mechanism, chronology or corroboration for a counted row. **F2272-22, -27 and -31** were
demoted in the second sitting (the unicity figure is left to F2272-23's crib length; the Lorenz
alphabet asymmetry and the Midway ruse are illustration rather than the step's question). In this
sitting five more rows are demoted and five promoted, keeping the count at 25. Demoted: **F2272-10**
(the preamble index is now given mechanically by the NU group), **F2272-11** (the `WETTER`/`TEWWER`
mechanics are covered by F2272-13 and -20), **F2272-16** (the clear-`Kenngruppe` confirmation is now
given by the primary instruction, F2272-57), **F2272-32** (the short weather cipher's fixed order
repeats F2272-26's point) and **F2272-33** (the absent-L anecdote is illustration). Promoted:
**F2272-57** (the primary naval rule: enciphered head groups, first two and last two, header twice,
cilli ban), **F2272-58** (JAS's start and end indicators with the recovery scale), **F2272-59** (the
Japanese survey's structured heads and literal tags), **F2272-60** (Tranow's indicator entry and its
staff cost) and **F2272-80** (the NU date-and-number head). Rows **F2272-61 to -79 and -81 to -110** are printed
without being counted, because the cap is full, not because they are weak.

| ID | Source, date read | Excerpt and checkable fact | Why it may matter |
| --- | --- | --- | --- |
| F2272-1 | S2272-1, 2026-12-07 | "The message key is encoded twice, resulting in a relation between first and fourth, second and fifth, and third and sixth character." Pre-1940 Heer/Luftwaffe practice, with the worked pair `GHK` → `XMC FZQ`. | A six-letter head with a *guaranteed internal relation* is a much stronger object than six letters that merely agree; the eyes' agreement has no such relation, which is evidence against a doubled-key head. |
| F2272-2 | S2272-1, 2026-12-07 | From 1940: "Next, he transmits the random start position WZA, the encoded message key UHL and the message." One trigram in clear, one enciphered, one body. | Defines the minimum a real indicator puts on the wire: a clear state reference plus one enciphered value; the eyes show one constant glyph, not a pair. |
| F2272-3 | S2272-1, 2026-12-07 | The `Buchstabenkenngruppe` is the first group and "should not be encrypted with the rest of the message"; its last three letters name the day's key. | A fixed head group that identifies the key is deliberately kept *outside* the encipherment. Any reading of the eyes' first glyph as such a group must explain why it is inside the ciphertext stream. |
| F2272-4 | S2272-1, 2026-12-07 | Kriegsmarine: two trigrams from the `Kenngruppenbuch`, the procedure trigram enciphered at the ground setting, then both trigrams through a reciprocal bigram table with one dummy letter added at the head and one at the tail. | Shows a procedure whose fixed head *is* enciphered key material of known length — a design a shared opening could imitate, at the price of a visible length. |
| F2272-5 | S2272-2, 2026-12-07 | A Luftwaffe day's sheet: "Indicator groups: lsa zbw vcj rxn", four groups for one day; messages limited to 250 characters with a new key per part. | The daily inventory of indicators is small and reused all day, which is why indicator collisions and near-collisions were common enough to be useful. |
| F2272-6 | S2272-3, 2026-12-07 | The Herivel square "would narrow the options for the ring settings down from 17,576 to a small set of possibilities, perhaps 6 to 30, which could be tested individually." | A *procedure* leak, not a cipher leak: it reduced a key component by orders of magnitude from a habit visible in the clear head. |
| F2272-7 | S2272-3, 2026-12-07 | The cluster appeared on 10 May 1940 and "on 22 May a Luftwaffe message sent on 20 May was decoded, the first since the change in procedure". | Dates the moment a fixed-opening habit replaced a broken method; the tip needed a *change in operator behaviour*, not a new cipher weakness. |
| F2272-8 | S2272-4, 2026-12-07 | Cillies included `AAA`, `BBB`, keyboard-adjacent triples, four-letter names and obscenities on the Abwehr net; multi-part messages often reused the previous end position as the next key. | Human-chosen keys make a *shared* opening very likely, and the sharing is systematic, not random. |
| F2272-9 | S2272-4, 2026-12-07 | Rejewski: "we relied on the fact that the greater number of messages began with the letters ANX — German for 'to', followed by X as a spacer". | A documented case where the overwhelming majority of one net's messages began with the same three letters — the closest historical match to the eyes' single shared first glyph. |
| F2272-10 | S2272-4, 2026-12-07 | The preamble carried "the network-identifying discriminant, the time of origin of the message, the callsign of the originating and receiving stations, and the indicator setting", and a Crib Room with indexes of preambles was set up in 1940. | Fixed head material was treated as *metadata with analytic value* and indexed deliberately: a systematic use of a shared opening that requires no break. |
| F2272-11 | S2272-4, 2026-12-07 | `WEUBYYNULLSEQSNULLNULL` = "weather survey 0600"; with the `WETTER` crib and a candidate `TEWWER` the stecker partners are read off directly. | A single routine word at a known place converts a hard search into an almost mechanical check. |
| F2272-12 | S2272-4, 2026-12-07 | Females occur in "about one message in eight"; "About ten females from a day's messages were required for success." | Quantifies the traffic a repeated-structure head needs: roughly ten constrained messages, not one. |
| F2272-13 | S2272-5, 2026-12-07 | "a shore weather station in the Bay of Biscay sent out a message every day at 7:00 P.M. which began, 'The weather in the Bay of Biscay will be. …'"; intercepting that message "became a high priority". | The pure routine-opening crib: the analyst knew the opening because the *source* was routine, not because the cipher leaked. |
| F2272-14 | S2272-5, 2026-12-07 | U-boats asking for missed traffic produced retransmissions; analysts "checked the back files for messages with the same number of letter groups and used them as cribs". | Group count alone can locate a re-used message: a length-based headline for a fixed opening. |
| F2272-15 | S2272-5, 2026-12-07 | Confirmation: a letter cannot encipher to itself, so any crib position with an identity crash is eliminated; and "without these closures the Bombe will find too many hits". | Two independent filters — one absolute, one statistical — are what make a guessed opening usable. |
| F2272-16 | S2272-6, 2026-12-07 | The first break "confirmed our suspicion that the first group is the Kenngruppe and not part of the message text ... This first group is sent in the clear as part of the message." | Direct evidence from a real solved day that the fixed head group is unenciphered metadata — the model to beat when reading the eyes' first glyph. |
| F2272-17 | S2272-6, 2026-12-07 | 22 August 1941: from 14:36 the message ending `CGL` is followed by ground setting `CGL` ending `XMS`, then `XMS`, `CNH`, `GUD`, `XLY` — "a startling sequence of Cillies". | A shared opening arose here from *state carry-over* between messages, producing exactly the pattern of agreement-then-divergence the eyes show. |
| F2272-18 | S2272-6, 2026-12-07 | "two operators, Krüger and Beyer, were each prone to use the first three letters of" their names; `WAS`, `WER`, `QWE` recur; the first indicator of the day equalled the ring setting. | Names and keyboard walks are the documented content of human-chosen keys; if the eyes' head were a cilli, its plaintext should be of this kind. |
| F2272-19 | S2272-6, 2026-12-07 | "All three ring positions can be found using the indicator information in the message preamble"; a dud indicator is resolved by testing "all 17576 wheel positions". | The indicator pair converts a ring-setting search into a consistency check once the body is broken — a *post-break* payoff, in contrast to the pre-break ones. |
| F2272-20 | S2272-6, 2026-12-07 | `XROEMEINSBERTA` "had already made an appearance 11 times in the month"; fitted with "no letter crashes"; the menu had "no closed loops" and gave 3,600 stops for a hill climb; signatures vary (`XGEZXHARTJENSTEINX`, `XHARTJENSTEIN`, …). | A routine fixed text is *nearly* fixed: variants and position changes are normal, which is what makes plaintext, not key, the better explanation for near-identical bodies. |
| F2272-21 | S2272-6, 2026-12-07 | By 1945 the key group was dropped from the head, `CY` and intra-day wheel rotation were used, indicators were machine-generated, "Cillies had vanished", and cribs were harder because unit and place names were reduced — yet the measures "offered little increase in security". | Removing a fixed opening costs the analyst his cheapest lever but does not save a system; conversely, a system *with* such a lever was not thereby broken. |
| F2272-22 | S2272-7, 2026-12-07 | "It was sufficient to break a single message a day for a specific net"; unicity distance "around 23 letters", "shorter than 20 letters are virtually unbreakable", experimental turning point "about 24 letters", written as H/D. | Gives a scale for *how short* a message must be before a fixed opening is the only route; the formula is left unevaluated here. |
| F2272-23 | S2272-7, 2026-12-07 | A seventeen-letter crib `SiegfriedSiegfried` (or `…Toni`): the software bombe "produces the correct ten Steckers ... within seconds". | The cheapest documented break in this step: a few dozen letters of known text plus a machine. |
| F2272-24 | S2272-8, 2026-12-07 | Cribs are drawn "from authentic messages and the spelling alphabet used at the time" — `eins`, `sieben`, `anton`, `berta`, `dora`, `emil`, `fritz`, `siegfried`, `toni`, `wilhelm`, plus `frage`, `keine`, `besonderen`, `ereignisse` — and must be longer than trigrams. | An inventory of what routine German text actually looked like: names and formula words, not literary prose. |
| F2272-25 | S2272-9, 2026-12-07 | The routine opening `SPRUCHNUMMERXEINS` under a ciphertext fragment yields six clicks (constatations) and a usable menu. | The message-number formula was itself the crib: the most routine possible opening is the most reliable. |
| F2272-26 | S2272-10 and S2272-11, 2026-12-07 | The weather-signal crib chain, including "The Weather Code letters were preceded by a single letter which referenced via a table, the three letter message start setting" and the unenciphered head letter (`M` in the worked example). | A real system whose *every* message began with one clear glyph that selected a start state from a table — the closest structural analogue to the eyes found in this step, and a design nobody in the record has proposed for them. |
| F2272-27 | S2272-15 and S2272-16, 2026-12-07 | The twelve-letter clear indicator of forenames gave the twelve wheel positions; its alphabet used "25 letters (excluding J) for 11 of them, but only 23 letters for the twelfth", which Tutte turned into the 575/574 period search. | An indicator's *inventory* can disclose machine parameters: a head field is not only a pointer, it is a fingerprint of the thing it points at. |
| F2272-28 | S2272-16, 2026-12-07 | Partial depths were recognised when "two indicators differed only in one or two wheel positions"; the `QEP` change meant "only full depths could be recognised ... which led to a considerable reduction in traffic decrypted"; "formulaic starts" were replaced by *quatsch* in August 1942. | Gives both the value of near-identical heads (partial depth) and the cost of losing them, in one documented before/after. |
| F2272-29 | S2272-16, 2026-12-07 | 31 August 1941: two messages with the same indicator `HQIBPEXEZMUG`, "The first seven characters of these two ciphertexts were the same"; Tiltman guessed `SPRUCHNUMMER` and recovered both plaintexts over ten days, "almost 4000 characters of key". | The canonical sequence from shared opening to depth to key, with the time cost (ten days) stated. |
| F2272-30 | S2272-13, 2026-12-07 | Type B: the indicator set the stepping order and the twenties starts and differed per message or part; "6 messages with indicator 59173" sufficed after a homologising transform; "one third of the indicator settings had been recovered" by October 1940; Raven found three 10-day periods reusing the first day's keys "with small, predictable changes". | A non-Enigma indicator system with a measured yield, and a documented *key-reuse-with-small-changes* rule — the nearest thing in the record to "same head, small later differences". |
| F2272-31 | S2272-14, 2026-12-07 | Midway's water-plant ruse produced a Japanese message within 24 hours that "AF was short on water". | A discriminant can be confirmed by a controlled plaintext rather than by cryptanalysis: cost one decoy, yield one identification. |
| F2272-32 | S2272-10 and S2272-12, 2026-12-07 | The short weather cipher condensed a whole report "into a short 7-letter message" (Wikipedia's figure) and Sale's account gives eleven letters in a fixed order; the boat sent it in three-wheel mode, and Bletchley had the content from the broken met broadcast. | A whole message of known content, produced by a *reporting routine*, is the strongest crib class in the step; its analogue for the eyes would be a ritual sentence whose text is recoverable outside the cipher. |
| F2272-33 | S2272-17, 2026-12-07 | A dummy Italian message "contained all the letters of the alphabet except L", because the operator held one key down; the absence gave the key. | Sometimes the fixed feature is a *negative*: the absence of one letter in a head is itself the leak. |
| F2272-34 | S2272-18, 2026-12-07 | "Method Kx"; "Cillying assumes that the German operator has chosen a predictable six-letter word like HITLER, or another predictable sequence like QWERTZ, for the indicator; the first three letters (transmitted in clear) give a clue to the second three." | Corroborates F2272-18 from a second, independent literature and names the practice the way the allied services did. |

| F2272-35 | S2272-21, 2026-12-07 | "another 5 digit code group was added at a known point in the message to tell the receiver which pages the random numbers were taken from, this was called the indicator group or key, it was sent twice in each message to insure against any garbles. The system had a separate list of random numbers used to disguise the indicator group." | This is the closest structural precedent in the whole record for reading the eyes' first glyph as a state pointer: position fixed, value a pointer into a key book, field doubled, and the field itself disguised by a small separate list. It also fixes what to look for — a fixed *place* with a varying *value*, not a constant glyph. |
| F2272-36 | S2272-23, 2026-12-07 | "the Soviets were sending groups of key from the one-time pads in the messages in the clear, and if the same key group was found in the same correct position in two messages, these messages were in depth." | The clearest documented case where a fixed-position clear field is the entire break: equality of a field across messages, not a guessed meaning. If the eyes' opening were this kind of field, its value would vary by day or key and agreement would be a *pairwise* event, not a constant. |
| F2272-37 | S2272-19, 2026-12-07 | The April 1 and April 5 telegrams "contained eight identical symbols" in corresponding lines of a departure formula; after the permutation "suddenly, groups of symbols started recurring throughout the ciphertext at a spectacular rate." | Quantifies the minimum in a worked, non-European case: one routine sentence repeated at a routine moment in two messages was enough to recover a nine-column transposition. The routine *content*, not the length, is what made it known. |
| F2272-38 | S2272-27, 2026-12-07 | DISCRIMINANT: "A group (or, rarely, two groups), placed normally in front of the text of a cipher message, indicating ... the particular code-book and reciphering key, and/or the cipher procedure, used." | Names the first of three readings of a shared opening: a label that identifies the system or key sheet, not a state. A label can be constant while the state varies. |
| F2272-39 | S2272-27, 2026-12-07 | INDICATOR: "One or more ... groups (either sent in clear or enciphered on a separate system and placed at the beginning and/or end of a message, or in the body of it) indicating the key or subtractor used or ... the starting-point or starting-point and finishing-point." | Names the second reading and shows the design space: the field may be at either end, may be enciphered on a separate system, and may give both start and finish. |
| F2272-40 | S2272-27, 2026-12-07 | PREAMBLE: "either sent in clear before the cipher text, or partly in clear and partly in cipher, or wholly in cipher either at beginning of text or at some later point." | Names the third reading, in which the opening is ordinary text in a fixed form; a preamble may itself be wholly enciphered, which is exactly the eyes' situation. |
| F2272-41 | S2272-21, 2026-12-07 | The `E15` layout: the message "begins with ... a six digit plain text date/time group, a code group indicating what version of JN-25 is being used and the indicator group repeated twice. The final three groups ... are an ending indicator, the last 5 digits of the date time group and finally a repeat of the version indicator group." | A real fixed head is *mirrored* at the tail. The eyes have no shared closing at all, which is evidence against a JN-25-style indicator design. |
| F2272-42 | S2272-21, 2026-12-07 | Recovery table as of 21 Aug 1945: key additives 999/999 (A-5, B-6, B-7, B-8) and 1,000/1,000 (E-14, E-15, E-19, E-22), against text additives 4,907/50,000 (A-5), 45,321 (B-6), 47,590 (B-7), 48,835 (B-8), 5,800/100,000 (D-18). | The small table that disguised the head was recovered *completely* while the large table that disguised the body often was not: a head field is where a code service is weakest. Any eye reading that makes glyph 66 a disguised indicator must explain why its table would not fall first. |
| F2272-43 | S2272-21, 2026-12-07 | "a garble table for number and date groups ... a sum check for the first 3 digits and also for the last 2 digits ... It proved to be a major weakness once it was recognised, and recovery of the table was regularly used as the first step in breaking new versions." | A checksum on head groups was the standard entry point. This makes "glyph 1 is a check digit for the next few" a first-class structural hypothesis for the eyes, not a curiosity. |
| F2272-44 | S2272-21, 2026-12-07 | "many clerks ignored the 'start in the middle of the message' and 'work through the additive book' orders. When added to the stereotyped openings and reports this became a way into the code"; "10,000 of the text additives were enough to read 60% of the messages even when the additive book had 50,000 entries." | Operator habit plus stereotyped openings collapse the effective key to a small fraction; the cost of a corpus is then a fraction of the key book, which is what makes a fixed opening economically decisive. |
| F2272-45 | S2272-21, 2026-12-07 | The groups announcing an upper-case table "invariably began with a thrice repeated digit ... The method was called the difference table". | A fixed *pattern* (not a fixed value) in a fixed position was the lever; a repeated pattern in a head can be as useful as a repeated value. |
| F2272-46 | S2272-19, 2026-12-07 | "The address header always started with 'ate'" ... "Every telegram started with a group of nine digits that uniquely identified each telegram." | Fixed head fields gave tactical intelligence (who was addressed, when, by whom) with no decryption at all — the "identification before break" payoff in a non-European service. |
| F2272-47 | S2272-19, 2026-12-07 | Re-key every ninety symbols; "N-symbols (negation symbols) ... fields where apparently random symbols were inserted"; four-symbol groups whose fourth symbol is the sum of the other three, "subtracting one ... (modulo 44)"; Sa and I systems "marked ... in their bottom-right corner". | Three design devices worth testing against the eyes: a periodic state reset, random filler in fixed fields, and a derived symbol in every group. The corner mark shows that system labels were placed at the *end* in this service. |
| F2272-48 | S2272-28, 2026-12-07 | Noyce "had realised that the first letter of the third group of each message was not random and that other groups were paired in 'doublets'"; Sgt Richard saw that "the system for 2468 changed every three weeks". | A fixed-position field's non-randomness, plus a fixed period of change, was the entry into an army code. Both are checkable kinds of regularity for any corpus with a shared head. |
| F2272-49 | S2272-28, 2026-12-07 | "The LA code was called that because every message began with the letters LA. It was child's play."; "Many of the Army codes were known to the Allies by their four-figure discriminant numbers."; "the code groups 1951 or 5734 indicated that the CTC follows". | Three ways a head can identify: a literal tag, a numeric label, and an in-band switch that changes how the *following* groups are read. The third is a mode indicator inside the stream. |
| F2272-50 | S2272-26, 2026-12-07 | 207 five-digit groups, "no key for the numbers", "The FBI tried for nearly four years", broken only when Häyhänen supplied "the information that it needed to crack the cipher". | A fixed in-band keygroup plus a memorised procedure resisted four years. A constant head field is not automatically a lever; the *procedure around it* decides. |
| F2272-51 | S2272-24, 2026-12-07 | Same message under 13040 and the stronger code 75; 13040 "readable to a fair degree"; the weaker copy supplied the complete text; `Arizona` spelled in syllables "since the word Arizona was not in the German codebook". | Cross-cribbing: a second copy under a weaker key is a known-plaintext route, and a codebook's *gaps* force a recognisable spelled-out form — both are crib sources independent of the head. |
| F2272-52 | S2272-25, 2026-12-07 | The itinerary message "was first met with skepticism ... other MIS linguists in Alaska and Hawaii had also intercepted the same message, confirming its accuracy". | Independent duplicate intercepts confirmed a reading; repetition across stations is a cheap confirmation device when a single text is doubtful. |
| F2272-53 | S2272-22, 2026-12-07 | 35,000 duplicate pages; ~2,200 messages decrypted; NKVD rates 1.8%, 15.0%, 49.0%, 1.5% for 1942–45; "under 3,000 ... partially or wholly decrypted" of "some hundreds of thousands". | The cost of the only weakness being key reuse: decades of work and a few per cent of traffic, with a peak year at about half. Sets the scale for "how much can a reused state buy". |
| F2272-54 | S2272-27, 2026-12-07 | DEPTH: messages "written under one another so that all the groups ... lie under each other and form a 'column'". CROSS-CRIBBING: "two versions of the same message, either reciphered with the same tables but differently thrippled, or reciphered with different tables". | The eyes' eighteen aligned windows are, in the practitioners' own word, a set of columns; and the cross-cribbing definition covers the case of the same text under two keys. |
| F2272-55 | S2272-29 and S2272-31, 2026-12-07 | "Russian copulation — cutting messages in half and sending the second part first — and adding nonsense padding at both ends"; "The KL-7 ... let a clerk type a message as written ... without cutting the message in half and sending the last part first". | Fixed heads were a known liability with standard countermeasures. A service that leaves a fixed head has chosen not to use them, which is itself information about the designer. |
| F2272-56 | S2272-30, 2026-12-07 | Gardening: mining an area so the enemy reports `Minen` and the place; "the cryptanalysts did not care what the crib was so long as they knew it"; the Midway water-plant confirmation. | The cheapest crib is one the analyst causes or can infer from the world, not one he guesses from the ciphertext; the eyes' analogous route would be text the maker certainly used (game names, lore) rather than a guessed head meaning. |

| F2272-57 | S2272-32, 2026-12-07 | The two enciphered `Funkkenngruppen` are entered "als erste und zweite und gleichlautend in gleicher Reihenfolge als vorletzte und letzte Gruppe" (para. 68; OCR reading checked against the worked example). The same instruction bans repeated, alphabetical and keyboard-order message keys (para. 130). | A real enciphered head is mirrored at the tail *by rule*, and the procedure itself tries to remove human-chosen keys. The eyes have a single constant glyph and no closing — the sharpest structural difference in the record. |
| F2272-58 | S2272-33, 2026-12-07 | "The Japanese also indicated (though this was not technically essential but was added as a check on accuracy) where the encipherment stopped, by another indicator." The same section records "144 overlap pages" and "21,000 letters of key" recovered from isologs. | Even when a closing field was optional, a major service sent one; and the stated yield of head-field recovery is measured in recovered key letters, not messages. |
| F2272-59 | S2272-34, 2026-12-07 | FUJI: "a five-letter group immediately preceding the cypher text, the first three letters being invariably consonant-vowel-consonant ... while the remaining four letters progress in a fixed self-checking cycle"; the first consonant is a region discriminant. HINOKI's head is "made up of all the permutations of the groups 02468, 13579, 01234, 56789". | A documented head can be simultaneously a label, a set of state bits and a check — but it is always a *field* with internal structure, never one bare symbol. |
| F2272-60 | S2272-37, 2026-12-07 | Tranow: "We tackled the INDICATORS, which we broke to a great extent - 40-50% in the North Sea and Atlantic areas"; later, on the convoy cipher, "we discovered that you were using the old 5-figure indicator". | The head field was the attacker's documented entry, with a stated success fraction; the eyes' head is the only visible candidate for such an entry and carries no value. |

| F2272-61 | S2272-32, 2026-12-07 | Worked example, p. 9: "Bei der Abgabe des Funkspruchs wird der Kopf zweimal gegeben" — the whole header is sent twice; the printed message is `1755 - 129 - WEP HFI - ULZNU SGEXU ...`. | A real fixed head is itself redundant (header twice, groups twice). No duplication of any kind is visible in the eyes' nine openings. |
| F2272-62 | S2272-37, 2026-12-07 | December 1942, when indicators were recyphered: "we had hitherto needed a strength of only 150-200, now we needed approximately double this number ... The system in itself did not present any insuperable difficulties." | Hardening a head field cost the attacker staff but not a break: a maker who kept a constant opening may have judged the trade acceptable, which cuts both ways for reading the eyes' opening. |
| F2272-63 | S2272-36, 2026-12-07 | "To strip the super-encipherment from the message, one or two messages with overlapping super-enciphered numbers were required. Of 100 messages or more, the probability was more than half that two would not merely overlap but would start at the same point in the number tables." | Quantifies the traffic a shared start point needs: a handful for a known overlap, about a hundred for a better-than-even chance. |
| F2272-64 | S2272-34, 2026-12-07 | HINOKI: "The indicator is a five-figure group at the head of the text and is made up of all the permutations of the groups 02468, 13579, 01234, 56789." | Even a head that looks random is built from fixed digit sets; its inventory is a fingerprint. A single repeated glyph supplies no such fingerprint. |
| F2272-65 | S2272-34, 2026-12-07 | NE: "the indicators are systematic, are used in alphabetical order and are repeated at the end of the text", but "no relation exists between the order of the indicators and corresponding starting-points". | Predictability in a head is not the same as a state pointer, and again the field is repeated at the end; the survey also says NE was little read because "very little workable depth was available". |
| F2272-66 | S2272-34, 2026-12-07 | "Indicator Systems ... These were not broken by this section, as the great labour involved requires either a machine or a very large staff." | A head field is not automatically a cheap entry: it can cost a machine or a large staff, which is the opposite of the "one lucky glyph" reading. |
| F2272-67 | S2272-37, 2026-12-07 | Soviet book cipher: "The indicators only gave the page and line of the book. The indicator itself was buried (verborgen) in the text and recyphered by the addition of another number." | Indicators need not sit at the head at all. A constant opening could be text while the state pointer sits elsewhere — a reading none of the stage-1 to -5 bodies raised. |
| F2272-68 | S2272-34, 2026-12-07 | FUJI breaking: "Messages under seventy cypher groups were not worked upon if it could be avoided"; once the blanking pattern was known "a set of four or five lines was usually sufficient to determine the width of the key"; the break was "greatly assisted by stereotyped beginnings". | Gives a working minimum in groups and lines, and states that the leverage was the *stereotyped beginning*, not the indicator. |
| F2272-69 | S2272-35, 2026-12-07 | "It is reported that the analysts in England were able to exploit a 'depth' of only five messages encrypted on the same settings (keys) to arrive at their insights into JMA's fundamentals." | The smallest reported message count for a depth entry in this step, but explicitly second-hand ("it is reported"), so recorded as a claim, not a measurement. |
| F2272-70 | S2272-34, 2026-12-07 | LA is "a simple code ... indicated by the letters LA at the beginning of the text"; X code is "indicated by one of the five bigrams IP PA AP AN IK at the commencement of the text". Super-LA's substitution indicator is "written before and after the letter Q", and "a five-figure group giving the data and serial number of the message is placed at the head". | Shows the full tag-plus-pointer design in one system: a constant literal tag, a table selector repeated around an in-text marker, and a dated serial at the head. |
| F2272-71 | S2272-33, 2026-12-07 | JAT "was found to be enciphered by a 10 x 26 square and to use stereotyped message beginnings"; its content was sometimes known (U.S. State Department cryptographic materials) and "with this information analysts were able to secure the correct materials and use them as cribs". JAR, a one-time system, offered "little hope of solution". | Confirms the two-part recipe — a stereotyped opening plus independently known content — and the counter-case: a fixed head does nothing for a one-time system. |
| F2272-72 | S2272-36, 2026-12-07 | The Admiralty attributed the insecurity of Naval Cypher No. 3 partly to "easy classification of messages in Naval Cypher No. 3 due to distinctive call signs"; one-time pads for the Western Approaches "considerably hindered" B-Dienst and "deprived [it] of substantial traffic". | A fixed head field can be exploited for classification alone, without any decryption; removing the structure (one-time pad) worked where recyphering the head only cost staff. |
| F2272-73 | S2272-34, 2026-12-07 | "It is not advisable when constructing codes to have patterns or restrictions ... no alternative groups were ever found in the figure codes"; "A study of Part IV ... will show what invaluable assistance the patterned codes were to us." | The entry into these codes came from the *body's* pattern (parity restrictions), not from any head field; a maker who removes pattern removes that lever whether or not the opening stays fixed. |
| F2272-74 | S2272-35, 2026-12-07 | JAT "was created to avoid placing cribs in the main JMA messages. The texts JAT carried did become an important source of cribs for the Allies who used them for access to JMA." | A deliberate attempt to keep known text out of the main cipher moved the crib into a weaker side channel; segregating text does not destroy the crib, it relocates it. |
| F2272-75 | S2272-33, 2026-12-07 | The pre-war "88" attaché system was solved with "the benefit of the solution by the British ... of the master additive chart used for the encipherment of the indicator, as well as the values of some of the four-digit groups". | The table that disguises the indicator was the first component solved and was shared between services — the same pattern as JN-25's 999/999 key-additive recovery. |
| F2272-76 | S2272-34, 2026-12-07 | BA was compromised "by sending identical messages in two different keys", and later "Tokyo sent out a six-part circular in both BA and GEAM" whose GEAM side was already known; breaking a new message cost "three keys". "Stereotyped starts" again facilitated the fits. | Even a high-grade transposition fell to repeated text across keys and across systems, not to its head; the documented cost is three keys per message. |
| F2272-77 | S2272-34, 2026-12-07 | BA second system: messages in the same key were "examined for a stereotyped beginning which would give possible beginnings for all the other messages" (e.g. `JOR` = *kiden*, "your telegram"); "it proved almost impossible to break a key on one message alone"; and "the key of Block 2 of one indicator might be identical with the key of Block 1 of another" so that "indicators could be linked together". | The repeated opening works only with several same-key messages, and indicator reuse can be *structural* (block overlaps) rather than a repeated value — a form of reuse the eyes' nine bodies could show but have not been tested for. |
| F2272-78 | S2272-34, 2026-12-07 | JBC: "A dummy indicator of the pattern, consonant consonant vowel consonant consonant, stands at the head of the text. There are two true indicators, one at the beginning and one at the end of the text", decyphered with the day of the month and the first ciphertext group as control (worked example: front indicator 68053 from first group 99256 gives starting-point 66052). | The most elaborate head in the step: a *decoy* at the front, two true fields at both ends, and a control derived from the body — the opposite design from a single constant glyph. |
| F2272-79 | S2272-32, 2026-12-07 | "Die letzte Gruppe ist mit den ersten Buchstaben des Füllwortes vierstellig aufzufüllen ... An dem Füllwort kann der Entschlüssler feststellen, ob der Funkspruch bis zum Ende richtig entschlüsselt worden ist" (paras. 80–81, OCR). | A real message carries a known fill word at the *end* as a correctness check — another tail redundancy, and a crib a reader can test without any key. |
| F2272-80 | S2272-34, 2026-12-07 | NU: "The date and serial number of each message were contained in a single five-letter group generally immediately preceding the cypher text", with the first three letters the serial, the fourth the part numbers and the fifth the date and period; this group "often proved of real assistance in the breaking of recyphering tables and in the finding of initial 'fits' in BA". | A five-letter fixed head with named subfields, sitting immediately before the ciphertext, is documented as a direct aid to breaking the body — the closest functional match to the eyes' fixed opening, and it carries date/serial information the eyes' one glyph cannot. |
| F2272-81 | S2272-34, 2026-12-07 | In February 1945 the date-and-number groups were "expanded to two groups by doubling each letter" (e.g. `BZUXT` became `BBZZU UXXRH`), "to diminish the chance of error arising from corruption"; "it was possible to check most bigrams by means of the JBC indicator system which employs the date of origin". | A fixed field was deliberately given *internal redundancy* (every letter doubled) and cross-checked against another field — the opposite of a bare constant cell, and the redundancy is visible as length. |
| F2272-82 | S2272-34, 2026-12-07 | Address codes: "the original number and address always came last, i.e. immediately before the cypher text"; "the primary addressee was normally indicated at the front, and the remainder at the end of the message"; fillers `SIMO` complete a five-letter group. | A real header is split between front and end by design, and padded to a fixed group length — two structural features the eyes' single leading glyph does not show. |
| F2272-83 | S2272-36, 2026-12-07 | Stencil Subtractor: recovery of the key pages "indicated that a Stencil having windows in a constant position was being used for recyphering"; the stencil was then reconstructed and "a staff of 250 was employed exclusively on this work". | A fixed *pattern* (constant window positions) was as exploitable as a fixed value, at the price of a large staff — a caution that the eyes' regularity may be positional rather than a repeated symbol. |
| F2272-84 | S2272-32, 2026-12-07 | Officer messages: after the two Kenngruppen the key-sheet head takes, in order, "(1) Dringlichkeitszeichen, (2) An- und Unterschriften, (3) das Wort »Offizier« bzw. »Stab«, (4) der ... ausgeschriebene Bezeichnungsbuchstabe als Buchstabenwort, (5) die vierstelligen verschlüsselten Gruppen ..., (6) ein Füllwort mit mindestens vier und nicht mehr als acht Buchstaben" (paras. 85–89, OCR). | A real preamble is a list of named slots of defined kinds, wholly enciphered — the strongest textual model for a fixed opening, and one that would leave a visible *slot structure*, not one repeated cell. |
| F2272-85 | S2272-38, 2026-12-07 | Beta signal: "a. The introduction signal (beta beta) b. The Kenngruppe trigram, non-enciphered c. All signal groups, enciphered d. The signature, enciphered e. The repeated non-enciphered Kenngruppe"; example `RDF QRLZ ATMG SFPR ODT RDF`. The weather signal's fields are named in a fixed order (`Sp R B B P P P A C W Z v D D D K L T M G U U U E`). | The clearest documented practice of a head *and* tail clear key group around a short fixed-format body: the service kept the head deliberately, in clear, because the receiver needed it, and the eyes' nine bodies show neither a clear key group nor a tail copy. |
| F2272-86 | S2272-34, 2026-12-07 | "Although the general rule for setting messages in depth is to break the indicator system, or, if this is not possible, to run all messages through a machine, the structure of the various codes studied by this section made such arduous work unnecessary." | States the practitioners' default: a head field is the *first* target and brute force the fallback; the survey's codes escaped that rule only because their bodies carried parity patterns. |
| F2272-87 | S2272-35, 2026-12-07 | "Ironically, the many complex safeguards built into JMA had led to the first major British entries into the system. Because JMA asked too much of code clerks there were critical errors as they employed shortcuts." The clerk was required to pick a random start "so that there would be no telling repeats of the keys". | The pre-break leak was *operator error produced by a heavy procedure*, not the head field; and the designers explicitly forbade repeated starts, which is the opposite of a constant opening. |
| F2272-88 | S2272-34, 2026-12-07 | The only FUJI keys broken before February 1942 "had been obtained from short messages the contents of which were known or presumed (e.g. messages reporting the departure of such ships as the Queen Elizabeth or Queen Mary from Sydney Harbour)". | A concrete minimum in practice: the useful cribs were *short messages whose content was independently known*, not long texts and not the head field. |
| F2272-89 | S2272-34, 2026-12-07 | SOSOS: "The total traffic received before the cypher was discontinued gave a maximum depth of only five, which was however sufficient to portray the restrictions on the first two figures of the code-groups." The devices for breaking additives were "stereotyped starts and ends, fillers, the restrictions on the codes, and ... the actual sense". | A second documented depth of five (after F2272-69), and a list of the levers in the practitioners' order: starts and ends first, then fillers, then code restrictions. |
| F2272-90 | S2272-34, 2026-12-07 | JAO: the message number at the head is "encoded in the following way: the number is divided into pairs from the beginning, each pair being made into a self-checking, four-figure group by the addition of its complement (e.g. 24 becomes 2486)"; "The last code group of a message must be either 6300 (tsuzuki) or 0940 (owari)". | Self-checking head groups and a mandatory final group give a reader two independent correctness tests without any key — the kind of structure a designed fixed opening carries and the eyes do not. |
| F2272-91 | S2272-34, 2026-12-07 | BA: "The keys for the blocks are given by a five-letter indicator located at the end of the text. The first letter of the indicator is one of the consonants B, C, D, F, G, the second a vowel ..., the third one of the consonants N through Z, and the last two progress in sets of five according to a fixed cycle." Each indicator maps to a key number, and successive blocks use successive keys. The ten nulls in the first system "spell[] out the originator's name, rank and post in English". | An indicator at the *tail* with a rigid internal grammar and a chained key schedule, plus a hidden name spelled in the nulls: two structures (fixed classes, embedded text) the eyes' single glyph could not carry. |
| F2272-92 | S2272-35, 2026-12-07 | "With each alteration came an intelligence pause." The Japanese planned to alter the main key book every six months and the 26 x 26 conversion square every ten days; "by February 1943, there had been six major versions of JMA and by 1945 there had been ten"; after a code or key-book change "weeks went by before even partial message reading became possible". Purple and J-19, read in parallel, compensated. | Quantifies the defender's countermeasure cycle and the attacker's recovery time, and shows why a service tolerates a fixed head: changing the whole system costs weeks of its own traffic's security, while changing only the head cost B-Dienst staff (F2272-62). |
| F2272-93 | S2272-33, 2026-12-07 | "By October 1942 it was agreed that the two sections divide the work of recovering the key book, each section being responsible for the recovery of one-half of the total number of pages ... GCCS contributed more in the way of original entry into the system, and the SSA more in the enormous number of keys and sequences." A named officer "was in charge of indicator research from October 1942 to 1943". | A major service ran *dedicated indicator research* as a staff function and divided key-book recovery by pages: the head field is a production line, not a lucky guess. |
| F2272-94 | S2272-34, 2026-12-07 | CA is "indicated by CA at the head of the text"; YO "indicated by YO at the head of the text"; LA "indicated by the letters LA at the beginning"; X by one of the bigrams IP, PA, AP, AN, IK. CA and YO could be sent unenciphered. | A family of low-grade codes each identified by a literal two-letter prefix, sometimes with no cipher at all: the closest documented analogue of a constant first glyph as a *label*, and it names a codebook, not a state. |
| F2272-95 | S2272-34, 2026-12-07 | Appendix B: "Stockholm sent many spy reports which almost invariably began with some variation of 'chōhōsha hōkoku [date] sa no tōri'"; "Tokyo circulars very often began with 'kokusai jōhō'"; circulars "could usually be relied upon to finish with a formula listing addresses". | The most direct evidence for a *preamble with variants*: a routine opening that is nearly, not exactly, fixed, plus a formulaic ending — the pattern I2272-1 predicts for the eyes if the shared cells are ordinary text. |
| F2272-96 | S2272-34, 2026-12-07 | GEAM: "The indicator is the group of alternating letters (e.g. BKBKB) following the date and number group. These letters ... indicate the horizontal row order and vertical column order ... in the 13 x 13 transposition block"; the same keys "determine the positions of the nine blanks". | The indicator is both a visible alternating pattern and a two-part key selector, placed immediately after another fixed head group — a layered head with internal grammar and a body effect. |
| F2272-97 | S2272-33, 2026-12-07 | With 120 indicators a day and "all the thousand or more messages on hand there were but a mere baker's half dozen or so cases in which there were two messages on the same day and in the same indicator. More than two had never been found"; a method needing "at least 20 to 25 messages, all in the same indicator and on the same day, would be necessary" and was "a perfectly hopeless expectation". The homologising transform reduced six cross-day messages in indicator 59173 to one base, and "in four of these six crucial messages only fragments of plain text had been reconstructed". | Quantifies the traffic a real indicator system actually produced: same-indicator pairs were rare, so the entry came from a cross-day transform and six messages with fragmentary plaintext — not from one lucky head. |
| F2272-98 | S2272-33, 2026-12-07 | Of the six 59173 messages "only two ... had been reconstructed" completely and four partially, but the data "yield[ed] distribution tables, which ... disclosed here and there the presence of repeated sequences. This, coming on 20 September 1940 at about 1400 hours, was the very first indication that a successful attack might be possible"; "by 27 September 1940, just one week later, the work had progres[sed]". | The minimum that started a machine break: two complete messages and four fragments, then one week of concentrated work — a concrete scale for "how much known text" when the indicator is reused across days. |

| F2272-99 | S2272-39, 2026-12-07 | The prelude "includes some kind of identifier" for "the station itself, the intended recipient, or both", "can also signify the nature or priority of the message to follow (e.g., it may indicate that no message follows)", and "often repeats for a period before the body". The group count or "the page to be used from the one-time pad" follows it. | The cleanest modern case of a head that is pure addressing plus, at most, one bit — and the one-bit field is *defined* by its variation. A constant opening of this class would be a station's call sign, which names the sender and carries nothing about the message. |
| F2272-100 | S2272-40, 2026-12-07 | E06: "3f call for 4mins / preamble – 3f DK x2, 2/3f GC x 2. Msg 5F grps, Ends – DK x 2, GC x 2, 00000"; the null message is `nnn x3 00000` sent "for 4 mins". | A real head is repeated for minutes and its fields are each sent twice, with a null message that is recognisable from its format alone. The eyes show no repetition of any kind, which makes the "address" reading hard to sustain on the text as published. |
| F2272-101 | S2272-40, 2026-12-07 | M08a: "Call-up: 3 x 5 figure grps repeated for 3 mins, 1st grp sent 5 times"; M03: "Call / GC sent for 3 mins … Rpt of msg single 5 fig grps"; M08a also notes "First and last 2 grps the same". | Head mirrored at tail appears again, this time in live monitored traffic rather than a service regulation: the duplication norm holds across every period and service the record has touched. |
| F2272-102 | S2272-40, 2026-12-07 | E06 remark: "Note that the first 8 figs of TX has NO repeat figs." | Duplication is a *choice per field*: the service repeated the key/date group and the count, and deliberately left one field un-repeated. So "no repetition" can be a design decision; but it is then a decision someone recorded, and the eyes have no record of a format at all. |
| F2272-103 | S2272-41, 2026-12-07 | "The presence of security checks in messages indicated that the sender was the legitimate agent and was acting under free will. The absence of security checks represented a vitally-important duress code"; London "ignored the absence of the security checks"; about fifty agents were lost. | A fixed element of a message can be an *authenticator* whose information is in its defined variation. It also shows the failure mode: an authenticator that the receiver does not read is worth nothing, so the value of a fixed opening depends on a checking procedure on the receiving side. |
| F2272-104 | S2272-42, 2026-12-07 | "Concealed within the meteorological reports, and repeated twice, would be 'East wind rain' … 'West wind clear' … 'North wind cloudy'", each naming one adversary; the dispute over whether it was ever sent lasted decades and the NSA concluded in 2008 that it "never reached Washington". | A fixed sentence hidden inside routine traffic can carry exactly one pre-arranged bit, and "repeated twice" is again the norm. It also shows the epistemics: a fixed opening's meaning is only as good as the record of its transmission. |
| F2272-105 | S2272-43, 2026-12-07 | "Since the initial key wheel setting is random, it is also necessary to send those settings to the receiving party; these may also be encrypted using a daily key or transmitted in the clear." German reading of M-209 traffic: 10–30% by early 1943. | A machine indicator can legitimately travel in clear; the cost is a read fraction, not a catastrophe. This is the middle case between Enigma's enciphered key and Venona's clear key groups, and it is the case a "clear head" reading of the eyes would have to resemble. |
| F2272-106 | S2272-43, 2026-12-07 | Ritchie's 1970s ciphertext-only attack on the M-209 "could solve messages of at least 2,000–2,500 letters". | Puts the other end of the length scale beside F2272-23's seventeen-letter crib: with a known opening a few dozen letters suffice, without one a few thousand are needed. Both numbers are left as printed. |
| F2272-107 | S2272-45, 2026-12-07 | Entry for a British naval system: "4-FIGURE 2-PART CODE. USED NON-REPETITIVE CIPHER KEY. NOT READ AFTER 1942 BECAUSE OF INDICATOR CHANGE." | The one-line counterfactual the step needed: changing the indicator practice alone ended the Axis read of that system. A maker who keeps a constant head has chosen *not* to take that free measure. |
| F2272-108 | S2272-45, 2026-12-07 | Japanese diplomatic two-letter/four-letter codes: "INDICATOR WAS 'LA'"; "INDICATOR: 'HE'. USED AS SPELLER"; "INDICATOR GROUP: 'IP'"; "INDICATOR GROUP: 'KO'"; and one entry gives the alternatives: "INDICATOR: 'IJ'. (OTHER INDICATORS: IG, AN, PA, KA)". Several of these are marked READ. | Literal head tags are real, and they name a code or a variant — but the tag comes from a small *named inventory*, so nine messages from such a system would often show more than one value, and reading still required the codebook. A constant glyph with no inventory is not this design. |
| F2272-109 | S2272-45, 2026-12-07 | Combined assault codes: "2-LETTER 2-PART CODE, UNENCIPHERED. 4-LETTER PRONOUNCEABLE INDICATORS: ADCO, AGOG, ALBA, AMID, AQUA"; the Mediterranean version uses "BABY, BANK, BEEF, BIKE, BOLO". Results: "ALBA, AMID, AQUA READ EXTENSIVELY", "AGOG COMPROMISED DURING INVASION OF FRANCE". Contrast in the same volume: Combined Naval Cypher No. 3 "read almost 100 per cent … the end of 1941 through the middle of 1943", M-94 and the low-grade Army codes "almost 100 per cent", M-209 10–30%, and SIGABA, SIGCUM, SIGTOT, SIGSALY, CCM "completely secure". | A pronounceable-word head is a *label*, memorisable and printable, and it was used in an unenciphered code — the head was not the secret; the book was. It also gives the record its first per-system read percentages in one place, which is what "what did the head buy" ultimately means. |
| F2272-110 | S2272-45, 2026-12-07 | Italy 5: "5-FIGURE 1-PART CODE … FIRST GROUP WAS INDICATOR"; France 133: "5-FIGURE INDICATOR REPEATED AT THE BEGINNING IN REVERSE ORDER"; France 129: "GROUP 1 WAS MESSAGE NUMBER; GROUP 2 GAVE NUMBER OF GROUPS: AND THE LAST GROUP WAS THE INDICATOR GROUP". | Head position, length and duplication differ wildly between services — front, tail, both, reversed — but in every entry the field is a *group* of several characters with an internal role, never a single symbol. The eyes' one cell fits none of these layouts. |

## Ideas

None was tested. Costs are rough implementation estimates for a first controlled comparison.

| ID | Origin | Prediction for the published framing | Later test and cost |
| --- | --- | --- | --- |
| I2272-1 | Own reasoning from F2272-9, F2272-17, F2272-20 and F2272-30 | If the shared opening is a *routine text* rather than a key field, then the nine bodies' agreement is ordinary equal plaintext, and later windows should show the signature of routine prose with variants: near-agreement at scattered cells, differences that look like abbreviations or substitutions of one word, and no relation between the agreeing cells inside a single window. If instead it is a key field, agreement should be confined to the head and the rest should behave like unrelated ciphertext at the same positions. | Take the published agreement pattern of the nine bodies and the eighteen recurring windows, and prespecify two synthetic sources: routine signatures with substitutions (variant text) versus a fixed head with independent bodies. Compare the *within-window* relation structure and the position of near-misses. Cost: 2–3 hours on synthetic packets only; no eye file is read. |
| I2272-2 | Own reasoning from F2272-26 and F2272-27 | If a single leading glyph indexes a table of start states (as the short weather signal's clear head letter did), then the first glyph is not part of the plaintext and the bodies' shared first glyph means a shared *state*, while the label inventory of the head cells should be smaller and more regular than in the body — an indicator-like fingerprint. | Census the distinct labels at the head positions versus the body under the published reading, and compare with synthetic systems that (a) carry a table-index head and (b) begin text immediately. Prespecify the inventory statistic and matched marginals. Cost: 2–3 hours; the census uses only published counts. |
| I2272-3 | Own reasoning from F2272-13, F2272-26 and F2272-32 | If the bodies carry a *routine report* — a ritual sentence or a fixed list in an always-identical order — then its text should be recoverable from the game's own published text or lore, and encoding that candidate under any proposed simple substitution should reproduce the agreement cells of the nine bodies far better than a random sentence of the same length. | Assemble candidate routine sentences from the public localisation/lore text only, and score agreement-cell reproduction against length- and letter-frequency-matched random sentences, on synthetic encoders first. Cost: 3–4 hours; needs a frozen candidate list before any comparison. |

| I2272-4 | Own reasoning from F2272-39 and F2272-47 | If a group in the eyes' text ends in a *derived* symbol — the Blue Code's fourth Kana is a modulus sum of the other three — then in any consistent relabelling one residue class of each group's positions should be predictable from the rest of its group, and the eighteen windows should start on group boundaries more often than chance. | Take the published aligned windows, prespecify group lengths 3–6 and the period rule (a single modulus, fixed coefficients), and measure how often a candidate derived position is reproducible across windows against synthetic frames with and without a check symbol. Cost: 3–4 h on synthetic packets first, then published counts only. |
| I2272-5 | Own reasoning from F2272-35, F2272-41 and F2272-42 | If the leading glyph is a disguised state pointer (JN-25 style), the same service should have sent it *twice*: a second field near the end with the same value, and its disguise table should be the smallest and most recoverable part of the system. Prediction: the head value should have an exact counterpart at a fixed tail offset, and the nine heads alone should determine the pointer's disguise table. | Check whether any tail position carries the constancy of position 1 (published counts only), and build a synthetic head-field cipher whose disguise table is drawn from a small set, fitted from head groups alone, to see whether a nine-message corpus is enough. Cost: 2 h. |
| I2272-6 | Own reasoning from F2272-43 and F2272-40 | If the preamble is *wholly enciphered* and its first symbol is a check on the rest (as the JN-25 garble table was the first thing recovered), then the first glyph should be a deterministic function of the next few under some relabelling, and that function should be recoverable from nine heads even with no body broken. Prediction: a search over small moduli and coefficients will find a relation fitting all nine heads far more often than matched random heads. | Synthetic families first: heads with a sum check versus heads of independent symbols, matched marginals and nine-message corpora, scoring by best-fit relation frequency. Cost: 3 h; no eye file is read until a sealed synthetic pass. |
| I2272-7 | Own reasoning from F2272-49 and F2272-50 | If glyph 66 is a *discriminant* (a label naming the system or key sheet, as `LA` did), it should behave as a tag: it should occur only at the heads and nowhere in the bodies, and it should carry no relation to the symbols after it. If instead it is an indicator or check, it should be related to its neighbours or repeated at the tail. | Use only the published position counts: whether glyph 66 ever occurs away from the head decides between "tag" and "field", and a tag reading needs no cipher work at all. Cost: 1 h, published counts only, and it decides nothing until a sealed check exists. |
| I2272-8 | Own reasoning from F2272-56 and F2272-13 | If the eyes' bodies are routine reports, the cheapest crib is text the maker certainly used rather than a guessed head meaning — the game's own published names and lore, or a formula the maker would repeat. Prediction: one candidate sentence from the public localisation, encoded under a simple substitution, should reproduce more agreement cells across the nine bodies than length- and letter-frequency-matched controls. | Freeze a candidate list from public localisation/lore text only, then score agreement-cell reproduction on synthetic encoders first. Cost: 3–4 h, no eye file. |
| I2272-9 | Own reasoning from F2272-57, -58, -59 and -64 | Every documented head that carries a value is a fixed-length *field*: three letters (Kenngruppe), five letters (FUJI/HINOKI/NE), five digits (JN-25, JAS page-row-column), or a pair of fields. A one-cell field is therefore not attested; if the eyes' first cell is an indicator, the boundary of its field should be visible as a fork at a fixed position, and the field should be at least a few cells long. Prediction: the earliest body fork (position 2) would be the field boundary + 1 only if the field were one cell, which no source shows; a longer field predicts a later, fixed boundary and a repeating internal relation. | On the published positions only, tabulate field lengths and fork positions for each documented system, and compare the eyes' fork at 2 against the one-cell prediction; then on synthetic packets, encode a head field of 3 and of 5 cells and measure where the first body divergence falls. Cost: 1 h for the table, 2 h synthetic; no eye file. |
| I2272-10 | Own reasoning from F2272-67 and F2272-39 | If the eyes' fixed opening is *text* rather than a field, then a state pointer, if one exists, may be buried in the body at a fixed offset from a group boundary (as in Tranow's Soviet book cipher), and the head glyph may only name the table. Prediction: under a hypothesised buried position, the head value should predict the buried cell's value across the nine bodies (same table), while under the "head is the pointer" reading the head value should not predict anything later. | Prespecify candidate offsets and group lengths, and compare the two conditional-prediction scores on synthetic systems with a buried pointer versus a head pointer, using nine-message corpora. Cost: 2–3 h synthetic, published counts only thereafter. No eye file. |

| I2272-11 | Own reasoning from F2272-103 and F2272-104 | If the shared opening is an *authenticator* in the SOE sense rather than a key field, then the informative thing is the defined variation, and the eyes' nine bodies should fall into a small inventory of opening variants whose forks at 2, 5, 9, 20 and 24 are *repeated per variant* rather than scattered. Prediction: bodies sharing a fork pattern should share it exactly at those positions and differ elsewhere, which is what a fixed form with a few substituted words looks like, and is not what independent key material looks like. | Build three synthetic nine-body corpora — an authenticator with three variants, a repeated opening of random text, and a fixed head with independent bodies — and compare the *clustering of fork patterns* under a prespecified statistic. Cost: 2 h, synthetic only; published counts read once afterwards. |
| I2272-12 | Own reasoning from F2272-108 and F2272-109 | If the leading glyph is a literal label (as `LA`, `IP`, `KO` were), then it should belong to a *small named inventory*, so a corpus larger than nine should show a few different values in that cell while the bodies stay independent of it; if it is an address or a control, it should instead be constant for a whole net and vary only when the net changes. Prediction: the two readings differ in whether position 1's value changes at all within one corpus. | Take the published position counts and tabulate, for each documented literal-tag system, how many distinct tag values one corpus shows, then compare with a constant-net address on synthetic nine- and thirty-message corpora. Cost: 1 h for the table, 1 h synthetic; no eye file. |

## Time

Start recorded with `date -u` at **2026-12-07 07:53:49 UTC**. Clock checks and checkpoints, all
measured on the wall clock of this never-sleeping Mac:

| Checkpoint | UTC | What was done |
| --- | --- | --- |
| Start | 07:53:49 | clock recorded; repository read for the screen |
| Stage 0 | 07:58:20 | duplicate screen: eighteen grep terms over `IDEAS`, `EYE_FACTS`, `DEV_STATEMENTS`, `GATHER_SHORTLIST` and all 139 `notes/gather/*.md`; the 13 named notes screened explicitly; screen passes |
| Stage 1 | 08:01:10 | Rijmenants procedures and the Enigma-machine key sheet read; one exact procedural step and two quotes recorded |
| Stage 2 | 08:03:40 | Herivel tip and square, the cilli taxonomy, and the 2005 quantified 1941 case read |
| Stage 3 | 08:07:15 | Wilcox appendix, Sale's bombe page, the 2005 signature crib, and the short-weather-signal chain read |
| Stage 4 | 08:11:30 | Type B indicator practice read, with the Midway and Lorenz cross-checks |
| Stage 5 | 08:19:00 | re-use and length references followed (Ostwald–Weierud 2017, Friederes 2023, HistoCrypt 2018), and the 1945 hardening read |
| Last reading sample | **08:21:47** | reading closed (`date -u`) |
| Note written | **08:25:47** | this file, after the quote re-checks below (commit time) |
| Continuation start | 08:28:36 | `date -u` after the session ended early; earlier note and receipts re-read, no source re-opened |
| Stages 9 then 6 | 08:31:00 | Rijneveld's Blue Code thesis first (S2272-19); read order, not section order |
| Stage 8 | 08:32:00 | Venona project and the NSA almanac overview, Hollow Nickel, Zimmermann, Vengeance |
| Stage 7 | 08:35:00 | Japanese naval codes, the JN-25 fact sheet (structure, diary, recovery tables) |
| Stage 6 | 08:41:00 | 1944 Bletchley dictionary, known-plaintext article, gardening, Russian copulation |
| Last reading sample | **08:47:00** | reading closed (`date -u`); nothing was skimmed after this point |
| Continuation written | **08:53:24** | note, pending rows and receipts updated; commit pushed |
| Third sitting start | **08:55:10** | `date -u`; earlier note and receipts re-read, no credited source re-opened |
| Primary instruction OCR'd | 09:01 | 17 pages rendered at 3× and OCR'd locally (Swift/Vision, `generated/gather_2272/ocr.swift`); indicator chapter read |
| Japanese heads | 09:07–09:12 | TICOM SSA history (JAS), the 1946 Australian survey (FUJI/HINOKI/NE/SOSOS/10101), the JMA article |
| Attacker's side | 09:14–09:28 | B-Dienst article, then TICOM I-12 Tranow transcript (indicators 40–50%, staff doubling, buried Soviet indicator) |
| Quote checks and fill-in reads | 09:29–09:36 | FUJI break and 70-group minimum; Tranow's 1939/1942 passages; German paras. 44–45, 68 and the p. 9 example; Purple indicator-reuse passage |
| Last reading sample | **09:36:30** | reading closed (`date -u`); nothing was read after this point |
| Note and receipts written | ~09:39 | this file, pending rows, SESSION3 receipt, budget check, commit `e6a7f768d` |
| Fourth sitting start | **09:39:40** | `date -u`; earlier note, pending rows and the three receipts re-read; no credited source re-opened |
| New bodies | 09:40–09:52 | numbers-station prelude, ENIGMA 2000 station list, Englandspiel security checks, Winds Code, M-209, Rijmenants on re-used pads, and the 1946 Army synopsis volume (147 pp., text-extracted and read in sections) |
| Last reading sample | **09:52:19** | reading closed (`date -u`); nothing was read after this point |
| Note and receipts written | ~10:15 | this file, pending rows, SESSION4 receipt, budget check, commit, push |

**Measured reading: about 26 minutes in the first sitting (07:55–08:21:47), about 18 in the second
(08:28:36–08:47), about 41 in the third (08:55:10–09:36:30) and about 12 in the fourth (09:40–09:52),
so about 97 minutes in all. Writing and quote checking: about 4 minutes in the first sitting, about 6
in the second, about 20 in the third (including the OCR run) and about 20 in the fourth, so about 50
minutes. Total run: about 2 h 20 m (07:53:49–~10:15).**

**The brief's 120-minute reading floor was missed by about 23 minutes, and that is recorded rather
than padded.** Three causes, stated once. (i) The first sitting closed at 08:21 to write up a note
that was already long, and the two later continuations were each given a clock mark (09:43, then a
short extension) rather than the floor itself. (ii) The bodies are fetched once and read at machine
speed, so the wall clock advances far less than a human sitting would; the fourth sitting added
seven bodies in twelve minutes. (iii) Reading was closed at 09:52 rather than padded to the floor by
piling up breadth the brief explicitly discourages ("read fewer sources more deeply"). What the
shortfall means is that no source was read twice and no second, independent pass was made; the
quotations were re-checked against the saved files, so they are accurate, but a slower pass might
have found more.

## Limits and corrections

1. **Reading is not validating.** Twenty-three of the forty-five sources are Wikipedia articles, used
   for procedural facts that the two Cryptologia papers, the NSA pamphlet, Sinclair's HyperWar
   fact sheet, the 1940 German instruction, the two TICOM bodies and Sale's pages corroborate where
   they overlap. Where they do not overlap (the Midway ruse, Matapan, the VIC's FBI history) the
   article is the only body read and the claim is recorded at that strength.
2. **S2272-18 is a partial read**: two passages of one paper inside a long proceedings volume. It is
   counted as a source because it fed F2272-34, and it is marked partial in its row. **S2272-19** is
   partial in a different way: about half the 64-page thesis was read (the chapters on the code, the
   break and the generic permutation-finding; the appendices and the American chapter were not).
3. **Overlap is stated, not hidden.** F2272-30 deliberately repeats the substance of F2141-9/-12 and
   says so; F2272-12 repeats the "ten females" scale already implied by S2141-1's 234-intercept
   worked reconstruction, and gives the explicit per-day figure. In the continuation, F2272-42's
   recovery table is a *new* document but its subject overlaps S2160-4's JN-25 article; F2272-46 and
   -47 overlap S2160-26's "five-digit encoded start" memory, and say so by giving the design rather
   than the recollection.
4. **No number here is computed at an eye parameter.** The unicity formula (H/D), the Lorenz
   start-position product and the JN-25 additive percentages are quoted as the sources print them and
   left unevaluated at anything of the eyes'. The only comparisons drawn are qualitative (a crib of
   "a few dozen letters" against windows of "25–34 glyphs", a doubled 5-digit group against a single
   leading glyph), with no arithmetic performed.
5. **The German key instruction was read only through OCR.** It had no text layer until this sitting
   rendered and recognised the pages; the German quotations from S2272-32 are therefore OCR readings
   checked against the worked example's arithmetic, not a critical edition, and the Fraktur defeats
   the recogniser in places. Benson's *Venona Story* was not obtained (the URL returned HTML); the
   three-page NSA almanac was read in its place.
6. **The strongest facts for and against** now each have at least two independent sources. *For*: a fixed-position indicator
   group was doubled, encoded a book position and was disguised by the smallest table in the system,
   which was recovered 999 of 999 (F2272-35, -42); and a fixed-position *clear* field was the entire
   entry to Venona (F2272-36); and Tranow's service broke British indicators "to a great extent —
   40–50%" and used them as the way into a convoy cipher (F2272-60). *Against*: the German navy
   placed its enciphered head groups at both ends by rule (F2272-57), JAS sent an end indicator as a
   check (F2272-58), the Japanese survey's heads are fields with internal checks or literal tags
   (F2272-59), and the eyes have no shared closing and no second field at all (F2272-41).
7. **Item count and corrections.** The Information table prints 110 rows and counts **25**. The
   eighty-five noted-only rows are named or printed, and the five demotions in the third sitting
   (F2272-10, -11, -16, -32, -33) are stated at the head of that table with the reason; the fourth
   sitting's twelve new rows (F2272-99 to -110) are noted-only because the cap is full. Twelve ideas
   are recorded and none was tested. Forty-five bodies are counted as sources, three of them partial:
   S2272-18 (two passages), S2272-19 (about half the thesis) and S2272-32 (OCR of a Fraktur scan,
   checked against the worked example), plus S2272-45 (OCR of a 147-page typescript, read in the
   summary chapters and the results chart rather than line by line). Kasiski's examination was opened
   and set aside as already covered (S2251 and others) and is listed under "Skimmed, not counted" in
   the receipts, not as a source.
