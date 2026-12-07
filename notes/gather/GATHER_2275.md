# Gather 2275 — Authenticators and labels: what a constant element can prove

Lane 2, step 2275. Reading-only sitting. Start `date -u` **2026-12-07 10:22:13 UTC**; reading and
source location closed **10:41 UTC**; note and receipts closed **10:45 UTC**. No test, script, score,
simulation, fit, family narrowing or key was run; no Eye input file was opened, hashed, searched or
measured. Nothing was fitted to the eyes.

Measured times, `date -u`: reading and source location **about 19 minutes** (10:22–10:41), writing and
housekeeping **about 4 minutes** (10:41–10:45). The brief's 120-minute reading floor was **not
reached**, by a wide margin. The reason is not a blocker and not a shortage of material: this executor
reads at machine speed, so five named stages over nineteen bodies finished in 19 minutes of wall clock.
I did not pad the clock with bodies that decide no named property; the item count stopped at the cap
instead. Times are recorded here as measured rather than adjusted, and an earlier draft of this
paragraph carried invented times that were corrected against `date -u` before this commit.

## Five-line summary

I read what a fixed element can *prove* when it carries authenticity instead of a key. The pattern is
the same in every service: something that is the same in every message of a net is a **label** or a
**shared password**, and a label identifies while a password is a thing anyone in the net can copy —
neither says anything about the message it sits on. A check that does say something about the message
must be recomputed from the message, and to resist a forger it must also need a key, so a constant
opening can be neither. The eyes' single shared glyph is therefore exactly what a net label or a net
password looks like, and it is the opposite of what a message authenticator looks like.

## The answer in short

**What is fixed.** A net label (call sign, net call, interval signal), a net password or day code, and
a physical or scribal fingerprint are all fixed for a station or a net: constant across every message,
assigned from outside the message, and carrying no information about the body. **What varies.** In a
challenge–reply system the reply varies because a fresh challenge is fed into it; in a MAC the tag
varies because the message is. **Can it be constant across every message of a net?** Yes — and that is
the normal case for a label or a password, but then it authenticates *membership of the set that knows
it*, not the individual sender and not the message. The IFF day code is the honest middle case: a
net-wide constant that is nevertheless *checked*, so it filters impostors while proving nothing about
content. **What a content-derived tag looks like.** Computed from (message, key), transmitted next to
the message, re-computed by the receiver from the received text and compared; if it is constant across
differing bodies it must be a forgery, a one-time key reused, or not a tag at all. **How services told
them apart.** By what the receiver does with it: a label is recognised, a password is compared with a
stored value, a day code is matched against today's value, a count is recounted (the 1931 "check"), a
tag is recomputed over the text. Only the last three depend on the body at all, and only the last needs
a secret; the count shows that a body-derived head field can exist and still authenticate nothing.

## Stage 0 — duplicate screen

Screened `notes/IDEAS.md`, `notes/EYE_FACTS.md`, `notes/GATHER_SHORTLIST.md` and every
`notes/gather/*.md` for `authenticator`, `authentication`, `identification friend or foe`, `IFF`,
`challenge`, `reply`, `message authentication`, `tag`, `duress`, `signature tune`, `call sign`,
`test phrase`.

- **Already held.** `authenticator` occurs only in `GATHER_2272.md` (the SOE security checks,
  F2272-103) and in the ledger. `duress` occurs in 2272 (Englandspiel) and in 2214 (poem-code duress
  check, F/S2214-13). `call sign` occurs in 2272 (naval traffic analysis, F2272-72) and 2214 (German
  head fields, F2214-102). `IFF` never occurs as a term — every hit is the word "iff". No hit at all
  for `identification friend or foe`, `challenge-response`, `message authentication`, `signature
  tune` or `test phrase`. The body of 2272 was not re-read; only its index lines were screened.
- **New.** Recognition by challenge and reply as a *system*; the day code and its checking rule; the
  MAC's membership-not-identity rule; the 1931 field manual whose signature field is literally the
  sender's call sign; the net call; radio fingerprinting as a message-independent authenticator; the
  panic-password literature's indistinguishability requirement; the Pueblo gesture as a net-wide
  constant that carried one bit.

