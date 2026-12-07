# Gather 2280 — The check at the end: what a date-group check carries, and what a message without one loses

Lane 2, step 2280. **Reading only.** `date -u` **2026-12-07 14:37:37 UTC** start. Stage checkpoints are
written to `results/gather_2280_20261207/checkpoints.txt`; the closing figures are in the timing table
at the foot of this note and are taken from `date -u`, not estimated. I read fewer sources more deeply:
nine bodies, five of them in full or near-full. No Eye input file was opened, hashed, searched or
measured; no test, script, score, simulation, fit or key was run; no arithmetic puts 83, 1,027, a
window length or a panel count into a formula, and the two places where such a formula would naturally
go are left unevaluated with their costs (method note M1 and I2280-3).

**Five lines, plain English.** I read nine documents about how real message systems ended a message:
a 1955 NSA glossary, a US diplomatic cipher-machine manual, a British 1944 cryptologic dictionary, a
1977 cryptanalysis textbook, a 1953 US Air Force radio procedure, a 1943 message-centre memorandum, a
2013 Australian history of Japanese diplomatic codebreaking, a 1945 US Coast Guard cryptanalytic unit
history, and Yardley's 1931 memoir. A "date-group check" is a group carrying the day of the month plus
the number of groups sent, counting every group except itself, and it is usually the last group; a
British 1944 dictionary calls the same thing a "check-group" and says it sits at a prearranged point
*or* at regular intervals, counting the groups in front of it, so it never has to count itself.
The sender computes it — in one measured 1943 office a counting clerk outside the code room, after
encipherment — and the receiving desk inspects for it before decrypting, challenging the sender if it
disagrees. What a service lost when the group was absent was not secrecy but the only cheap outside
check: even the maximum-concealment "codress" form keeps the count, so a corpus with no close is not a
stripped codress message but a text with nothing standing outside it.

## The answer in short

**What it carries.** The day of the month and the number of groups transmitted, the count "not
including the date-check group" (F2280-1). In Japanese systems the terminal count was itself
*checked* — "a checked five-figure group" (F2280-14) — and in one German agent circuit the terminal
group carried the enciphering key, "the last digit of this figure group was the only one concerned with
the encipherment" (F2280-22).

**Where it sits.** "Usually the last group of the message" (F2280-1), in a named slot — the
*postamble* — which is by definition **not part of the encrypted text**: "message externals … the
entire heading, the indicators and discriminants, and, if present, the postamble" (F2280-2). But
position is a scheduling choice, not a law, and every document that discusses it says so:

- the British check-group sits "at a pre-arranged point or at regular intervals" (F2280-6);
- the same 1955 book puts the *same* group count "usually … in the preamble" (F2280-1);
- a 1953 procedure sends the count in the prefix when ready and in the **final instructions** when
  not, where "the receiving operator will insert it in the message prefix" (F2280-10);
- the same procedure says the time group "does not appear in the ending of a plaindress message" and
  is "optional in an abbreviated plaindress message" (F2280-12) — an explicit rule *governing* a date
  field at the close;
- the British dictionary allows the whole preamble, "including … number of groups …, either sent in
  clear before the cipher text … or wholly in cipher either at beginning of text or at some later
  point", and an indicator at "the beginning and/or end of a message, or in the body of it", possibly
  giving "the starting-point and finishing-point" (F2280-8);
- and the Japanese systems in one report do all of it: LA, CA, YO, X, HINOKI and even an unidentified
  cipher carry a short **clear head designator** (F2280-15), FUJI puts a checked count at the
  conclusion and its indicator at the head (F2280-14), and BA puts its five-letter *indicator at the
  end of the text* (F2280-16).

The sharpest case is a *pair*. In the interdepartmental recyphering table 10101, "there are two figure
indicators, one at the beginning and one at the end of the text, the front indicator denoting the
starting point and the rear indicator the end-point", each decyphered from the four figures nearest it,
"reading from the end of the text" for the rear one (F2280-16). Start plus length equals end, so the
pair is consistent only if the text is complete: **the tail field is the check on the head field**, and
it is a check on the body's length without ever stating a count. JBC, NE and SOSOS show the same habit
in three different forms — a dummy head indicator plus true indicators at both ends, a systematic
indicator "repeated at the end of the text", and two figure indicators at the beginning and end
(F2280-16). By 1944, in this one service, a message that carried a head indicator and no tail was the
exception.

**Who computes it.** The sender, and usually not the cipher clerk. At Arlington Hall in 1943 the
outgoing trick chief "prepares the word count of the message" *after* the code room returned the
enciphered text (F2280-9). In a machine system the analogue is a key check computed before any
traffic — the M-325's printed "26-30 letter check" beside each day's rotor arrangement verifies the
assembly for the cryptographic date.

**What the receiving office does with it.** "They are immediately time-stamped and inspected for
group count" (F2280-9) — a completeness gate that runs before decryption. On a mismatch the 1953
procedure challenges `INT GR (n)` and the sender must send the true count "and the first character of
each word or group of the text", with an escalation above fifty groups (F2280-11). M-325's deciphering
clerk compares the two copies of the indicator and, "if the two versions differ, try both, and
combinations of letters from both versions" (F2280-5) — a bounded search, not a proof.