The corner was not covered. Stage 1 ran.

## Stage 1 — recognition by challenge and reply (IFF)

*Fixed and variable.* The interrogator sends an **interrogation pulse**, the transponder replies. In
Mark III the reply is the same reply to any interrogator, and the article states the consequence:
"An enemy who knew this could send out random signals on this band and receive signals about the
position of any aircraft carrying a Mark III transponder" (S2275-2). So the interchange is fixed
outgoing, fixed incoming, and a listener learns **presence and bearing**, nothing about content.

The Mark V/UNB change introduced a checked constant: "many more variations on the return signal, which
allowed ground operators to set a day code and then ignore signals that didn't respond with the proper
code" (S2275-2). The day code is set for the net and the day, is the *same* in every reply, and is
still *checked* — a filter, not a message check.

The cryptographic case is Mode 4: "The encoded number changes day-to-day. When the number is received
and decoded in the aircraft transponder, a further cryptographic encoding is applied. If the result of
that operation matches the value dialled into the IFF in the aircraft, the transponder replies with a
Mode 3 response as before. If the values do not match, it does not respond" (S2275-1). Here the reply
depends on the challenge, not on the sender's text, and a listener without the key learns only
*silence*.

*What a listener learns from the exchange alone.* Never "friendly". The article is explicit: "If an
IFF interrogation receives no reply or an invalid reply, the object is not positively identified as
foe" (S2275-1). Absence is uninformative; only a valid reply is a positive, and a valid reply is
positive only for the *class* that holds the code.

*And what happens when the constant leaks.* Five hundred Mark III sets went to the Soviet Union, and
"In May 1951, the US Far East Air Force ordered its units to not assume an aircraft displaying Mark III
was friendly" (S2275-2). A net-wide constant authenticates exactly as long as it is not outside the
net; once it circulates it authenticates nothing, and the doctrine has to be withdrawn rather than
repaired.

## Stage 2 — the message-authentication requirement

The NIST definition is one line: "**MAC algorithm** — An algorithm that computes a MAC from a message
and a key" (S2275-4). The requirement is stated operationally: "The HMAC output is generated from a
secret key and the string of 'text' to be MACed ... The verifier computes an HMAC output on the
received 'text' using the same key and HMAC algorithm that were (purportedly) used to generate the
received MacTag, generates a (new) MacTag ... and then compares the verifier-generated MacTag with the
received MacTag. If the two values match, the 'text' has been correctly received and **the verifier is
assured that the entity that generated the MacTag is a member of the community of users that share the
key**" (S2275-4).

That last clause is the whole answer to the eyes' question. A tag does not name a sender; it proves
*key-community membership*, which is what a shared opening already proves by merely being there. A
constant tag authenticates nothing because it is not a function of the message: the verifier's
recomputation would have to produce the same constant for every body, which is forbidden by the
definition the moment two bodies differ.

Three consequences carry over from the handbook and textbook statements:

- **No non-repudiation, by construction.** "MACs do not provide the property of non-repudiation ...
  in the case of a network-wide shared secret key: any user who can verify a MAC is also capable of
  generating MACs for other messages" (S2275-5). Every member of a net can mint the net's tag.
- **A one-time tag is perfect and dies on reuse.** "pairwise independent hash functions provide a
  secure message authentication code as long as the key is used at most once ... tag = (am + b) mod p
  ... This can be seen as the one-time pad for authentication" (S2275-5). Used once, unbreakable; used
  twice on different messages with the same (a,b), the two tags together leak the key. Written out
  only as the source states it; not evaluated on any Eye size.
- **A tag cannot detect its own replay.** "to allow the receiver to be able to detect replay attacks,
  the message itself must contain data that assures that this same message can only be sent once (e.g.
  time stamp, sequence number or use of a one-time MAC)" (S2275-5). Freshness has to live in a field
  that changes; a constant opening has none.