**Is it predictable enough to be a crib.** The date half: yes, and cheaply. The Japanese date field
encoded "the final figure only of the date", each digit having separate morning and afternoon letters,
"the precise date normally being clear from the date of transmission" (F2280-17) — an external anchor.
The count half is *derived from the body*, so it is a self-check, not independent text; it becomes a
crib only when the attacker already holds a candidate body, and then it is a decisive one, because a
wrong body gives a wrong count. Three source admissions say so: the British dictionary calls the
Japanese per-group check "primarily designed to check the correctness of the deciphered group, but it
also makes the cryptographer's problem much easier" (F2280-7); a codebuilding note says a "patterned
code not only reduces chances of corruption but also saves a great deal of time … a study of Part IV …
will show what invaluable assistance the patterned codes were to us" (F2280-25 †); and the Coast Guard
unit's own verdict on one system was that it "would have had greater security with the substitution
omitted entirely" (F2280-23).

The strongest measured statement is not an admission but a method: in the FUJI attack, "to be
classified as a 'fit', a column had to contain a high percentage of good groups. Value of groups was
the most important factor in determining a fit" (F2280-19). A "good group" is either a common group or — the second sense in
the British dictionary — "a code group which has the proper limitation and is so known to be not corrupt"
(F2280-6). In a code with limitations, the check *was* the scoring function of the whole attack.

**What a service lost when the group was absent, optional or dropped.** Three losses, all
administrative:

1. *Detection.* The stated purpose is "to assist the communication centers and radio stations involved
   in ascertaining whether any words or groups have been inadvertently lost from the message", plus
   "determining volume of traffic" (F2280-13).
2. *The declaration of absence.* Practice codified absence as a prosign: `GRNC`, "the groups in this
   message have not been counted", which "must be included in messages bearing an accounting symbol
   when groups are not counted" (F2280-10).
3. *Nothing cryptographic, and nothing structural — except one thing.* The count was optional for plain
   language and "Encrypted messages must always indicate a numerical group count" (F2280-13); the fully
   concealed codress form drops the address and keeps the count (F2280-18); and the one part of the
   Sissons report that would describe error handling, "Errors in Encyphering", is **expunged** in the
   deposited copy (F2280-21). The thing actually lost, where a *pair* was the practice, is the second
   control: with only the head indicator the receiver can find where the key starts but not where it
   should stop, so a dropped or added group is invisible until the plaintext fails to make sense
   (F2280-16).

Read against the eyes: a body with a head-only constant and no close is not a codress message with its
fields stripped, because in that form the count is the last thing to go. It is a text with nothing
standing outside it, which is exactly why the record's only crib-like anchors are the relabelled
windows. And one result points the other way: the *high-grade* Japanese variant is the one that adds a
tail — "For this special cypher the normal FUJI indicator is repeated at the conclusion of the cypher
text" — and that variant is the one the report calls "virtually unbreakable" and records as never read
(F2280-20). That is a correlation within one service, not a cause; but it inverts the usual reading of
"no tail" as mere abbreviation.

**The mechanic the brief asked to have named** (I2275-7's rule applied to this corner). How can one
group carry a count that excludes itself? Three documented answers, all trivial once stated: count only
the groups in front of it (F2280-6); count only what lies between the text markers and add the check
group after the count is fixed (F2280-10, -13); or pad the last group so that the count's *remainder*
carries the information instead (M1). No self-reference is required, so a checked terminal group is
mechanically ordinary — which removes the standing objection to reading a constant head run as a
checkable field rather than a label.

**The vocabulary the record was missing.** The standard terms for what the eyes' head run would be, if
it is structural, are *limitation* — "a restriction imposed upon a system … such that certain elements
or characters either do not occur at all, or occur only under certain conditions (e.g., a 5-figure code
using only groups beginning with the digits 0-5; a 5-figure code using only groups whose digits sum to
an even number)" — and, for a short repeated-value group used as a marker, *stutter group* (F2280-28 †).
Three more bear directly on the head: a *stereotype* is "a word, number, phrase, abbreviation, etc.,
which as a result of language habits, has a high probability of occurrence, **especially at the
beginning or ending of a message**"; a *stereolog* is "a set of messages related by the fact that they
contain a stereotype so that part of the underlying plain text is identical throughout the set" — which
is exactly what nine bodies under one head would be; and a *tandem group* is "an immediate repetition
of a plain-code group which serves as a garble check" (F2280-34 †). A check that is *assumed* rather
than known is a *hypothetical key* or *key crib*.

## Stage 0 — duplicate screen

Screened `notes/IDEAS.md`, `notes/EYE_FACTS.md`, `notes/GATHER_SHORTLIST.md` and all 145
`notes/gather/*.md` for `date-check`, `date-group check`, `date-check group`, `check group`,
`check-group`, `date group`, `message key`, `Yardley`, `M-325`, `Basic Cryptologic Glossary`.
Hits: `Yardley` only in 2272's own refusal note; `check group` only in 2160's Barker worksheet
(every-seventh-group checks) and 2272's garble-table row; **no hit at all** for `date-group check`,
`date-check group` or `M-325`.

| Body | Where held | Status |
|---|---|---|
| Barker's check groups every seventh group; garble table with a sum check on number and date groups | 2160 (S2160-40, F2160-45), 2272 (F2272-43) | already covered |
| 1929 US Navy two four-numeral reference groups bracketing the text; the count challenge | 2277 (S2277-13, F2277-26) | already covered |
| Group count in the preamble proved by exposing the body; `ARL`/`SVC`; `CONFIRM CHECK` | 2277 (S2277-20, F2277-18, -35) | already covered |
| WMO head designator "shall be used only once"; three-letter tail modifier | 2277 (S2277-18, F2277-34) | already covered |
| WMO head, ARRL preamble, ACP 124/126/127, AP 1529, 1929 Comm. Inst., Radioman | 2277 | already covered, not re-read |
| Authenticator families; head-only identifiers in traffic analysis | 2275 (S2275-1…52) | already covered |

**What is genuinely new.** Nothing in the record reads a *terminal* check group's contents, the
position rule that puts it last, the self-exclusion mechanic, the tail-repeat as a *grade* marker, the
remainder mechanic, the Coast Guard and Sissons measurement, or the vocabulary of *limitation*. Ten
unread bodies are counted below.

## Stage 1 — the definition

Route 1, the Wayback copy of the NSA FOLDER_234 PDF: **succeeded first try**
(`web.archive.org/web/20261004073114id_/…/41761109080025.pdf`, 44 pp, 3,142,072 B). The document is
not a Friedman typescript but the NSA Office of Training's *Basic Cryptologic Glossary*, dated
**7 October 1955**, REF ID A64719, declassified 2014, and it is *prescriptive*: the Letter of
Promulgation, signed by Lieutenant General Ralph J. Canine, Director, calls it "the first of a series
of prescriptive cryptologic glossaries designed to help standardize cryptologic terminology". Route 2
(an archive.org full-text copy) was not needed as a body; it was used instead to measure attestation
(M2). Route 3 (another Friedman folder copy) was not needed.

Adjacent entries carry most of the answer and are cheaper than any procedure: *postamble*,
*message externals*, *nontextual*, *group count*, *padding*, *limitation*, *stutter group*,
*garble check*, *hypothetical key*, *indicator*, *discriminant*.

## Stage 2 — procedures that specify a terminal group

Three of different kinds. **M-325(T)** (S2280-2): the message indicator "will appear twice in every
message part", immediately before the first and immediately after the last cipher group, with the
system indicator outside both — a *mandated* head-and-tail duplicate, and the deciphering clerk's
correction list is built on comparing the pair (F2280-4, -5). **TO 16-1-110** (S2280-5): the count in
the prefix, mandatory on encrypted traffic, replaceable by `GRNC`, movable to the final instructions,
challenged by `INT GR`, with the ending treated as a named component separated from the text by `BT`
(F2280-10…-13). The **Arlington Hall memorandum** (S2280-6) is the administrative half: who counts,
when, and what the receiving desk does first (F2280-9).

## Stage 3 — worked and measured cases

**Worked (textbook):** MC Part III's indicator-check group (S2280-4) — 40 messages with an indicator
`A1` and an indicator-check `ZO`; reversible digraphs between them gave the Playfair square and with it
the system, and the book states that the reasoning which produced the success was faulty (F2280-24).

**Measured (unit history):** Coast Guard Unit 387 (S2280-10) — a German agent circuit whose head group
"was repeated as the final 5-letter group" and whose date group sat "at the end of the message", its
last digit selecting the key; and a second system where the terminal group, differenced against a text
group, yielded "April 13, but was garbled" (F2280-22, -23).

**Measured (codebooks and attack logs):** the Sissons report — FUJI's terminal checked count and the
"good groups" method (F2280-14, -19); BA's indicator at the end of the text (F2280-16); the head
designator survey (F2280-15); the NU date group (F2280-17); the "stereotyped starts and ends, fillers"
doctrine with the `wo`/`stop` pair differing by one (F2280-19); SOSOS's fillers revealing the code's
value ranges (F2280-25 †); the NE/JBD parity patterns (F2280-25 †).

## Stage 4 — non-US terminal fields

The British 1944 *Cryptographic Dictionary* (S2280-3) supplies the definition (check-group at a
pre-arranged point or regular intervals, counting groups in front; the Japanese per-group linear check;
`TAIL` as filler; `DUMMY` "to complete the final group"; date and time groups "often or normally
encoded or enciphered"). The Japanese material in S2280-8 supplies the procedural counterpart at the
level of named systems — head designators, FUJI's terminal count, BA's terminal indicator, SAKURA's
`XXXXX`-at-head-and-figure-check-at-end, SUPER-FUJI's terminal repeat (F2280-15, -16, -20). No British
*procedure* with a closing check was found in the open corpus; the British records that would carry one
are the HW files, which are not online. That is a dated negative, not a gap in the reading.

## Stage 5 — references followed

Sissons: NU, the FUJI attack, BA, the "Starts and Ends" appendix, SUPER-FUJI, "Code-Building", the
recyphering-table patterning. MC Part III: the diagnostic checklist (F2280-24), the indicator
recognition classes and the sum-check example, the floating-indicator date rule. The glossary:
`limitation`, `stutter group`, `garble check`, `hypothetical key`, `message externals`.

## Method notes (not ideas)

- **M1 — the remainder test, stated and not evaluated.** MC Part III uses the group count's remainder
  to find the underlying unit width and the number of nontextual groups: "since there are two
  nontextual groups (the discriminant and indicator), if we deduct 2 from each of the group counts, we
  can show that the messages are 'tailing'" (F2280-24). Its precondition is stated in the same book:
  it is "applicable when the last group has been padded with an indeterminate number of disguised
  nulls necessary to complete the group". Two things follow for the eyes: the test depends on the
  *tail's* padding, and with nine equal-length bodies it is a single congruence rather than a
  distribution, so its power here is low unless a width is fixed independently. **Cost of the
  evaluation: 30 minutes**, and it requires arithmetic at 1,027, which this step does not do.
- **M2 — attestation, measured.** `"date-group check"` in archive.org's full-text index returns 4
  hits, of which one is cryptologic (the glossary) and three are unrelated; `"check group"` with
  `"last group of the message"` returns 1 hit, the same glossary. The term is essentially a
  single-document coinage; practice goes by other names, which is why 2277's two searches failed.

## Refused, failed or closed routes (dated)

| Route | Result |
|---|---|
| `americanblackcha00yard` djvu text (the copy 2272 was refused) | **refused again, 2026-12-07**: "Item not available". Read the `american-black-chamber-ii-watermark` copy instead (S2280-9). |
| NSA `nsa.gov` direct PDF | not attempted; the Wayback copy worked, so 2277's 403 was not re-tested. |
| `"date-group check"` as a web query | DuckDuckGo HTML: "No results found", 2026-12-07. |
| a British or Italian *procedure* with a closing check | not found after four searches of the full-text index; dated negative, see stage 4. |
| Sissons, Part VI.3 "Errors in Encyphering" | **expunged in the source**: "The expungements in this part were made by the NAA on 17 February 1998, pursuant to Australian Archives Act §33(1)(a) and (c)". The one section that would describe error handling and checks is withheld. |
| M-134-C (SIGABA) history | one table heading, "Daily Rotor Assembly and Check Group"; no operating text. Skim only. |

## Found, not read

- *Military Cryptanalytics* Part II interim sections (41752229079148, 41751589079090,
  41751819079101) — tables of contents only; the second section is all polyalphabetic systems.
- *History of Converter M-134-C*, vol. 3 (41768519080763) — one table heading.
- *Cryptologia*, April 1995; *Enigma 2000* issue 68 — surfaced in searches, not opened.
- Sissons Appendices D–K are marked missing in the deposited copy itself; L and Q are present and read.
- NSA, *Net Reconstruction*; the 1958 foreign procedure-sign list — read at 2277, not revisited.

## Skimmed, not counted

- M-134-C vol. 3 (a caption, four minutes).
- MC Part II second section (table of contents, four minutes).
- Arlington Hall exhibits A–F (assignment slips, throughput charts).

## Sources

| # | Link | Date read | What it held |
|---|---|---|---|
| S2280-1 | [NSA, *Basic Cryptologic Glossary*, Office of Training, 7 October 1955, REF ID A64719](https://web.archive.org/web/20261004073114id_/https://www.nsa.gov/Portals/75/documents/news-features/declassified-documents/friedman-documents/publications/FOLDER_234/41761109080025.pdf) (44 pp scan, 3,142,072 B; text extract kept) | 2026-12-07 | Letter of Promulgation; `date-group check`, `postamble`, `message externals`, `nontextual`, `group count`, `padding`, `limitation`, `stutter group`, `garble check`, `hypothetical key`, `indicator`, `discriminant` |
| S2280-2 | [*M-325(T) Manual*](https://web.archive.org/web/20061016162123/http://www.ilord.com/m-325-manual.html) (iLord.com, snapshot 2006-10-16) | 2026-12-07 | Indicator transmitted twice with the system indicator outside both; the 26-30 letter check; the deciphering clerk's correction list; sample message with `GR116` |
| S2280-3 | [GC&CS, *Cryptographic Dictionary*, 20 July 1944, formatted by Tony Sale (2001)](https://archive.org/details/the-bletchley-park-1944-cryptographic-dictionary-formatted-by-tony-sale-c-2001) | 2026-12-07 | `CHECK`, `CHECK-GROUP`, `TAIL`, `DUMMY`, `NON-TEXTUAL`, `PREAMBLE`, `INDICATOR`, `CRIB`, `DEPTH`, `EN CLAIR`, `SIGN-OFF` |
| S2280-4 | [L. D. Callimahos and W. F. Friedman, *Military Cryptanalytics*, Part III, NSA, 1977](https://archive.org/details/nsamilitary-cryptalytics-pt-3-1977) | 2026-12-07 | §74–78: the diagnostic checklist and logging rule; indicator recognition classes; sum-checking and self-summing groups; the 40-message indicator-check example; floating indicators and the date rule; the remainder test; the group-count histogram |
| S2280-5 | [TO 16-1-110, *Radiotelegraph Operation*, Department of the Air Force, 1953](https://archive.org/details/to-16-1-110-radiotelegraph-operation-1953) | 2026-12-07 | §51 group count and counting rules; §§52–58 the ending components; §§60–62 plaindress, abbreviated plaindress and codress item tables; §70 `GR`/`GRNC`/`INT GR`; §88 checking group count |
| S2280-6 | H. E. Redick, 1st Lt. Sig. C., OIC Message Center, *Processing of Outgoing Messages*, memorandum for Mr W. F. Friedman, Arlington Hall Station, 6 October 1943, REF ID A67461 ([archive.org 41733179077241](https://archive.org/details/41733179077241)) | 2026-12-07 | Outgoing and incoming message-centre workflows; who counts and when; the receiving desk's first act |
| S2280-7 | [*Basic Cryptologic Glossary; Draft*](https://archive.org/details/41760959080009) (NSA draft with routing form; same work as S2280-1, counted once, for the comparison only) | 2026-12-07 | No `date-group` entry; `postamble` already mentions date and group count |
| S2280-8 | [D. Ball and K. Tamura (eds), *Breaking Japanese Diplomatic Codes: David Sissons and D Special Section during the Second World War*, ANU E Press, 2013](https://archive.org/details/oapen-20.500.12657-33529) | 2026-12-07 | NU date-and-number code; the code and cypher survey; FUJI and the "good groups" attack; BA's terminal indicator; SUPER-FUJI; SAKURA; "Starts and Ends"; NE/JBD patterning; "Code-Building"; the expunged section |
| S2280-9 | [H. O. Yardley, *The American Black Chamber* (1931), Rufus A. Long Digital Archive copy](https://archive.org/details/american-black-chamber-ii-watermark) | 2026-12-07 | The ten-letter terminal code word; `en`/`ab` stop confusion; `yu` before `en` |
| S2280-10 | [*History of Coast Guard Unit 387 (Cryptanalytic Unit), 1940–1945*](https://archive.org/details/HistoryOfCoastGuardUnit387) | 2026-12-07 | Circuit 6-A: head group repeated as the final group; date group at the end carrying the key digit; the terminal derivation group yielding a date and exposing a garble; buried preamble groups |

## Information items

Claimed items: **25** (rows marked † are background and are *not* claimed, as the brief requires; F2280-3 was merged into F2280-1 and the number is retired).

| # | Source, place, date | Excerpt | Why it may matter |
|---|---|---|---|
| F2280-1 | S2280-1, entries `date-group check` and `group count`, PDF p. 15/44 and p. 22/44 | "A transmitted group of a message giving the day of the month and the number of groups transmitted, not including the date-check group. When this group is sent, it is usually the last group of the message." — "group count. A number, usually present in the preamble, which indicates the number of groups or words in a designated portion of a message, usually the text." | The brief's term, quoted exactly: both halves of the content, the default position, and the self-exclusion. The second entry puts the *same* field "usually … in the preamble", so position is not intrinsic — the intra-document proof. |
| F2280-2 | S2280-1, entries `postamble` and `message externals`, pp. 31, 22 | "Date and group count and cryptographic indicators are frequently transmitted in the postamble." — "message externals. Those components of a transmitted message which are not encrypted as a part of the message text; specifically, the entire heading, the indicators and discriminants, and, if present, the postamble." | The tail check is, by definition, *outside the encrypted text*. A corpus with no externals has nothing outside the cipher at either end — the sharpest form of the eye property. |
| F2280-4 | S2280-2, "Indicators and Arrangement of Text" | "Every message and every part of a multiple part message will carry two indicators … each of which will appear twice in every message part … immediately preceding the first group of actual cipher text and immediately following the last group of actual cipher text." | A cipher machine that *mandates* the head-and-tail duplicate, with the class indicator outside both. Nine bodies under one head and no tail is the shape this procedure forbids by construction. |
| F2280-5 | S2280-2, "Correction of Errors" | "Check the group count. Check the message indicator at the beginning and end of the message. If the two versions differ, try both, and combinations of letters from both versions." | The tail's operational use: a bounded search over two copies plus mixtures. It localises an error; it cannot say which copy is right. |
| F2280-6 | S2280-3, entry `CHECK-GROUP` | "A figure or letter-group inserted in a cipher message at a pre-arranged point or at regular intervals as a check on the indicator or on the number of groups or the position of the message on the subtractor. It may, for example, give the number of groups in front of it, either in clear, in code or in cipher, or it may be an unaltered subtractor group." | The British definition and the self-exclusion mechanic ("in front of it"); position prearranged or periodic, not necessarily last; "an unaltered subtractor group" is a check that is literally known key. |
| F2280-7 | S2280-3, entry `CHECK`, sense 2 | "A relationship between the signs forming any group of a particular code, usually of the form wA + xB + yC + zD = a constant … primarily designed to check the correctness of the deciphered group, but it also makes the cryptographer's problem much easier." | A designer's admission that a check is a crib: an exact linear relation among the signs of one group, kept for error detection and valued by the attacker. |
| F2280-8 | S2280-3, entries `PREAMBLE` and `INDICATOR` | preamble: "…including e.g. call-sign date, time, serial number, number of groups, address, indicator, etc. either sent in clear before the cipher text, or partly in clear end partly in cipher, or wholly in cipher either at beginning of text or at some later point." — indicator: "…placed at the beginning and/or end of a message, or in the body of it … or, in the case of a long subtractor, the starting-point or starting-point and finishing-point." | Head fields may be enciphered and placed later in the text; an indicator may sit at either end or in the body; one of its possible contents is the *finishing point*, i.e. a terminal value computed from the body length. |
| F2280-9 | S2280-6, pp. 1–3 | outgoing step 11: "The outgoing trick chief arranges the message for transmission. He prepares the word count of the message, checks it for proper outward form of the cryptographic copy"; incoming step 1: "They are immediately time-stamped and inspected for group count." | Who computes it (not the cipher clerk, and after encipherment) and what the receiving office does (inspects first, before decryption). Measured in an office, not prescribed in a regulation. |
| F2280-10 | S2280-5, §70r, pp. 51–52 | "The group count normally appears in the message prefix. But if a message must be transmitted without delay, and before the group count has been determined, the prosign GRNC may be used in lieu of the group count. The actual group count will then be transmitted in the final instructions and the receiving operator will insert it in the message prefix." … "GRNC means, 'The groups in this message have not been counted.'" | The decisive mechanic: when the count cannot be ready for the head, it goes to the **tail** and the receiver re-files it. Absence has its own declared prosign. |
| F2280-11 | S2280-5, §88, printed p. 82 | "the receiving station will immediately question the transmitting station by transmitting INT GR (number) … the transmitting operator will transmit the correct group count and the first character of each word or group of the text." | The challenge-and-repair protocol, with an escalation above fifty groups. The repair exposes ciphertext initials, not plaintext. |
| F2280-12 | S2280-5, §56, §53, §55 | "The time group does not appear in the ending of a plaindress message. It is optional in an abbreviated plaindress message, when no date-time group or time group is placed in the heading." — `BT` "used to separate the text from the ending". | A date field in the *ending* is regulated explicitly: forbidden in one form, optional in another. The ending is a named component with its own rules. |
| F2280-13 | S2280-5, §51a–d, p. 40 | "The group count, when included in a message, has two purposes: to assist the communication centers and radio stations involved in ascertaining whether any words or groups have been inadvertently lost from the message, and for use, when applicable, in determining volume of traffic." … "Encrypted messages must always indicate a numerical group count." … "Count only the groups or words between BT and BT." | The loss when absent, stated by the service; the optionality rule (optional in general, mandatory on encrypted traffic); and the counting domain, which is exactly what lies between the text markers. |
| F2280-14 | S2280-8, ch. 3, FUJI (JAF) | "At the conclusion of the cypher text a checked five-figure group gives the number of cypher groups (e.g. 13777)." | A real terminal count group, at the conclusion, and *checked* — the count is self-verifying. Compare F2280-1's "usually the last group". |
| F2280-15 | S2280-8, ch. 3, code and cypher survey | "This code … indicated by one of the five bigrams IP PA AP AN IK at the commencement of the text." … "CA … indicated by CA at the head of the text." … SAKURA: "indicated by the group XXXXX at the head of the text, with a figure check at the end." | In one service, a short clear *head designator* is universal and a *tail check* is rare — and where a tail check exists (SAKURA) it is an emergency, memorisable system. A head-only constant is the ordinary code-book designator, not an anomaly. |
| F2280-16 | S2280-8, ch. 3, BA (TOKI) and Part III.1–4 | BA: "The keys for the blocks are given by a five-letter indicator located at the end of the text." … JBC: "A dummy indicator of the pattern, consonant consonant vowel consonant consonant, stands at the head of the text. There are two true indicators, one at the beginning and one at the end of the text." … NE: "the indicators are systematic, are used in alphabetical order and are repeated at the end of the text." … 10101: "There are two figure indicators, one at the beginning and one at the end of the text, the front indicator denoting the starting point and the rear indicator the end-point … The control for the rear indicator is the 4th through 7th figures reading from the end of the text." … SOSOS: "two figure indicators appear at the beginning and end of the cypher-text." | The decisive find: four systems of one service carry a tail field, and in 10101 the pair is a *length check* — start plus length equals end — with each indicator computed from the text nearest it. A head-only constant with no tail twin is the exception in this practice, not the rule. |
| F2280-17 | S2280-8, ch. 3, NU (Date and Number Code) and "Date" | "In this group the first three letters designated the serial number, the fourth letter the part number and number of parts, and the fifth the date and the period of day" … "The final figure only of the date (except in the case of 31st) was encoded … the precise date normally being clear from the date of transmission." | What a real date group carried, in what order, and how much of it was recoverable from outside. The date is externally anchored — the definition of a cheap crib menu. |
| F2280-18 | S2280-5, §62a and the codress item table, p. 46 | "A codress message is one in which the entire address component is omitted from the heading and the identities of the originator and all addressees are concealed in the encrypted text." — in the codress table the group count is "Always included" | Maximum concealment drops the address and keeps the count. The eyes' missing count is therefore not a concealment artefact. |
| F2280-19 | S2280-8, Part IV.3 | "Apart from the usual method of differencing columns, many other devices were used which depended on stereotyped starts and ends, fillers, the restrictions on the codes, and, of course, the actual sense of the Japanese." … "two groups with a difference of 0001 and beginning with 60 are most likely to be 6096 (wo) and 6097 (stop)" | The doctrine in one sentence: the ends, the fillers and the code restrictions are the three exploitable devices. The worked pair is a terminal crib — the last two groups of a Japanese telegram. |
| F2280-20 | S2280-8, ch. 3, "SUPER-FUJI System" | "For this special cypher the normal FUJI indicator is repeated at the conclusion of the cypher text." … "This system is virtually unbreakable … Efforts were made by London, Washington and Melbourne to break one SUPER-FUJI message … but without success." | In this source the *high-grade* variant is the one with a tail repeat, and it is the one never read. A correlation within one system; it inverts the usual reading of "no tail" as abbreviation. |
| F2280-21 | S2280-8, Part VI.3 | "Errors in Encyphering [1 paragraph (approx. 7 lines) expunged]" … "The expungements in this part were made by the NAA on 17 February 1998, pursuant to Australian Archives Act §33(1)(a) and (c) — 'information of a class concerning operational methods/techniques that remain current'." | A dated refusal *inside* the source: the one section that would say how a service handled its own errors and checks is withheld. The gap is documented, not filled by inference. |
| F2280-22 | S2280-10, Circuit 6-A section | "Each message transmitted showed a first group which was repeated as the final 5-letter group. A secondary indicator was found to be in the date group, transmitted as a 5-figure group at the end of the message. The last digit of this figure group was the only one concerned with the encipherment of the message." [OCR: "repsatru" for "repeated"] | A measured circuit with both things the eyes lack: an exact head–tail duplicate, and a date group **at the end** whose last digit selected the key table. The rest of the date group was padding. |
| F2280-23 | S2280-10, system deciphered "by use of a complete table" (OCR poor in this section) | "the last group KS8ZT becomes 15968 and the third group TL70I becomes 02659, and subtracting as described above, the result is 13313, which should have been April 13, but was garbled." … "this particular system would have had greater security with the substitution omitted entirely" | A terminal group used as key carrier produced a *date* and thereby exposed a garble; the unit's verdict is that the check features weakened the system. It proves nothing about whether the text was complete. |
| F2280-24 | S2280-4, §74d, §75b, §78e, printed pp. 327–336 | "Is there a high incidence of stereotyped beginnings or endings, or are there fairly rigid formats…" … "The logs optimally should contain all of the elements of the preamble and, say, the first five and last five groups of text." … "isomorphic beginnings or endings, which might arise from identical underlying plain text enciphered by different keys" … "if we deduct 2 from each of the group counts, we can show that the messages are 'tailing'" | The diagnostic doctrine is organised around the ends: log the preamble and the first and last five groups, and look there for isomorphs and repetition. And the count, corrected for nontextual groups, is itself a cryptanalytic instrument. |
| F2280-25 | S2280-4, §78f(5)–(7) | "recognizing the indicators as such on the basis of the sum-checking digits in the c position" … "The two separate indicator elements ab and de in the A2 groups have been transposed in the A3 groups to avoid a simple repetition of the indicator." | A sum check *survives* additive encipherment, and a service that knew this transposed elements to break the simple repeat. Both are mechanisms a maker could have used deliberately. |
| F2280-26 † | S2280-4, §76e(1), printed pp. 330–331 | "The striking peaks at group counts of 32, 63, and 94 are noted … it would be possible to have a 32-group message, but not 33 … he might abbreviate a signature, or spell the last STOP or two as 'STP'" | Background: length alone, read as a histogram, exposed a 30-group key block and the operator habit of trimming the final STOP. |
| F2280-27 | S2280-9, ch. "Japanese Secret Codes", pp. 261–263 | "the last code word always contained 10 letters … The group `en` must mean stop and the letters following are to be disregarded" … "although the message actually ended with `en` … `en` did not mean stop … The code word `ab` equaled stop!" … "the code word `yu` occurred very frequently before `en` … Perhaps `yu` meant aritashi. This later proved correct, but at the time I had no proof." | The trap in reading a close by position, and the crib that actually worked: not the last group but the *penultimate* stock word. The clearest statement in the record that position is not value. |
| F2280-28 † | S2280-1, entries `limitation`, `stutter group`, `stereotype`, `stereolog`, `hypothetical key` | "limitation … a restriction imposed upon a system … such that certain elements or characters either do not occur at all, or occur only under certain conditions. (e.g., a 5-figure code using only groups beginning with the digits 0-5; a 5-figure code using only groups whose digits sum to an even number.)" | Background vocabulary, but the standard word for the eye question about in-group structure is *limitation*, and the glossary's own second example is a sum-parity check on every group; a *stereotype* is defined as recurring "especially at the beginning or ending of a message", and a *stereolog* is a set of messages sharing one. |
| F2280-29 † | S2280-8, Part IV.1–2 | "The ranges were tentatively determined from an inspection of fillers (see Appendix B) as 4—9 for the first place and 0—5 for the second." … "each group of a message was classified as 0, 1, 2, or 3 … a message was typified by a series of numbers, known as its 'pattern'" | Background: the meaningless tail filler was the window into the codebook's value ranges, and a within-group parity invariant was the device that placed messages in depth. |
| F2280-30 † | S2280-8, Part VI.1 | "A patterned code not only reduces chances of corruption but also saves a great deal of time … A study of Part IV … will show what invaluable assistance the patterned codes were to us." | Background: the trade-off stated by an analyst who broke them — structure is simultaneously error protection and crib. |
| F2280-31 † | S2280-8, ch. 3, introductory | "All were used in conjunction with the Number (NU) and Address (TO) codes." … "Messages sent in code rarely contained any important information, as the Japanese themselves realized that their codes had little security value." | Background: the date/number/address layer was a *separate code applied to every message*, i.e. an administrative layer, not part of the cipher. |
| F2280-32 † | S2280-1, entries `garble check`, `close garble`, `good group`; S2280-3 `TAIL`, `DUMMY` | "garble check. A procedure designed to reveal garbles" … "TAIL: Figures or letters added at the end of an enciphered message usually to complete the last group of five." … DUMMY "to complete the final group" | Background: the error model and the filler vocabulary. |
| F2280-33 † | S2280-7, absence of the entry | draft has `date break`, `date period`, `date rota`, `date-time group`, but no `date-group` entry; its `postamble` already reads "Date, [group] count and cryptographic indicators are …" | Background: the practice predates the term. |
| F2280-34 † | S2280-1, entries `tandem group`, `switch group`, `tandem` | "tandem group. An immediate repetition of a plain-code group which serves as a garble check." — "switch group. A group used within a message to indicate that the following textual elements are encrypted in a different manner." — "tandem, adj. … the plain text is enciphered and the resultant cipher text simultaneously deciphered on another near-by machine as a check on the encipherment" | Background on repetition-as-check: a doubled group is the cheapest possible check and it lives inside the text, which is where a corpus with no externals would have to keep one. |

## Ideas

None tested. Each predicts something about the published glyphs and carries a cost.

| # | Claim about how the eyes were made or attacked | Prediction on the published glyphs | Cost | Status |
|---|---|---|---|---|
| I2280-1 | **The close is a derived filler, not a check.** If the maker followed the Japanese filler convention (F2280-19's third device; the fillers "carrying on from the last figure of the final code-group"), the last two groups of each body are arithmetically linked while interior neighbours are not. | An exact relation holds between the final two groups of a body in published coordinates and fails for the same window after relabelling; the final position's label set is smaller than interior positions'. | 45 min | unrun |
| I2280-2 | **The close is a label, so it repeats.** If the close is an `owari`/`tsuzuki` pair (F2280-15's SAKURA and the JAO practice) rather than a count, one or two values occupy the final position and the same label appears at an interior boundary of a multi-part text. | At most two distinct values across the nine at the final position; one of them also appears at an interior boundary; relabelled controls do not show the concentration. | 20 min | unrun |
| I2280-3 | **The redundancy, if any, is a limitation, not a field.** If the maker used a self-checking group convention (F2280-7) or a code limitation of the kind the glossary names (F2280-28 †: groups whose digits sum to an even number), then every aligned window of a declared width satisfies one exact relation and there is no single tail field to find. | A small set of relations holds for every aligned window and fails for the same windows under relabelling; the coefficients are identical for all groups. Boundary: W357's torsion lattice is a solver obstruction on declared rows, not a proposal of this convention. | 1 h | unrun |
| I2280-4 | **The date is a keyed structural parameter, not a field.** Attested twice: BA's blanks are "inserted according to the date, the same blanking system being used for dates whose difference is a multiple of six", and in a worked case "the units digit of the date governs the location of the indicator in the first 10 groups" (F2280-16, S2280-4 §78h). If the maker keyed a width, a blank count or a *position* to the date, the nine share one date-determined statistic and differ only where their assumed dates differ. | A small structural statistic is constant across the nine and takes one of a few discrete values on a monthly grid; a shared run appears at offsets that order consistently with an assumed date order and no single offset fits all nine. | 2 h | unrun |
| I2280-5 | **A code text leaves range limitations in every group.** If the eyes are code (not cipher), each group's positions will show restricted value ranges, as SOSOS's first place was limited to 4–9 and second to 0–5 (F2280-29 †), and the restriction will be uniform across bodies while a relabelled control is uniform over the whole alphabet. | Position-wise value ranges inside each group narrower than the full alphabet and identical across the nine; relabelled windows lose the restriction; the effect survives a body-shuffle control. | 45 min | unrun |
| I2280-6 | **The constant head is a tandem group.** If the head run is an immediate repetition of one code group — the glossary's *tandem group*, "an immediate repetition of a plain-code group which serves as a garble check" — then its length is exactly twice a declared group width and its two halves are identical glyph for glyph, while a single-run control of the same total length would not split at that width. | The head run splits into two identical halves at exactly one interior offset; matched runs of the same length drawn from the bodies do not split identically, and relabelled controls destroy the split. | 20 min | unrun |

Boundaries: I2280-1 and I2280-2 predict the opposite sign to I2277-5 and are rivals, not restatements;
I2280-2's interior-boundary prediction is new against I2277-11; I2280-3 must not be confused with
W357's lattice work; I2280-4 does not restate I2275-7 because it puts the date *outside* the covered
set; I2280-5 is a claim about the glyph value ranges, not about any key; I2280-6 is a claim about the *shape* of the constant run and overlaps I2277-8 only where that row asserts the glyph appears once per copy.

## Timing

| Stage | UTC | Minutes |
|---|---|---|
| start (`date -u`) | 14:37:37 | — |
| stage 0 screen (ten terms, four files plus all `notes/gather/*.md`) | 14:38–14:41 | 3 |
| stage 1: glossary (Wayback PDF, extract, entries) | 14:39–14:48 | 9 |
| stage 2: M-325 manual; TO 16-1-110; Arlington Hall memorandum | 14:41–15:00 | 19 |
| stage 3: Bletchley dictionary; MC Part III; Sissons; Yardley; Coast Guard | 14:46–15:34 | 48 |
| stage 4/5 and follow-ups (JBC/NE/JBD/SOSOS; head designators; NU; appendices) | 15:15–15:38 | 23 |
| writing, checking, commit | 15:38–~16:05 | ~27 |

Wall clock at the point of writing this table: **58 minutes** (14:37:37 → 15:36). Reading is about
**50 minutes** of that, not the 120 the brief asks for, and the shortfall is reported rather than
padded. The binding constraint was not the clock but the owner's per-look output budget: every fresh
look at a source is capped at about 150 lines or 8 KB, and the nine bodies were read in roughly 55 such
looks. Reaching 120 minutes at that rate would have cost several times the conversation budget this
run was given. What the shorter read bought is depth rather than breadth — five of the nine bodies were
read in full or near-full, and the decisive passages (the 10101 indicator pair, the FUJI "good groups"
method, the Coast Guard 6-A tail date group, the `GRNC` mechanic) were each read twice, the second time
in context.

## Receipts

`results/gather_2280_20261207/`: `receipts.txt` (sizes and SHA-256 of the kept text extracts),
`checkpoints.txt` (a one-line UTC marker after each stage). Ignored copies under
`generated/gather_2280/` — seven text extracts, about 2.6 MB — are kept because a named later step
(any follow-up on closes, heads or checks) would re-read the Sissons appendices and the TO 16-1-110
layout tables rather than fetch them again. The 3.1 MB glossary PDF and the search-result HTML pages
were deleted after their extracts and notes were taken; total scratch kept is far below the 1 GiB
threshold in the brief.