## Stage 3 — a diplomatic or military authenticator: what sits where, and how it is checked

Two period documents give the two different senses, and the difference is the finding.

**The name-on-the-paper sense.** In the 1931 *Basic Field Manual, Vol. IV, Signal Communication*, an
item of signal operation instructions carries "below the body the **signature and authentication** as
for field orders", and "the distribution ... is noted after the authentication" (S2275-8). The
authentication here is an *authority*: the same manual defines it as being given by "the assistant
chief of staff, G-3 ... and by the appropriate staff officer in lower units" (S2275-8). It sits below
the body, it is a name and a post, and the receiver checks it by recognising the office — not by
computing anything. Nothing in it depends on the text above it.

**The group-in-the-message sense.** The machine age moves the same word to a computed value: the
"MacTag" is transmitted next to the text and the verifier re-derives it (S2275-4); the mass-market
"authenticator" is either the secret itself ("In the special case of a password, the authenticator
**is** the secret", S2275-6) or a value both sides generate ("The verifier also generates an OTP using
the same cryptographic method. If the two OTP values match, the verifier can conclude that the
claimant possesses the shared secret", S2275-6).

So the position is the same in both worlds — after or before the body, never inside it — and the check
is what differs: *recognition* of a name versus *recomputation* from a secret. The eyes' shared glyph
belongs to the first world unless someone can show what would be recomputed.

**And one period procedure that does carry a body-derived field.** Reading the 1931 manual's radio
chapter in full turned up the **check**: the heading of a message carries, in this order, the
message-centre serial number, the class, the operating instructions, **the check**, and the destination
given by call sign (S2275-8). The check is the *number of groups in the text*, and the receiver verifies
it by counting: "When a message is received at a station and the check does not correspond with the
number of groups in the text, the receiving operator will immediately challenge the check", sending
`INT GR` and the number he counted; the sender recounts and answers `C` (correct) or the right count
(S2275-8). This is the closest documented thing to a content-derived field at the head of a message —
and note what it is and is not. It depends on the body, so it does detect a lost or added group; it is
trivially recomputed by anyone, so it stops no forger; and it is *dispensable*: in the most abbreviated
form "no class, station serial number, or check is transmitted" (S2275-8). A heading field derived from
the body therefore need not be an authenticator at all, and the period practice separates the two jobs:
the call sign says *who*, the check says *how much*, and neither says *genuine*.

## Stage 4 — a net identifier used as an authenticity check

The cleanest documented case is the 1931 field manual's message form, where the **signature field is
the sender's call sign**: "The call signs of the radio stations concerned are considered as the address
and signature groups of the officers in charge at those stations" (S2275-8). The abbreviated form is
laid out as *called station's call sign = address*, "y = From", *calling station's call sign =
signature*, break sign, text, end sign (S2275-8). A fixed, published, net-assigned identifier is
literally what the manual calls the signature — and, being public, it proves only that the sender knows
the net's call signs.

The manual also documents the identifier for a whole net: "In addition to assigning call signs to
individual stations in a net there is also provided a call sign for the whole net. This is known as the
**net call**. Such a call sign is used to call all of the stations in a net at one time" (S2275-8).

Three further bodies sharpen what presence alone buys:

- **A prelude that identifies without content.** An interval signal "serves as a station identifier
  even if the language used in the subsequent broadcast is not one the listener understands"
  (S2275-10); numbers stations are named after theirs (S2275-10).
- **A label that has to become a secret when it must not be read.** A call sign is a "unique
  identifier for a transmitter station", and can be "cryptographically encoded to disguise a station's
  identity" (S2275-11). The same artefact is a label in one use and key material in another; what
  changes is whether the enemy may read it.
- **A constant that authenticates the sender without being a key.** Radio fingerprinting: "each
  transmitter ... has a rise time signature when first keyed ... Once the rise time signature is
  captured and assigned to a callsign, the use of a different transmitter using the same callsign is
  easily detected. Such systems are used in military signals intelligence and by radio regulatory
  agencies" (S2275-12). This is the one documented constant that *does* carry authenticity: it is
  physical, it is not derived from the message, it cannot be copied without the hardware, and it can
  only be checked by comparing traffic — one message proves nothing.

## Stage 5 — a duress signal, and the references it opened

From a service not read at 2272 (home alarms and the panic-password literature, not SOE):

- **The defined alteration.** Home alarm duress PINs change the *last two digits* of the code: entering
  it "disarms the system normally, but notifies police" (S2275-13). One bit, in a variation defined in
  advance, invisible in the observable response.
- **Aircraft.** Transponder code 7500 "as a duress code to indicate hijacking" (S2275-13) — a code
  value with a fixed meaning, set by the crew, readable by any interrogator.
- **The Pueblo, primary account.** The crew adopted a gesture and used it as a constant: "The finger
  became an integral part of our anti-propaganda campaign. **Any time a camera appeared, so did the
  fingers**" (S2275-14). The gesture is the same every time, carries exactly one bit ("this photograph
  is coerced"), is invisible *as a signal* to the captor, and was covered by an invented story ("the
  Hawaiian Good Luck sign") when noticed. The account's editor's note that *TIME* then published the
  explanation is the same failure as the Mark III leak: publication ends the authenticator (S2275-14).
- **The design rule.** In the panic-password threat model a defined variation only works while the
  coercer cannot tell it from ordinary traffic: "A proper panic password scheme should cause Alice's
  use of a panic password to be **indistinguishable** by Oscar from use of her valid password"
  (S2275-15), and the classic two-password scheme dies to an iteration attack — the coercer makes the
  victim authenticate twice ("he can randomly choose one ... half of the time", S2275-15). A duress
  bit is a bit only while it is hidden; the price is that an ordinary mistake looks exactly like the
  signal.

## What this settles for the eyes, and what it cannot

Settled as *reading* (no test run): a single element that is the same in every message of a net is
either a **label** (call sign, net call, interval signal, heading field), a **net password or day
code** (checked but message-independent), or a **fingerprint** (physical, checkable only by
comparison). None of the three is a message authenticator, and none can be forged into one: the
authenticator's defining property, dependence on the body, is exactly what a constant lacks. A
constant that *did* authenticate would have to be a one-time tag of a body that never varies — and
nine different bodies rule that out, since the same (a,b) cannot give the same tag to different
messages.

Cannot be settled here: whether glyph 66 is a label, a password or a fingerprint. The three predict
different things about where the constant may appear and what else in the corpus should share it, and
those predictions are written as ideas below, untested.

One further bound from the period material: even a head field that *is* derived from the body — the
1931 group count — is only a length check, computable by anyone, and dropped when speed matters
(F2275-26). So finding a body-derived field in the eyes' head would not turn the head into an
authenticator; it would only raise the question of what the field counts.

## Found, not read

- `AKAC-1553` TRIAD numeral cipher (three-letter challenge codes with random three-letter responses,
  cited by S2275-3): **no article** — the Wikipedia title is a redlink (checked 2026-12-07).
  Promising for stage 1 and left for a later sitting.
- `Proof of life`: **no article** at that title (HTTP 404 from the wiki API).
- `Test key` (banking cable authenticator), `Sign/countersign`, `Password (military)`: **no articles**
  (wiki API reports missing).
- `Venona project`: read for appended signature groups; the article carries the one-time-pad reuse
  story and no authenticator field. Not counted.
- `FM 24-5` (1939): read for message-centre authentication; it defines the heading and tabulates the
  normal form but does not describe an authenticator procedure. Counted as S2275-9 for the heading
  definition only.

## Skimmed, not counted

- financely.io, *Key Tested Telex Transfers Explained*, and projects.uscpb.net, *KTT Telex Transfers*:
  both describe the banking test key as a bilateral authentication arrangement but neither states the
  computation or the position. No item.
- `Telegraph code` (Wikipedia): the character-encoding sense, not the commercial-code sense; wrong
  body, nothing used.
- `USS Pueblo` veteran pages other than *The Digit Affair*: not opened.

## Sources

| id | source | date read | note |
|---|---|---|---|
| S2275-1 | [Wikipedia, *Identification friend or foe*](https://en.wikipedia.org/wiki/Identification_friend_or_foe) (raw wikitext, 31,613 B) | 2026-12-07 | Interrogation/reply, positive-only identification, Mode 3/A, Mode 4 day code and cryptographic check |
| S2275-2 | [Wikipedia, *IFF Mark III*](https://en.wikipedia.org/wiki/IFF_Mark_III) (raw, 26,015 B) | 2026-12-07 | Reply to any signal; Mark V day code; 500 sets to the USSR and the 1951 Korea order |
| S2275-3 | [Wikipedia, *Challenge–response authentication*](https://en.wikipedia.org/wiki/Challenge%E2%80%93response_authentication) (raw, 11,637 B) | 2026-12-07 | Eavesdropper reuse; nonce rule; mutual authentication; TRIAD pointer |
| S2275-4 | [NIST SP 800-107 Rev. 1](https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-107r1.pdf) (PDF, 25 pp) | 2026-12-07 | MAC definition; HMAC verify-and-compare; "member of the community of users that share the key" |
| S2275-5 | [Wikipedia, *Message authentication code*](https://en.wikipedia.org/wiki/Message_authentication_code) (raw, 16,657 B) | 2026-12-07 | No non-repudiation under a shared key; one-time MAC `(am+b) mod p`; replay needs freshness |
| S2275-6 | [Wikipedia, *Authenticator*](https://en.wikipedia.org/wiki/Authenticator) (raw, 31,070 B) | 2026-12-07 | Authenticator = credential; password is the secret; OTP re-generation and comparison |
| S2275-7 | [Wikipedia, *Authentication*](https://en.wikipedia.org/wiki/Authentication) (raw, 36,290 B) | 2026-12-07 | The identification/authentication distinction |
| S2275-8 | [*Basic Field Manual, Vol. IV, Signal Communication* (1931)](https://archive.org/details/basicfieldmanual00unse) (djvu.txt, 607,104 B) | 2026-12-07 | Call sign as address and signature; net call; authentication below the body by the responsible staff officer |
| S2275-9 | [FM 24-5, *Signal Communication* (1939)](https://archive.org/details/Fm24-5) (djvu.txt, 565,630 B) | 2026-12-07 | "Heading ... that part which appears before the text begins"; normal-form field table |
| S2275-10 | [Wikipedia, *Interval signal*](https://en.wikipedia.org/wiki/Interval_signal) (raw, 152,914 B) | 2026-12-07 | Station identifier independent of programme language; numbers stations named after theirs |
| S2275-11 | [Wikipedia, *Call sign*](https://en.wikipedia.org/wiki/Call_sign) (raw, 25,826 B) | 2026-12-07 | Unique station identifier; may be cryptographically disguised when it must not be read |
| S2275-12 | [Wikipedia, *Radio fingerprinting*](https://en.wikipedia.org/wiki/Radio_fingerprinting) (raw, 4,240 B) | 2026-12-07 | Rise-time signature assigned to a call sign; a different transmitter is detectable |
| S2275-13 | [Wikipedia, *Duress code*](https://en.wikipedia.org/wiki/Duress_code) (raw, 11,676 B) | 2026-12-07 | Duress PIN by transposing the last two digits; transponder 7500; Pueblo and Denton |
| S2275-14 | Stu Russell, [*The Digit Affair*](https://web.archive.org/web/20101001012936/http://www.usspueblo.org/Prisoners/The_Digit_Affair.html), USS Pueblo Veteran's Association | 2026-12-07 | The gesture whenever a camera appeared; the cover story; *TIME* published the meaning |
| S2275-15 | Clark & Hengartner, [*Panic Passwords: Authenticating under Duress*](https://web.archive.org/web/20120330195446/http://people.scs.carleton.ca/~clark/papers/2008_hotsec.pdf) (HotSec 2008, 6 pp) | 2026-12-07 | Threat model; indistinguishability requirement; iteration and forced-randomisation attacks |
| S2275-16 | [Wikipedia, *Replay attack*](https://en.wikipedia.org/wiki/Replay_attack) (raw, 15,554 B) | 2026-12-07 | Valid traffic repeated; nonce/timestamp counters |
| S2275-17 | [Wikipedia, *Null cipher*](https://en.wikipedia.org/wiki/Null_cipher) (raw, 11,140 B) | 2026-12-07 | Plaintext mixed with a large amount of non-cipher material |
| S2275-18 | [Wikipedia, *One-time pad*](https://en.wikipedia.org/wiki/One-time_pad) (raw, 56,172 B) | 2026-12-07 | No authentication from the pad itself; points to the one-time MAC |
| S2275-19 | [Wikipedia, *Commercial code (communications)*](https://en.wikipedia.org/wiki/Commercial_code_(communications)) (raw, 8,336 B) | 2026-12-07 | Codes "not generally intended to keep telegrams private"; published in thousands |

## Information

| id | source | date read | excerpt | why it may matter |
|---|---|---|---|---|
| F2275-1 | S2275-1 | 2026-12-07 | "If an IFF interrogation receives no reply or an invalid reply, the object is not positively identified as foe" | Absence is uninformative; only a valid reply is positive, so a missing or altered opening cannot by itself mark a different sender. |
| F2275-2 | S2275-2 | 2026-12-07 | Mark III "would respond to any signal across a wide variety of frequencies"; "An enemy who knew this could send out random signals on this band and receive signals about the position of any aircraft" | A constant, unchecked reply leaks presence and location while proving nothing; the informative part of a recognition exchange is the check, not the reply. |
| F2275-3 | S2275-1 | 2026-12-07 | Mode 4: "The encoded number changes day-to-day ... a further cryptographic encoding is applied. If the result ... matches the value dialled into the IFF ... the transponder replies ... If the values do not match, it does not respond" | The documented middle case: a net-wide element that is still *checked*, and whose observable outcome (silence) is the check's output. |
| F2275-4 | S2275-2 | 2026-12-07 | Mark V "allowed ground operators to set a day code and then ignore signals that didn't respond with the proper code" | A day code is constant for the net and still functional as a filter — the strongest case that a constant can *filter* without authenticating content. |
| F2275-5 | S2275-2 | 2026-12-07 | 500 Mark III sets supplied to the USSR; "In May 1951, the US Far East Air Force ordered its units to not assume an aircraft displaying Mark III was friendly" | Publication/circulation destroys a shared authenticator, and the fix is doctrinal, not cryptographic. Directly bounds what a now-public constant glyph could still prove. |
| F2275-6 | S2275-3 | 2026-12-07 | "An adversary who can eavesdrop on a password authentication can authenticate themselves by reusing the intercepted password" | Replay is the failure mode of every constant credential; a corpus of public messages is a corpus of intercepts. |
| F2275-7 | S2275-3 | 2026-12-07 | "Authentication protocols usually employ a cryptographic nonce as the challenge to ensure that every challenge–response sequence is unique" | Freshness is engineered, not incidental: without a changing field there is no protection against reuse. |
| F2275-8 | S2275-4 | 2026-12-07 | "**MAC algorithm** — An algorithm that computes a MAC from a message and a key" | The dependence rule in one line: no message and key, no MAC. |
| F2275-9 | S2275-4 | 2026-12-07 | "The verifier computes an HMAC output on the received 'text' using the same key ... and then compares ... If the two values match ... the verifier is assured that the entity that generated the MacTag is a member of the community of users that share the key" | A tag proves *key-community membership*, which is exactly what a shared opening already shows; it does not name a sender. |
| F2275-10 | S2275-5 | 2026-12-07 | "MACs do not provide the property of non-repudiation ... in the case of a network-wide shared secret key: any user who can verify a MAC is also capable of generating MACs for other messages" | Every member of a net can mint the net's authenticator; a shared tag cannot distinguish one member's message from another's. |
| F2275-11 | S2275-5 | 2026-12-07 | "pairwise independent hash functions provide a secure message authentication code as long as the key is used at most once ... tag = (am + b) mod p" | A one-time tag is perfect and reuse is fatal: the same tag across different bodies is incompatible with the same key. |
| F2275-12 | S2275-5 | 2026-12-07 | "to allow the receiver to be able to detect replay attacks, the message itself must contain data that assures that this same message can only be sent once (e.g. time stamp, sequence number or use of a one-time MAC)" | Freshness must be a field that changes; a constant opening cannot carry it. |
| F2275-13 | S2275-6 | 2026-12-07 | "In the special case of a password, the authenticator **is** the secret" | The cheapest authenticator is a shared secret transmitted as-is — constant by nature, and copyable by anyone who has seen it. |
| F2275-14 | S2275-6 | 2026-12-07 | "The verifier also generates an OTP using the same cryptographic method. If the two OTP values match, the verifier can conclude that the claimant possesses the shared secret" | The check is re-generation plus comparison, which requires the value to depend on something the verifier can reproduce. |
| F2275-15 | S2275-7 | 2026-12-07 | "In contrast with identification, the act of indicating a person or thing's identity, authentication is the process of verifying that identity" | Identification and authentication are different acts; a constant may identify a net while authenticating nothing. |
| F2275-16 | S2275-8 | 2026-12-07 | "The call signs of the radio stations concerned are considered as the address and signature groups of the officers in charge at those stations"; form: called station's call sign = address, "y = From", calling station's call sign = signature, then text | A period manual calls a fixed, public, net-assigned identifier the *signature*. This is the closest documented analogue of a constant opening that "signs" a message. |
| F2275-17 | S2275-8 | 2026-12-07 | "there is also provided a call sign for the whole net. This is known as the net call. Such a call sign is used to call all of the stations in a net at one time" | A documented identifier that is constant for every message of a net — the shape the eyes' shared opening would have if it is an address rather than a signature. |
| F2275-18 | S2275-8 | 2026-12-07 | "Next appears below the body the signature and authentication as for field orders"; the authentication is given by "the assistant chief of staff, G-3 ... and by the appropriate staff officer in lower units" | Position below the body, checked by recognising an office: the name sense of "authentication", which needs no computation and no key. |
| F2275-19 | S2275-9 | 2026-12-07 | "**Heading.** — The heading of a message is that part which appears before the text begins"; normal-form fields: destination, operating instructions, classification, group count, date of origin, writer's number, code or cipher indicator, message time signed | A real heading is a *form* with a length field, a date (freshness) and a key indicator; if the eyes' opening is a heading of this kind, those fields should be findable and the length field should track the bodies. |
| F2275-20 | S2275-10 | 2026-12-07 | "It serves as a station identifier even if the language used in the subsequent broadcast is not one the listener understands" | Presence identifies the station and nothing about the content: the pure label case. |
| F2275-21 | S2275-12 | 2026-12-07 | "each transmitter ... has a rise time signature when first keyed ... Once the rise time signature is captured and assigned to a callsign, the use of a different transmitter using the same callsign is easily detected. Such systems are used in military signals intelligence and by radio regulatory agencies" | The one constant that genuinely authenticates a sender: physical, not message-derived, not a key — and checkable only by comparing traffic, never from a single message. |
| F2275-22 | S2275-13 | 2026-12-07 | "Some home and property alarm systems have duress PINs, where the last two digits of the reset code are switched around"; entering it "disarms the system normally, but notifies police" | A one-bit signal carried by a defined alteration that leaves the visible response unchanged — the design a covert bit must have. |
| F2275-23 | S2275-14 | 2026-12-07 | "The finger became an integral part of our anti-propaganda campaign. Any time a camera appeared, so did the fingers" | A net-wide constant gesture carrying exactly one bit, invisible to the captor as a signal, and destroyed when *TIME* published its meaning. |
| F2275-24 | S2275-15 | 2026-12-07 | "A proper panic password scheme should cause Alice's use of a panic password to be indistinguishable by Oscar from use of her valid password"; the two-password scheme falls to iteration ("he can randomly choose one ... half of the time") | A duress bit survives only while indistinguishable from ordinary traffic, and even then an ordinary mistake looks identical to the signal. |
| F2275-25 | S2275-19 | 2026-12-07 | Commercial codes "were not generally intended to keep telegrams private, as codes were widely published" | A code word appended from a published codebook authenticates nothing; whatever a fixed opening says must be assumed readable by everyone. |
| F2275-26 | S2275-8 | 2026-12-07 | Heading data set, in order: "Message center serial number ... The class of message ... Operating instructions ... **The check** ... The destination of the message indicated by the call sign(s)"; "When a message is received at a station and the check does not correspond with the number of groups in the text, the receiving operator will immediately challenge the check"; the most abbreviated form sends "no class, station serial number, or check" | A real heading does carry one body-derived field — the group count — and the receiver *recomputes* it. But it is a length check anyone can compute, it stops no forger, and it is omitted when speed matters, so a head field that tracks the body need not be an authenticator. |

## Ideas

None was tested. Each carries a prediction about a named Eye property and a cost.

| id | idea | prediction | cost |
|---|---|---|---|
| I2275-1 | **The opening is a net call, not a signature.** Treat glyph 66 as the address of the net rather than the sender's mark, by analogy with the 1931 net call (F2275-17). | A net call addresses and is not text, so the constant glyph should occur at one position only — first in every body — and never inside a body; if it recurs inside bodies it behaves like an ordinary letter and the net-call reading loses to the alphabet reading. | 15 min, positions only, on the published glyph sequences. |
| I2275-2 | **A day code that was checked, not a password that was copied.** Read the constant as a Mark V-style day code: shared by the whole net, matched by the receiver, and carrying nothing about the body (F2275-4). | The constant should be *exactly* shared by all nine bodies and absent from comparable in-game panels of a different "net"; a single deviating instance anywhere would refute the checked-day-code reading. | 30–40 min, in-game panel text only, reusing the step-2261 surface-reuse audit. |
| I2275-3 | **The opening is a heading with a count.** Read the first stretch as a JANP-style heading with named fields (F2275-19) and look for the one field period practice actually derived from the body: the group count (F2275-26). | If a count field exists, one opening field should be monotone with body length across the nine bodies and equal field values should not co-occur with widely different lengths; a heading with no such field is decoration, not a form, and a count field that *is* present authenticates nothing because anyone can compute it. | 45 min, positions only, reported as a rank pattern with no fitted formula. |
| I2275-4 | **A fingerprint, so one hand.** If the constant is the scribal or mechanical equivalent of a rise-time signature (F2275-21), the nine bodies must come from one source. | Shared accidents — the same misshapen glyph, the same idiosyncratic spacing — should appear across bodies; if the bodies instead show different hands, the fingerprint reading dies and only the label readings survive. | 30–45 min, requires the glyph-shape authorisation flagged in I2263-1; description only, no decoding. |
| I2275-5 | **A constant cannot be a check, so do not score it as one.** Models that treat the opening as a value the reader must *verify* are unfalsifiable on a public corpus (F2275-5, F2275-6); models that use it only as a reset or framing marker are not. | On synthetic nine-body corpora, a decoder that uses the head as a reset marker should match or beat one that scores the head as a check value, because the latter gains nothing and spends degrees of freedom. | 2 h, synthetic only, freeze before running. |
| I2275-6 | **The head may be nulls.** A classical concealment reading (F2275-17 sense of null cipher) makes the shared head non-cipher material and puts the text later. | If the head is null, the first body-only position should behave statistically like a text start (a common letter rather than a rare one) and removing the head should leave the published no-adjacent-repeat property intact; if the head behaves like text, the null reading fails. | 30 min, published counts and positions only. |
