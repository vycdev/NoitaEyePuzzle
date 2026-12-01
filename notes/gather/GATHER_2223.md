# Step 2223 · Trick and insight puzzles: what their designers say makes a hidden answer fair

Gathering only, lane 2 (cryptography and puzzle design). Start recorded with `date -u` at
**2026-12-01 18:03:44 UTC**. Nothing here evaluates the Eyes: no statistic was computed, no glyph was
rendered or counted, no model was fitted and no proposed test was run. The only code executed was text
extraction from fetched pages and PDFs. No installs beyond one reader library in the local venv; no
system change; no game, no login, no posting.

**Reading span: two sessions, 18:03–19:15 and 19:15–19:36 UTC, about 93 minutes of clock in all.** The
first session ended at 71 minutes with the named places exhausted; the orchestrator's continuation set the
floor at 110 minutes from 18:03 and named what to read next, so the second session read only new bodies (the
deduction-puzzle and cryptogram rule-sets, two public GCHQ book extracts, the escape-room and chess-composition
codes, and a 2025 designer's postmortem) and re-read nothing. Twenty bodies were added, making fifty-four in
total. The 110-minute continuation floor was *not* reached: by 19:36 every named item and every reference
worth following had been read, and the last four attempts produced only thin or blocked pages. Adding more
bodies to reach the clock would have been padding, so the shortfall is recorded instead, as the first
session's was. Checkpoints and exact times are in `results/gather_2223_20261201/CHECKPOINTS.md`; the
five-line summary below leads with the answer.

Five-line summary.
One. The answer is that this literature makes fairness a contract with three clauses — every element
needed is present, one non-obvious step is signposted, and something confirms the reading before the
answer is announced — and it licenses a trick only where the plain reading is *proved* to have no
solution; fifty-four public bodies were read to establish that, across Dudeney's 1917 and 1919
introductions and Gardner's 1967 edition, two Sam Loyd prefaces, two detective-genre rule-sets (1928,
1929), Scott Kim's essay and slides, four puzzle-hunt writing guides, GCHQ's 2016 and 2018 book
introductions and its 2021–2024 challenges, the deduction-puzzle rule-sets of Nikoli, a 2013 contributor
code and a 2015 journal note on uniqueness, the National Puzzlers' League cryptogram rules, a 2018
game-design essay, a 2025 GDC postmortem, three lateral-thinking critiques, one psychology paper on false
"aha" experiences, and two puzzles solved decades late.
Two. The canon states the trick's licence in the makers' own words: Dudeney in 1919 allows a trick "if
there happens to be no solution without the trick" and calls quibbling "the last resort of the defeated
would-be solver", so a trick is earned by a proved dead end, never by a search that merely failed.
Three. Modern practice converts the obligations into artefacts rather than statements — a shown alphabet
to close ambiguity, a hint for every puzzle whose hint is a general topic rather than an answer, an
answer set that assembles on the card's own grid, a crossword grid with no unchecked letter, and a
cryptogram with a capped number of singletons — and the cipher genres put numbers on it: at most six
singletons, at least eighteen distinct letters as a guideline, and a title that names the subject "but
not so directly as to give away the answer".
Four. On ambiguity the genres split by who holds the key: answer-checked puzzles require uniqueness, and
the 2015 note explains why in the sharpest terms available — uniqueness "makes challenges self-checking",
whereas with several solutions the solver can only reach the setter's by repeating the setter's
decision order, and GCHQ itself shipped a puzzle "not completely solvable by anyone" and awarded prizes
for "the quality of their reasoning", which is the shape of our own equivalence gate.
Five. For the Eyes this predicts that the 1,027 glyphs should suffice, that any claimed trick needs a
proof rather than a cap, that the eighteen matched windows are the only pre-answer check available, that
a fair substitution would have left footholds the near-flat 83-value counts do not, and that "obvious
once seen" certifies nothing; nothing readable appeared and nothing was decoded.

## Stage 0. Coverage check, and what this step adds

**Already covered, not re-counted.** [2209](GATHER_2209.md) established the order devices: in 78
published puzzle-and-solution pairs, 76 fixed the reading order by a structural constraint the puzzle
also enforced (a path, a chain, a jigsaw edge, an index printed on the piece), 65 embedded a check that
fires before the end, and the order was almost never simply stated in the flavour text. That is the
*evidence* side of "how order is signalled". [2217](GATHER_2217.md) established the treasure-hunt
apparatus: a paired image-and-verse book, a mechanical rule demonstrated inside the work, redundant
"confirmers", a distinctive on-site feature that proves the spot before digging, and a physical receipt
(a casque, a hare) that separates a find from a solution; its community checklist demands that every
supplied element have a use. [2143](GATHER_2143.md) established the game-script precedents: Riven
teaches numerals through a counting toy, La-Mulana supplies parallel inscriptions that teach their own
reader, *Chants of Sennaar* confirms a whole glyph group only when every assignment is right, and
*Heaven's Vault* carries component-level evidence across contexts. [2221](GATHER_2221.md) established
the notation conventions: every notation alphabet keys on two coordinates the notation already has, the
reader is always told the coordinate order, the check is repetition plus a plausible cover, and eleven
Dorabella claims fail ten named adjudication arguments (A1–A10) with no single standard covering the
case.

Nothing in this note repeats those findings: 2209 counts what puzzles *did*; 2217 describes what makers
*furnished*; 2143 describes what games *taught*; 2221 describes what notation *conventions* require.
This step is the one nobody had read: what the trick-puzzle authors and the modern construction
literature say *in their own words* about why a hidden answer is fair, and which of those rules are
stated as rules rather than left as practice.

**Keyword check before reading.** A search over `notes/IDEAS.md`, `notes/EYE_FACTS.md`,
`notes/DEV_STATEMENTS.md`, `notes/GATHER_SHORTLIST.md` and `notes/gather/` found no earlier row for
Dudeney, Sam Loyd's prefaces, Scott Kim, the GCHQ puzzle book or challenge, the puzzle-hunt writing
guides, Paul Sloane or Des MacHale, or the insight/"aha" psychology. The only Loyd/Gardner rows are
card-trick items (S2136-25, the September 1957 *Scientific American* turnover column; the 1956
*Mathematics, Magic and Mystery* note in 2212's blocked list), which say nothing about fairness. The
clone was clean and level with `origin/main` at `511428924` when the note was started; the only untracked
changes were this task's own files.

**The one gap in the older notes this step fills.** 2209 measured that most puzzles carry a check; it
could not say whether makers *intended* the check as the fairness device. The sources below say they
did, and give the rule in the imperative.

## Stage 1. The classic canon, 1907–1924

| ID | Body read | What it gave |
| --- | --- | --- |
| S2223-1 | [Dudeney, *The Canterbury Puzzles*, 2nd ed. 1919](https://gutenberg.pglaf.org/cache/epub/27635/pg27635.txt) (Project Gutenberg #27635; first edition 1907, second edition dated 2 July 1919) — preface and the whole introduction | The two-class definition of a puzzle, the "clear and exact" wording rule, and the trick-legitimacy rule quoted below. |
| S2223-2 | [Dudeney, *536 Puzzles & Curious Problems*, ed. Martin Gardner, Scribner 1967](https://archive.org/download/536PuzzlesAndCuriousProblems/536%20Puzzles%20and%20Curious%20Problems_djvu.txt) — Gardner's introduction and the answer notes | Gardner's 1967 framing of Dudeney's career, his bracketed solution notes, and three Dudeney answers that state explicitly when a solution "may be solved by a trick, overriding the conditions as understood". |
| S2223-3 | [Loyd, *Cyclopedia of Puzzles*, Lamb Publishing, dated 1914 in the archive.org catalogue record](https://archive.org/download/CyclopediaOfPuzzlesLoyd/Cyclopedia_of_Puzzles_Loyd_djvu.txt) — preface, "Notes", the prize notice (OCR of a scan, visibly broken in places) | Loyd's educational framing, and a design device: the prize puzzles are identified by the *absence* of a printed solution, so the solver's first task is to find the answer-less pages. |
| S2223-4 | [Loyd, *Picture Puzzles with Answers*, Brooklyn 1924](https://archive.org/download/sam-loyds-picture-puzzles-with-answers-1924.-sam-loyd-darwin-ia/Sam%20Loyd%27s%20Picture%20Puzzles%20With%20Answers%201924.Sam%20Loyd%20%28Darwin-IA%29_djvu.txt) — preface | The rebus defined as sound, not meaning: a picture "the spelling or pronunciation of which is similar to that of itself". |
| S2223-30 | [Dudeney, *Amusements in Mathematics* (1917), Project Gutenberg #16713](https://gutenberg.pglaf.org/cache/epub/16713/pg16713.txt) — preface | The second preface, and the clearest statement that traps are deliberate and that exact reading is the solver's defence. |
| S2223-32 | [Van Dine, "Twenty Rules for Writing Detective Stories", *The American Magazine*, Sept 1928](http://gaslight-lit.s3-website.ca-central-1.amazonaws.com/gaslight/vandine.htm) | The 1928 codification of fair play: equal opportunity, all clues plainly stated, no tricks except those the story itself plays. |
| S2223-34 | [Knox, "The Ten Commandments for Detective Fiction" (introduction to *The Best Detective Stories of 1928*, dated 28 Feb 1929), long-form transcription](http://gadetection.pbworks.com/w/page/7931441/Ronald%20Knox's%20Ten%20Commandments%20for%20Detective%20Fiction) | A practitioner's clause list with a worked fairness judgment on another writer's book. |

**R1 (dated, 1919). A trick is legitimate only when the plain reading has no solution.**
The rule, its converse and the solver's half of the obligation all sit in one paragraph of the
introduction:

> "I once thought I had carefully excluded all such tricks in a particular puzzle of this class. But a
> sapient reader made all the people swim across without using the boat at all! Of course, some few
> puzzles are intended to be solved by some trick of this kind; and if there happens to be no solution
> without the trick it is perfectly legitimate. We have to use our best judgment as to whether a puzzle
> contains a catch or not; but we should never hastily assume it. To quibble over the conditions is the
> last resort of the defeated would-be solver." (S2223-1, Introduction)

Two things follow, and both are the author's, not mine. First, the licence for a trick is a *proof of
impossibility*, not a failed search: the trick is legitimate only "if there happens to be no solution
without" it. Second, the burden is symmetric — the solver may not "hastily assume" a catch either, so a
puzzle that merely resists is not yet evidence of a trick.

**R2 (dated, 1919). The statement must be exact, and the author must say when he has closed a loophole.**
> "It sometimes requires more care than the reader might suppose so to word the conditions of a new
> puzzle that they are at once clear and exact and not so prolix as to destroy all interest in the
> thing." (S2223-1, Introduction)

Dudeney practises this in the answer pages: where a visible loophole exists he names it and forbids it
("there is no trick, such as folding the paper", S2223-2, Problem 258, *With Compasses Only*), and where
an advertisement puzzle has no honest answer he says so and prints the best quibble instead:

> "Either the advertiser had no answer, and knew he had none, or he was prepared to fall back on some
> trick or quibble. What is the best answer the reader can devise that may be held to comply with the
> advertiser's conditions as given?" (S2223-2, answer note to the prison-cells puzzle)

**R3 (1914 by the catalogue record). A maker can make the check itself the puzzle.** Loyd's *Cyclopedia* withholds the
solutions to a chosen set and tells the solver that the set is discoverable:

> "A feature of the contest is in the fact that each solver must in the first place discover the 'Prize
> [Puzzles]' which can be identified through the absence of [their] solutions … As the reader proceeds
> through the book he should make notes of such puzzles as he discovers have no given solutions. If
> complete, that will be the list of 'Prize [Puzzles].'" (S2223-3, "Notes"; square brackets mark OCR
> corrections — the scan reads "fife contest", "Lhizzlcsd" and "llieir")

The device is unusual and worth recording precisely: the confirmation is not a reading but a *property
of the book* (which pages lack an answer), so a solver can be certain of that layer before solving
anything. Loyd's 1924 preface adds the genre's own notice rule — in a rebus the picture stands for a
*sound*: "a word or name, represented pictorially by any sort of object, peculiar arrangement of
letters, numerals, etc., the spelling or pronunciation of which is similar to that of itself" (S2223-4).
A reader who takes the picture for its meaning has been told, in advance, that this is the wrong
reading.

**On Loyd's authorship.** The *Cyclopedia* is dated 1914 by its archive.org record and by its own prize
deadline of 1 January 1915, though the title's copyright is not legible in the OCR; its preface is signed
"Sam Loyd", though Loyd died in 1911 and the volume is a posthumous compilation. The 1924 booklets were
issued from "246 Fulton Street, Brooklyn" under his name. Both are cited here as what they are —
maker-voiced prefaces in books sold as Loyd's — not as autograph statements, and quotations from the OCR
are corrected only where the scan is visibly broken, with the correction bracketed.

**Two puzzle statements, and what they show about a legitimate trick.** The task asked for the puzzle
statements, not only the prefaces, and two of Dudeney's repay the reading.

*The Franklin's Puzzle* (No. 22) asks the solver to rearrange sixteen numbered bottles so that the numbers
"add up to 30 in the ten straight directions", with six marked bottles not to be moved. The printed answer
says exactly what the freedom was: "The trick consists in the fact that, although the six bottles … are not
removed, yet the sixteen need not occupy exactly the same position on the table as before. The square is,
in fact, formed one step further to the left." (S2223-1, answer 22.) The trick is a *translation the
statement permitted and the solver assumed away* — the closest classical analogue I found to the Eyes'
gauge problem, and it is legitimate because the statement never fixed the position, only the bottles.

*The Ploughman's Puzzle* (No. 21) is the opposite lesson. Dudeney prints a 15-row arrangement and then
marks the boundary of his own knowledge: "though with our present knowledge I cannot rigorously
demonstrate that fifteen rows cannot be beaten, I have a strong 'pious opinion' that it is the highest
number of rows obtainable" (S2223-1, answer 21). A maker distinguishing what he can prove from what he
believes is the exact discipline our own record needs when a search caps out.

**Three senses of "the trick", which the record should not conflate.** The canon uses the word for three
different things, and only one of them is the owner's likely meaning. (i) *An illegitimate quibble*: the
river-crossing rope, the crooked lines, the folded paper — Dudeney's "last resort of the defeated"
(S2223-1), and the dodge he forbids by name in 1917 as well as 1919 (F2223-72). (ii) *A legitimate
shortcut*: the "little trick" that makes four 7s total 100 (F2223-73), which is just the insight. (iii) *A
performable feat*: Loyd's "trick of cutting a five-pointed star with [one] clip with a pair of scissors",
taught step by step with folded paper (S2223-3) — a thing you can do, not a hidden answer at all. When the
owner says the puzzle has "a trick", the literature suggests asking which of the three is meant: a cheat
that overrides the conditions, an insight that shortcuts them, or a demonstration that has no answer to
hide.

**A note on the word "fair", which the canon uses in two unrelated senses.** In Dudeney "fair" usually
means an *equitable division*: the cellarman must make the dole "fairly" so that no man receives more wine
than another (S2223-1, puzzle 76), and the Manciple asks the pilgrims to "settle betwixt yourselves how the
money shall be fairly divided" after three men share five and three loaves (S2223-1, puzzle 65). The
detective tradition's "fair play" (Van Dine, Knox) is a different property altogether: information
withheld. A claim that the Eyes are or are not "fair" therefore has to say which sense is meant, or it
cannot be checked.

**One more maker instruction, on the answer key.** Loyd's 1924 preface prints the answers and then asks the
solver not to use them early: "Answers to all of the puzzles are contained in the back pages of the book,
but it is to be hoped that this information will not be prematurely sought. Don't look up the answer until
you have worked out what you consider must be the correct solution" (S2223-4). The key exists, and the
solver is asked to commit before opening it — the same ordering as sealing outputs before revealing a
planted answer, stated by a maker in 1924.

**R4 (dated, 1919). The maker states the intended procedure for finding a trick: prove the plain reading
impossible, then re-read the wording.** Dudeney's answer to the railway-tour puzzle is the clearest single
sentence in the canon on this point:

> "This puzzle conceals a little trick. After the solver has demonstrated to his satisfaction that it
> cannot be done in accordance with the conditions as he at first understood them, he should carefully
> examine the wording in order to find some flaw." (S2223-1, answer to the railway puzzle)

And the same answer section licenses the resulting assumption by uniqueness: "It is not stated that the
river did not take its rise in the parish, and since it leads to the only possible solution, we must
assume that it did" (S2223-1). Where a needed quantity is not in the words at all, Dudeney says it was
"none the less clearly indicated to the reader who is sharp in these matters" — in the case he cites, by
the illustration (S2223-1, answer to the donjon-keep puzzle). The 1917 book repeats the recipe as a general
rule of practice: "According to the conditions, in the strict sense in which one at first understands them,
there is no possible solution to this puzzle. In such a dilemma one always has to look for some verbal
quibble or trick" (S2223-30, answer to Water, Gas, and Electricity). That is the canon's three-part account
in the maker's own hand: a proved dead end, one overlooked assumption, and a supply of the missing datum
that is visible but not stated.

**R5 (dated, 1917). The trap is deliberate, and the solver's defence is exact reading.** The preface to
*Amusements in Mathematics* says both halves out loud:

> "now and again it will be found that there is some more or less subtle pitfall or trap into which the
> reader may be apt to fall. It is good exercise to cultivate the habit of being very wary over the exact
> wording of a puzzle. It teaches exactitude and caution." (S2223-30)

The same preface makes a design choice about keys that sits between Dudeney's fullness and Cain's
Jawbone's demand for the method: "In many cases only the mere answers are given. This leaves the beginner
something to do on his own behalf in working out the method of solution" (S2223-30). And it states the
canon's universal claim: "Every puzzle that is worthy of consideration can be referred to mathematics and
logic" (S2223-30).

**R6 (dated, 1928). The detective genre codified the same rules, and made the first one a duty of plain
statement.** Van Dine's twenty rules begin:

> "1. The reader must have equal opportunity with the detective for solving the mystery. All clues must be
> plainly stated and described. 2. No willful tricks or deceptions may be placed on the reader other than
> those played legitimately by the criminal on the detective himself." (S2223-32)

**Knox's Decalogue (1929) adds the clause that matters most for a solver.** Knox's introduction to *The
Best Detective Stories of 1928*, dated 28 February 1929, is a list of ten prohibitions with reasons, and
two of them are directly transferable: "No accident must ever help the detective, nor must he ever have an
unaccountable intuition which proves to be right", and (in the long-form wording, which is garbled in the
transcription) that the detective "must not light on any clues are not instantly produced for the inspection
of the reader" [sic] — commonly reprinted as "bound to declare any clues which he may discover"
(S2223-34). It also contains a maker judging another maker's fairness *in public and with
a reason* — of Milne's secret passage Knox writes "Mr. Milne's secret passage in the Red House Mystery is
hardly fair; if a modern house were so equipped … all the countryside would be quite certain to know about
it" (S2223-34) — and closes with the solver's question put to the reader: "I wonder if you will think it
fair?" (S2223-34). The doctrine is a working critical practice, not a slogan.

Rule 1 is "all information present" in a 1928 magazine; rule 2 is Dudeney's licence restated — a trick is
allowed only when the story's own world supplies it, not when the author simply withholds. The rules also
forbid solution by "accident or coincidence", and list the "cipher, or code letter, which is eventually
unraveled by the sleuth" among the clichés to avoid — a reminder that the fair-play doctrine is older than
any of the puzzle genres read here.

## Stage 2. Modern design writing, 1999–2024

| ID | Body read | Stated as a rule? |
| --- | --- | --- |
| S2223-5 | [Kim, "What is a Puzzle?"](https://cs.wellesley.edu/~cs215/Lectures/L17-IntroGamesJigsawPuzzle/ScottKim-What_is_a_Puzzle.pdf) — archived 2006 print of an article first published at The Games Cafe | Yes, but as a *definition*, from which the practice follows. |
| S2223-6 | [Kim, "The Art of Puzzle Game Design", GDC 2000 tutorial slides, as reproduced in MIT OCW CMS.608 lecture 30 (Spring 2008)](https://ocw.mit.edu/courses/cms-608-game-design-spring-2008/b2e6910ddd10af5eadc49acf6dab1a68_MITCMS_608s08_lec30.pdf) | Slide-rule: "Rules … Must be precise, give all necessary information (not too much, not too little)". |
| S2223-7 | [Gibson Bond, *Introduction to Game Design, Prototyping, and Development*, 2014, ch. 11 sample PDF](https://www.pearson.de/media/muster/ext/9780133812343.pdf) — "Scott Kim's Eight Steps" | Yes, in the imperative, including the unfairness test. |
| S2223-8 | [GCHQ, "The GCHQ Christmas Challenge 2024", 11 Dec 2024](https://www.gchq.gov.uk/news/gchq-christmas-challenge-2024) | Practice, plus two quoted claims by the Chief Puzzler. |
| S2223-9 | [GCHQ, 2024 Challenge card (PDF)](https://www.gchq.gov.uk/sites/default/files/documents/GCHQ%20Christmas%20Challenge%202024.pdf) | The artefact: seven puzzles, a card-front grid, three bonus layers. |
| S2223-10 | [GCHQ, 2024 Hints (PDF)](https://www.gchq.gov.uk/sites/default/files/documents/Hints_2024.pdf) | One hint per puzzle, each a worked mini-deduction. |
| S2223-11 | [GCHQ, 2024 Answers (PDF)](https://www.gchq.gov.uk/sites/default/files/documents/Answers.pdf) | The seven answers are landmarks, each with its derivation. |
| S2223-12 | [GCHQ, 2024 Schools Pack (PDF, published 27 Nov 2024)](https://www.gchq.gov.uk/sites/default/files/documents/Schools%20Pack%202024.pdf) | The stated access rules: hints for every puzzle, ten minutes per puzzle, teams of four. |
| S2223-13 | [Wilson, "Introduction to Writing Good Puzzle Hunt Puzzles", v1.0, 24 Feb 2014](https://www.mit.edu/~dwilson/puzzles/puzzlewriting.html) | Yes — the strongest explicit rule set found. |
| S2223-14 | [ExtraTricky, "Qualities of Well-Written Puzzles", 27 Jan 2016](https://extratricky.com/blog/puzzle-construction) | Yes, as three "must-haves". |
| S2223-15 | [fortenforge, "Suggestions for running a puzzlehunt", GitHub README, undated](https://raw.githubusercontent.com/fortenforge/suggestions-for-running-a-puzzlehunt/master/README.md) | Practice, with one explicit answer rule. |
| S2223-16 | [Singapore Puzzle Hunt, *Puzzle Hunt Guide* (PDF), 2024](https://www.sgpuzzlehunt.com/PuzzleHuntGuide.pdf) | Conventions stated as characteristics, with a caveat that they may be broken deliberately. |
| S2223-29 | [GCHQ, 2023 Christmas Challenge archive page](https://www.gchq.gov.uk/christmas-challenge-archive/2023) | The recurrent apparatus, and the maker's own difficulty label. |
| S2223-31 | [GCHQ, 2023 Solutions (PDF)](https://www.gchq.gov.uk/sites/default/files/documents/GCHQ%20Christmas%20Challenge%20Solution.pdf) | The assembly step written out: seven one-word answers, each indexed by card icons, producing the final message. |
| S2223-33 | [GCHQ, 2021 and 2022 Christmas Challenge archive pages](https://www.gchq.gov.uk/christmas-challenge-archive/2021) | The series' start and its second year: seven puzzles, a card-front assembly step, and an announced difficulty gradient. |

**R7 (dated 2006). "Right answer" is a design property, and ambiguity is closed by showing the
inventory.** Kim's definition is two lines — "1. A puzzle is fun, 2. and it has a right answer" — and he
immediately concedes that the right answer can be plural and that the maker must close the leak:

> "I could plug this leak in my puzzle by showing the particular alphabet of letters I have in mind. …
> Notice that my definition doesn't insist that there be only one right answer." (S2223-5)

The illustration is a folded-paper letter that could be read as F, R or J; the fix is not an argument but
the display of the target alphabet. This is the canon's answer to "several readings": narrow the answer
space with a supplied inventory, not with a scorer.

**R8 (dated 2014, from a 1999 lecture). An insight may be required, but it must be indicated.** The
eight-step formulation prints the fairness test as a warning:

> "But you mustn't require an insight that's too obscure, or it will feel unfair. If you tell the player
> that she's in a maze, it's unfair for the only solution to be to knock down the walls unless you
> indicate somehow that this is possible." (S2223-7)

That is the same rule as Dudeney's, restated for a medium where the maker cannot argue back: a trick that
overrides the stated world is only fair when the world itself signals that the override is available.

**R9 (dated 2014). "Never lead the solver down a false path" is written as an author's duty, and the
failure mode is named.** Wilson's guide is the clearest statement of the owner's "must not lead us
astray", and it names the alternative:

> "Obfuscation is not the same thing as difficulty. If a puzzle has a ton of information … the puzzle
> becomes an exercise in 'guess what the author is thinking' … The puzzle author should never
> intentionally lead a solver down a false path, and should make an effort to eliminate false paths as
> much as possible." (S2223-13, §3a)

He also states the maker's stake in one sentence, which is the deepest form of the same rule: "As
puzzle-writer, you are ultimately playing to lose. Anyone can write a puzzle no one else can solve. …
your goal is not to win the battle of wits … but to let the solver emerge victorious" (S2223-13, §1).

He then prescribes the confirmation, which is the point 2209 measured but could not source as intent:

> "Add 'checkpoints' where the solver gets some sort of feedback that they are doing the right thing. …
> A standard crossword is basically all mini-'checks' — every time letters match in an Across and Down
> answer, the solver becomes more confident that both answers are correct; if they don't match, the
> solver immediately knows that something is wrong." (S2223-13, §3b)

**R10 (dated 2016). Two of the three obligations are stated as necessary conditions.** ExtraTricky's
"must-haves":

> "If you have all the information, then you can extract the entire answer. I think this is the single
> most important quality for a puzzle to have." … "The puzzle is internally consistent. This is more or
> less what it means for a puzzle to be 'fair.'" (S2223-14)

The second sentence is the canon using "fair" for consistency rather than for difficulty — relevant
because our record keeps asking whether the Eyes are "fair" when the real question is whether a single
convention is held throughout.

**R11 (dated 2024). Where the answer phrase is ambiguous, the event publishes the enumeration.** The hunt
guide says the clean fix for multiple answers is to constrain the shape of the answer, not to argue about
it afterwards:

> "The best solution is to ensure that your puzzle has only one unique answer; sometimes the right way to
> do this is to provide an explicit answer enumeration or sequence of blanks at the end of the puzzle."
> (S2223-15, "Answer Checking")

The Singapore guide adds the solver's side: an "intuitive solving path … can be logically inferred from
the hunt puzzle conventions used. Solvers should not be required to 'try everything'", and a hunt may
break a convention only if it "should ideally be made clear to solvers" (S2223-16, HC2 and the
conventions note). The same guide publishes the conventions as a list a maker can check: hints and
confirmation points are "designed into a puzzle" (GC2), there is "no extraneous information" and "key
information provided should all be used" (GC3/GC3′), and clue order is alphabetical exactly when it is
unimportant (CC3/CC3′) (S2223-16, conventions pages).

**R12 (dated 2024). A public event can be read as a worked example of the whole doctrine.** GCHQ's 2024
challenge, with its card, hint sheet and answers, is the most complete modern instance found:
seven puzzles each yielding a landmark (BUCKINGHAM PALACE from Buck+King+Ham+Pal+Ace; BLACKPOOL TOWER by
deleting six colour-phrases), a card-front grid that assembles the seven names into the final message,
one pre-written hint per puzzle, and three further hidden layers that are optional. At least one of
those layers is inside the artwork: the card's border is 8-bit binary and decodes to "seasons greetings"
repeated between slash separators (F2223-75). The seven answers are BUCKINGHAM PALACE, BLACKPOOL TOWER,
UNIVERSITY OF CAMBRIDGE, EDINBURGH CASTLE, GIANTS CAUSEWAY, STONEHENGE and PRINCIPALITY STADIUM, and the
assembled message is "UNITED IN PROTECTING THE KINGDOM"; one puzzle's plaintext is itself an acrostic that
names its own mechanism — "primarily, leading and initially are clues to look at the first letters"
(F2223-82). The Chief Puzzler's
public claim is a fairness claim:

> "you do not have to be a genius or top of the class to solve them – you just have to be able to work in
> a team" (S2223-8)

and the hints are *derivations*, not answers — "The letter in the top left box is E, as that is the only
letter in both GHEE and DENIM" (S2223-10). Note also the self-referential joke on the news page,
"[Can you find a secret message in Colin's quote?]", which is a maker telling the reader that an
unannounced extra layer exists in the prose itself. The 2023 card repeats the architecture — seven
puzzles, a card-front grid whose letters assemble the message — and the archive labels it "what we
described in 2023 as our 'hardest yet'", with a separate "Check your answers" sheet (S2223-29) that
prints the seven words with their derivations and then indexes letters through the card's icons to
YULETIDE / FELICITATIONS (S2223-31). Advertising the difficulty band, and publishing the key afterwards,
are both fairness signals: the solver knows what they are attempting and how it will be scored. Dudeney
made the opposite choice deliberately: his problems are "not arranged in any order of difficulty--and this
is intentional, for it is well that the solver should not be warned that a puzzle is just what it seems to
be" (F2223-81). Both choices are defensible; what the canon forbids is an *unannounced* difference between
what the puzzle looks like and what it is.

**Which rules are stated as rules, and which are only practice.** Stated explicitly, in the imperative:
Dudeney's trick licence and wording rule (1919); Kim's definition and "show the alphabet" fix (2006); the
"all necessary information" slide rule and the "insight too obscure ⇒ unfair" test (Kim/Gibson); Wilson's
"never lead a solver down a false path" plus its "checkpoints" prescription (2014); ExtraTricky's
"all the information ⇒ extractable" and "consistency is what fair means" (2016); fortenforge's "one unique
answer, or publish an enumeration". Demonstrated only in practice, with no rule stated: Loyd's prize-set
device and his rebus-sound convention (1914, 1924), and the entire GCHQ package — hints, ten-minute
budget, assembled landmark answers, optional extra layers — none of which is accompanied by a published
statement of *why* it is fair, only the Chief Puzzler's claim that it is accessible. That split is itself a
finding: the makers who wrote about puzzles wrote rules; the makers who made a mass-market event wrote
artefacts.

## Stage 3. Lateral thinking and ambiguity

| ID | Body read | Value |
| --- | --- | --- |
| S2223-17 | [Wikipedia, "Situation puzzle", accessed 2026-12-01](https://en.wikipedia.org/wiki/Situation_puzzle) | The genre's framing in one place, including its critics. Thin as a source (an encyclopedia summary; the "critics note" sentence is unsourced there), used only for the formulation. |
| S2223-18 | [Catalogue review of Sloane, *Lateral Thinking Puzzlers* (Sterling 1991), iri.upc.edu collection note, undated](http://www.iri.upc.edu/people/thomas/Collection/details/51412.html) | A reader's published objection, with a worked example. |
| S2223-19 | [Bad Books, Good Times, "Prepare to be Puzzled: Paul Sloane's Lateral Thinking Puzzlers", 28 May 2014](https://badbooksgoodtimes.com/2014/05/28/prepare-to-be-puzzled) | The harshest published critique found, and it quotes Sloane's own blurb. |
| S2223-20 | [Wu et al., "SPLAT: … Situation Puzzles", EMNLP 2024 / arXiv 2410.06733](https://arxiv.org/html/2410.06733) | How a modern benchmark institutionalises the judging problem. |
| S2223-24 | [Danek & Wiley, "What about False Insights?", *Front. Psychol.* 7:2077, 20 Jan 2017](https://www.frontiersin.org/journals/psychology/articles/10.3389/fpsyg.2016.02077/full) | The empirical check on "obvious once seen". |
| S2223-27 | [Wikipedia, "Lateral thinking", accessed 2026-12-01](https://en.wikipedia.org/wiki/Lateral_thinking) | The thin end of the critique: the underlying theory is itself contested. |

**R13 (undated summary, but the genre's position). The answer is the one the host holds, not the best
one available.**
> "These puzzles are inexact and many puzzle statements have more than one possible fitting answer. The
> goal however is to find out the story as the host has it in mind, not just any plausible answer."
> (S2223-17, lead)

and, in the same article's characteristics list, "Multiple possible answers: Many puzzles allow several
plausible explanations, but the expected solution is the one the host holds in mind" (S2223-17). The
article also records the objection in the terms our record keeps meeting: "Critics note that some puzzles
rely on arbitrary details or cultural knowledge, leading to a 'guess what the author is thinking'
dynamic that can frustrate solvers" (S2223-17).

**R14 (2014, critique). The confirmation is a social one, and it can fail on plausibility.** Sloane's own
blurb, quoted by the reviewer, is that the room "will groan when the obvious answer is revealed"
(S2223-19). The reviewer's objection is that the "obvious" answer can be absurd:

> "Sloane's puzzles only increase in difficulty because the answers become more and more ludicrous."
> (S2223-19)

The catalogue note makes the same point with a worked case — an early puzzle whose answer is that the
bomber was flying upside-down:

> "some of the puzzles have not an ingenious answer, but an implausible one. It works, but it makes no
> sense. … anyone who seriously tries to answer that puzzle would discard the given answer as making no
> sense." (S2223-18)

That is exactly the failure mode of a short claimed read: it "works" formally and fails on sense, and the
only available arbiter is the setter's answer key.

**R15 (2024). The judging problem is now solved by giving the judge the reference answer.** SPLAT
formalises the genre as a two-party game: the player asks, the judge answers only yes/no/irrelevant and
holds the reference scenario, and a solution counts when it "semantically aligns" with that reference
(S2223-20). The paper also states the genre boundary that matters for us: "If a puzzle can be solved
without the judge's guidance, it typically resembles a regular puzzle requiring specific knowledge more
than lateral thinking skills" (S2223-20). In other words: where there is no judge and no key, the genre
expects the puzzle to be answerable from information alone — the Dudeney/ExtraTricky rule again.

**R16 (2017, empirical). "It felt obvious once I saw it" is not a valid confirmation.** In Danek &
Wiley's study of 35 magic tricks, 70 participants offered 1,778 solutions of which **63.2% (1,124) were
incorrect**, and **37% of those incorrect solutions (417) drew "aha" ratings above the average for correct
solutions**. Their conclusion:

> "these results cast some doubt on the assumption that the occurrence of an Aha! experience can serve as
> a definitive signal that a true insight has taken place." (S2223-24)

The design literature's test — the solver should "want to kick yourself", the answer should be "obvious
once seen" — is therefore a claim about the *maker's* intention, not an instrument the solver can use to
certify a reading.

**R17 (thin). The genre's underlying theory is itself contested.** The encyclopedia entry on lateral thinking
records that "Critics have characterized lateral thinking as a pseudo-scientific concept, arguing de Bono's
core ideas have never been rigorously tested or corroborated" (S2223-27). Recorded only so the note does
not treat the genre's own rules as settled science: they are a craft tradition with a live critique.

## Stage 4. Continuation

**C1. A documented puzzle whose trick was found 51 years late: the Zodiac Z340 (solved Dec 2020).**
Blake's first-person account (S2223-25, Wolfram Blog, 24 March 2021) is the clearest case I found where
the missing piece was an *unstated reading order* rather than a key. The team tested 650,000
transpositions; the one that broke it was a "9,9,2-vertical segment, 1,2-decimation transposition", and
the plaintext then fell out under a homophonic substitution that the standard solver could already handle:
"Eureka! After 51 years, we had decrypted some of the Z340" (S2223-25). Two details matter for our
purposes. First, the assumption that blocked everyone was that the message was *only* a substitution, so
the trick was an operation the maker applied and never announced. Second, the confirmation was external
and institutional — the FBI's Cryptanalysis and Racketeering Records Unit endorsed the reading on
5 December 2020 (S2223-25) — which is the answer-key role SPLAT formalises, and which the Eyes do not
have.

**C2. A puzzle whose trick was found twice, 85 years apart, and never published: *Cain's Jawbone*
(1934).** Torquemada's 100-page murder mystery is printed with the pages out of order; the solver must
find the order *and* name the six murdered and their murderers. The article's figures are the useful
part: 100! orders ("9.33 × 10^157"), "there is only one correct order", two solvers in 1935 and a third
congratulated but unpaid, then Unbound's 2019 reissue with a fresh £1,000 prize and a 2020 solution by
John Finnemore (S2223-26). Three design facts follow. The check is internal and global — the pages must
form one continuous narrative — so no key is needed. The answer format is enumerated by the maker
(order plus names), which is Kim's "show the alphabet" and fortenforge's "sequence of blanks" applied to
prose. And the publisher's 2019 condition demanded "the correct order of the pages and a short
explanation of how the solution was obtained" (S2223-26): the *method* is part of the answer, exactly the
shape of the owner's recovery gate. The sting for our record: "The solution to the puzzle has never been
made public" (S2223-26) — a puzzle can be solved, repeatedly, and still be publicly unverifiable more than
ninety years later.

**C3. The fairness contract, stated as a contract.** A self-published design guide met in the lateral-puzzle
search puts the whole doctrine in one paragraph:

> "The designer promises that the answer is reachable and every step fair. No solution should rest on a
> rule the solver was never given. … Fairness is a promise about reachability, not about effort."
> (S2223-22, *The Fairness Contract*, undated, self-published)

The same guide's pay-off chapter states the test that the task itself asks for, quoted as R18 below
(S2223-28).

On the "must not lead us astray" point the same guide takes the permissive line that a decoy is fair only
if it has an exit: "Leading a solver's attention to the wrong thing is fair so long as that wrong thing has an
exit and the exit can be reached. … A red herring is not a lie" (S2223-21). The same guide's lateral
chapter supplies the "honest affordance" test — "The leap is fair only when the world genuinely affords
the action and the affordance is reasonably visible" and "the action cannot depend on outside knowledge
the solver has no way to possess" (S2223-23) — and names the maker's blind spot that no amount of
argument can cure: "the designer cannot un-see the difference" (S2223-23). That last point bears on the
makers' own reported detachment from community work (F2213-32/33): a maker who does not follow the
community cannot know whether the intended check is reachable.

**R18 (undated, self-published; the sharpest statement found of the task's own question). The designer must
be able to write three sentences before building.** From the same guide's chapter on the payoff:

> "Write the click down in one sentence: what does the solver see at the end that they could not see at
> the start? Then name the enabling trigger that makes them see it, and confirm it is specific, findable,
> and necessary. … The third sentence is the confirmation: how, within seconds of the click, does the
> solver know they are right?" (S2223-28)

The same chapter states the tension that the owner's "must not lead us astray" names, from the maker's
side: pointing at the answer deletes it — "The designer so badly wants the solver to reach the aha that
the temptation is to point straight at it, and in pointing at it you delete it" — while a leap that is not
afforded is "a guess that happened to land" (S2223-28). This is the closest the literature comes to a
*test* for the three-part account: information present, one specific findable necessary trigger, and an
immediate confirmation.

**C4. Lane 2's named list is now exhausted, and this step's own reading list closes with it.** The three
bodies 2221 could not obtain (Nuboer's 1977 appendices and 1981 supplement; Murray's Admiralty
instruction book; Dunand's *Byblia Grammata*) are not retried here, and the 1900 Gallup worksheets remain
without a public scan. Within this step's own remit, the remaining named items were tried and are
recorded as negatives: the GCHQ *book* (lending-restricted, no search-inside without borrowing), Paul
Sloane's own book prefaces (no public body: Google Books refuses the preview, the Internet Archive holds
metadata only, and the one full-text copy offered online is a pirated upload, which was not used), and
Jed Hartman's 1998 note on the genre (the host stopped answering; the text is known only from a search
rendering and is therefore not counted).

## Stage 5 (second session). Deduction puzzles, cipher puzzles and the modern talk: uniqueness, footholds, and rules that are never broken by accident

| ID | Body read | What it gave |
| --- | --- | --- |
| S2223-35 | [Browne, "Uniqueness in Logic Puzzles", *Game & Puzzle Design* 1(1), 2015](http://gapdjournal.com/style/gapd-sample.pdf) — the journal's public sample PDF | The argument that uniqueness is what makes a deduction puzzle self-checking, Nikoli's stated position against "relative uniqueness", and a worked counterexample where two different solutions are each "deduced". |
| S2223-36 | [Snyder ("drsudoku"), "Slitherlink Rules and Info", *The Art of Puzzles*, 25 Feb 2013](https://www.gmpuzzles.com/blog/slitherlink-rules-and-info) — the "Design rules for contributors" paragraph | A puzzle outlet's contributor code stated in one sentence: unique solution, reachable by logic alone. |
| S2223-37 | [Nikoli, English puzzle page, accessed 2026-12-01](https://www.nikoli.co.jp/en/puzzles) | The publisher's own fairness claims: puzzles that "will not cause solvers unnecessary stress", that need no "special talent", and in which even an expert "may think they have figured out a trick … but then walk straight into a trap". |
| S2223-38 | [National Puzzlers' League, "Cryptograms" (constructing article)](https://www.puzzlers.org/solving-and-constructing/constructing-articles/cryptograms/) — page read from the [2026-07-13 Internet Archive snapshot](https://web.archive.org/web/20260713183844/https://www.puzzlers.org/solving-and-constructing/constructing-articles/cryptograms/) after the live URL returned 404 | The only quantified fairness rules for a substitution cipher found in this step: 75–90 letters, at most six singletons, at least eighteen distinct letters as a guideline, a title that signals subject but not answer, and a requirement that the ciphertext not itself be a clue. |
| S2223-39 | [Lewis & Leban, "How to Solve Cryptograms", Puzzazz, accessed 2026-12-01](https://www.puzzazz.com/how-to/cryptograms) | One sentence that states the canon's accident rule for a cipher genre: rules may be broken by a trick, "but you should never find them violated accidentally". |
| S2223-40 | [Bycer, "A Study Into Puzzle Design", *Game Developer* blog, 30 Aug 2018](https://www.gamedeveloper.com/design/a-study-into-puzzle-design) | The "unspoken contract" formulation, the three questions a fair puzzle must answer, and the distinction between internal and designer logic. |
| S2223-41 | [GCHQ, *The GCHQ Puzzle Book* (Penguin 2016; 2024 reissue), publisher's public sample PDF, accessed 2026-12-01](https://cdn.penguin.co.uk/dam-assets/books/9781405970518/9781405970518-sample.pdf) — the Introduction, pp. xvi–xxii, and the start of "Solving Puzzles for Fun at GCHQ" | The 2015 Christmas-card puzzle built to be "not completely solvable by anyone"; the hint policy that lets a solver keep "full credit"; and the statement that the book contains "some hidden, and some with more than one answer". This is the preface the first session could not obtain. |
| S2223-42 | [GCHQ, *The GCHQ Puzzle Book II* (Penguin 2018), public sample PDF, accessed 2026-12-01](https://cdn.penguin.co.uk/dam-assets/books/9781405970501/9781405970501-sample.pdf) — "Introduction to the Puzzles" | The same hint policy restated ("a way in which you can get help without cheating"), plus the setters' advice that the puzzles get easier "once you are tuned into the mindset of the setters". |
| S2223-43 | [Hufkens & Browne, "A Functional Taxonomy of Logic Puzzles", IEEE COG 2019](http://ieee-cog.org/2019/papers/paper_206.pdf) | An academic definition that puts the information condition first: a puzzle "contains all information needed to achieve its own solution". |
| S2223-44 | [Weyer, "Constructing Crosswords: Grid", CommuniCrossings, undated, accessed 2026-12-01](https://communicrossings.com/constructing-crosswords-grid) | The constructor's grid rules as a checklist, including fully-crossed letters, and the convention that a theme puzzle's reveal entry "usually … appears last". Quotes the NYT submission specs; the NYT page itself was blocked. |
| S2223-45 | [Grant, "Designing 10,000 Handcrafted Puzzles for *Islands of Insight*", GDC 2025 slides](https://media.gdcvault.com/gdc2025/Slides/Grant_Elyot_Designing+10%2C000+Puzzles.pdf) | A shipped game's answer to the confirmation problem: a hint that points at the earliest unsolved step or the earliest mistake, and a deliberate "underclued" mode with multiple solutions that became "a fan-favourite feature". |
| S2223-46 | [Allan, "Designing Video Game Puzzles", *Game Developer* blog, 1 May 2017](https://www.gamedeveloper.com/design/designing-video-game-puzzles) | A practitioner's step-listing method; its one use of "fair" is asserted, not specified. Kept as a thin data point on how the working literature talks about fairness. |
| S2223-47 | [Forbeck, "Kickstarting The Maze of Games", *Wired*, 6 Feb 2013](https://www.wired.com/2013/02/kickstarting-the-maze-of-games) — interview with Mike Selinker | No doctrine; one maker statement about an aid that is designed to help and to confound. Kept as thin. |
| S2223-48 | [Nicholson, "Ask Why: Creating a Better Player Experience through Environmental Storytelling and Consistency in Escape Room Design", 2016](https://scottnicholson.com/pubs/askwhy.pdf) — the sections on traps, obfuscation and a-ha moments | The escape-room literature's version of the same rule: traps are allowed but must be cheap, and the effort/inspiration balance is quoted from *Puzzlecraft*. |
| S2223-49 | [Elumir, "13 Rules for Escape Room Puzzle Design", *The Codex*, 15 Aug 2018](https://thecodex.ca/13-rules-for-escape-room-puzzle-design) | A numbered practitioner code with the two rules that matter here: "A Puzzle Should Have One Answer" and "A Puzzle Should Have a Self Validating Answer", plus a worked failure case. |
| S2223-50 | [Traynor, "Puzzle Level Idea Strategies", 14 Jul 2022](https://cwpat.me/misc/puzzle-level-idea-strategies) | A designer's rule for alternate solutions: rather than patch them away, make a second puzzle where the alternate is forced. |
| S2223-51 | [Tatham, *Puzzles* developer documentation, "Writing a puzzle backend", accessed 2026-12-01](https://www.chiark.greenend.org.uk/~sgtatham/puzzles/devel/backend.html) | A generator-level statement of the same rule: parameter sets that cannot yield a sensible puzzle are rejected, and some types carry an explicit "enforce a unique solution" option. |
| S2223-52 | [WFCC, *Codex for Chess Composition*, version Vilnius 2019, ch. III "Soundness"](https://www.wfcc.ch/rules/codex) | A formal adjudication code from a composition genre: the author's solution is the only admissible one, and a second first move makes the work "cooked" and therefore unsound. |
| S2223-53 | [Wikipedia, "Cryptic crossword", accessed 2026-12-01](https://en.wikipedia.org/wiki/Cryptic_crossword) — the Ximenean section | The triad attributed to Azed summarising Ximenes (1966): precise definition, fair subsidiary indication, nothing else. Encyclopedia summary, thin, used only for the formulation and its citation. |
| S2223-54 | [Alberich, "Ximenean Cluing", undated, accessed 2026-12-01](https://www.alberich-crosswords.com/articles/ximenean-cluing) | A working setter's one-sentence reduction of the doctrine and his admission that rigour can be overdone. |

**R19 (dated 2015). Uniqueness is the device that makes a puzzle self-checking, and it is a rule the setter and solver share even when nobody writes it down.**
Browne's note is the cleanest statement found of why a unique answer is a *fairness* device and not just a
tidiness preference:

> "It guarantees that challenges can be solved by deduction alone, without guesswork or ambiguity, and
> means that the setter and solver are both playing from the same rule set without the need to make
> assumptions about implied or hidden rules. Further, uniqueness makes challenges self-checking; if the
> player has deduced a solution, then it must be the correct one." (S2223-35, §4)

He then makes the point our own record most needs, because the Eyes do have several ciphertext-equivalent
readings: a rule can be in force without being printed. "A serious problem with deduction by relative
uniqueness is that it does not work unless the solver also knows that this rule is in force, but
uniqueness is generally assumed for such puzzles rather than explicitly stated" (S2223-35, §3). The
practical consequence: the Eye material may legitimately rely on an unstated convention *provided the
convention is one the genre shares by default*; it may not rely on a convention invented for this puzzle
alone. Nikoli's own position, as Browne reports it, is categorical — uniqueness "should not be exploited
in this way" — and the designer he quotes adds the maker's half: "Puzzle creators, not only solvers,
mustn't defy rules, either" (Higashida, quoted at S2223-35, §3).

**R20 (dated 2015). Where several solutions exist, the solver can only recover the setter's by repeating the setter's order — so "the only consistent reading" is not a confirmation.**
Browne's Slitherlink counterexample is exactly the failure mode of every capped Eye search that leaves two
readings standing:

> "To derive the same solution as the setter, the solver would have to follow the same sequence of
> decisions in the exact same order, but there is no way to enforce this in practice." (S2223-35, §3.1)

His two "deductions" reach *different* solutions from the same puzzle by choosing a different ambiguous
cell first, which is the structural reason a search order can manufacture a false confirmation. This is a
sharper statement than the lateral-thinking critique in Stage 3: it does not say the maker is arbitrary, it
says the *method* cannot pick between readings, so the puzzle must supply the pick.

**R21 (undated rules, page revision 2025; the only quantified cipher-fairness code found). A substitution puzzle is made fair by leaving footholds, and the numbers are published.**
The NPL's construction rules are introduced as rules "designed to ensure that they are fair to the solver",
and then give quantities rather than adjectives:

> "Each crypt must contain from 75 to 90 letters in all. … You may have no more than six singletons in a
> crypt. … A good general guideline is that at least 18 different letters must be used." (S2223-38)

Three further clauses are fairness devices in the same sense: the title must give "some indication of the
crypt's subject or theme, but not so directly as to give away the answer"; the ciphertext "should not
itself be a clue — in other words, the puzzle should be just as hard or easy with ciphertext ABCCDBE"; and
"the more obscure the message, the more important it is to play fair with the solver". Puzzazz supplies the
matching solver's rule of thumb for the *deliberate* exception: "puzzle constructors love to add tricks, so
you might find rules violated from time to time, but you should never find them violated accidentally"
(S2223-39). Together they give a test the record can apply to any claimed Eye mechanism: a violation of an
observed law (the no-doubles pattern, the flat counts) is admissible only if the trick needs it, and never
as noise.

**R22 (dated 2016). An official maker built a puzzle designed not to be fully solvable, called it fair, and judged partial solutions on their reasoning.**
The GCHQ book's own history of the 2015 Director's Christmas card is the strongest counter-example found
to the assumption that a fair puzzle must eventually be solved by someone:

> "This needed to be something which would appeal to as many people as possible, but which ideally would
> not be completely solvable by anyone. … No one completely solved the puzzle, although six people got
> very close – and three of these were chosen to win prizes based on the quality of their reasoning."
> (S2223-41, Introduction, p. xvii)

Two things follow that bear directly on the owner's statement and on our gate. First, "not completely
solvable by anyone" was a *design goal*, not an accident, so the fact that the Eyes have resisted expert
attack for years is not by itself evidence of unfairness or of a wrong model. Second, the adjudication
rule used when no full solution exists was the quality of partial reasoning — which is the same shape as
the owner's 98%-plus-equivalence gate, and the same shape as *Cain's Jawbone*'s demand for the method
(F2223-41).

**R23 (dated 2025). The confirmation solvers actually want is "check my work so far", and multiple solutions can be shipped deliberately.**
Grant's postmortem reports both halves from a shipped commercial puzzle game. The hint system highlights
"the location of the earliest step not yet filled in by the player" if the player is on track, or "the
earliest mistake" if not, and he lists the requirement and the shortfall plainly: it "Requires the puzzle
to have a logical solution path", and "A 'check my work so far' would have been better for many"
(S2223-45). Separately, "underclued grids", inspired by "one cell sudoku", are puzzles deliberately left
with more than one solution to "force players into a logical mindset"; they "turned out to be a
fan-favourite feature" (S2223-45). This is the modern design literature accepting exactly the position
Stage 3 found in lateral puzzles — ambiguity is tolerable when the *path* is forced — while the older
deduction canon (R19) insists the endpoint be unique. The two positions are compatible if what is doing
the confirming is the incremental check rather than the uniqueness of the end state.

**R24 (dated 2018). The practitioner's "unspoken contract", and the three questions.**
Bycer's essay states the contract in one sentence and then operationalises it:

> "Great puzzle design is about an unspoken contract between the designer and the player—with the
> assumption that the player is given all the information they need to solve it, and it's just a matter of
> parsing it out." (S2223-40)

His three questions — "What is my Goal?", "What's stopping me?", "What do I have to Work With?" — are a
fairness test that a solver can apply without the maker: if any of the three cannot be answered from the
material, the puzzle is unfair in his sense. He also names the failure mode that matches our record's
"designer logic" worry: puzzles solved by the designer's private association rather than the world's own
rules feel "arbitrary". That is Dudeney's quibble and Wilson's false path restated for games.

**R25 (dated 2018, with a 2016 companion). The escape-room code is the same doctrine with numbers attached: one answer, a self-validating answer, and feedback before the lock.**
Elumir's thirteen rules are the only numbered practitioner code found in this step that states both
uniqueness and self-validation as *rules*, and his worked example is the cleanest illustration anywhere in
the note of why an alternate reading is a design fault rather than richness:

> "In one room I was in, there was a puzzle sitting on a shelf. The puzzle resolved to the jumble of
> letters: EFHLS. … One answer to this puzzle could be SHELF. … The correct answer was FLESH, which needed
> to be entered into a word lock in a previous room." (S2223-49, rule 3)

His rule 4 supplies the confirmation requirement in the form our record keeps asking for: "When the players
solve a puzzle, they should be confident they have the correct answer without entering it into a device to
validate the answer" (S2223-49), and rule 10 adds feedback as a separate obligation. Nicholson's 2016 paper
supplies the balance rule and the admission that a-ha moments "are also very difficult to playtest, as they
insert an element that can take a few seconds or can stump a team to the point of needing a clue"
(S2223-48). Traynor's 2022 note gives the maker's alternative to patching an ambiguity: "consider making a
second puzzle where that alternate solution is actually forced" (S2223-50) — ambiguity handled by
redesign, not by argument.

**R26 (dated 2019). A competition genre writes the adjudication code down, and it is the strictest version of uniqueness found.**
Chess composition is the one tradition here that has an institutional codex with named failure categories,
and it states the rule in a form that maps neatly onto our own adjudication arguments (2221's A1–A10):

> "Every chess composition must be capable of being solved only by the author's solution. Special features
> of the author's solution (such as multiple solutions …) should be expressly stipulated." (S2223-52, art. 8)

A second first move makes a work "cooked" (art. 9), a second continuation after the first move is a "dual"
(art. 10), and either makes it "unsound" (art. 13). Two things are worth borrowing. First, the codex
distinguishes *where* the ambiguity sits — before the first move (fatal) versus after it (tolerated in some
genres) — which is a distinction the Eye record could use: a shared opening is the "first move", and a
reading that is ambiguous only after it is a different class of defect from one that forks at the start.
Second, the codex's remedy is *declaration*: special features "should be expressly stipulated", i.e. the
maker must announce that this work has several solutions. That is the same fix as Kim's shown alphabet and
fortenforge's enumeration, arriving from a genre that adjudicates by committee.

**Which rules are stated as rules (second pass).** The second session adds four rule-sets published as
rules: the NPL cryptogram code (numbers), Nikoli's editorial claims (no special knowledge, no unnecessary
stress), the GMPuzzles contributor code (unique, logic-only), and the NPL/Puzzazz accident rule. It adds
one rule stated as a *finding* about players rather than a prescription — Grant's "check my work so far" —
and one rule that is only practice, with no rule attached: GCHQ's "not completely solvable by anyone",
which is described but never justified. The earlier split therefore holds and sharpens: makers who write
*about* puzzles write rules; makers who ship *events* ship artefacts; and the one thing the event makers
state as a goal is that the puzzle may be unsolvable in full.

## What the canon predicts about nine messages, eighteen matched windows, and no readable text

These are *predictions of the design literature*, not findings about the Eyes. Each names the source that
generates it and the cheapest way it could be contradicted. None was tested.

**P1. All information present ⇒ the puzzle must be decodable from the glyphs alone.** The canon's first
obligation (ExtraTricky 2016; Kim's "give all necessary information") says a solution may not rest on a
rule the solver was never given. Prediction: a correct Eye model uses only the 1,027 published glyphs,
their nine bodies, the 83-value inventory and the visible geometry (shared openings, the eighteen matched
windows). A model that needs an unstated external datum — a room, a sound, a lore text, a hidden key
document — is out of contract even if it produces text. Contradiction would be a documented maker
statement supplying an in-game key and a working decode from it.

**P2. A trick is legitimate only if the plain reading is *proved* impossible.** Dudeney 1919 ties the
licence to "no solution without the trick"; nothing in the canon licenses a trick merely because an
attack has not succeeded. Prediction: any Eye "the trick is X" proposal should be accompanied by a proof
that the obvious reading (per-position substitution, or a plain 83-card read) has no solution — for
example a parity or capacity contradiction on the observed no-doubles law — rather than by a solver cap.
The record's many capped runs are therefore UNKNOWN, and should not be read as evidence *for* a trick.
ExtraTricky adds the other half: the overlooked assumption may be the solver's, not the puzzle's, since
solvers carry "rules that only exist in the solver's mind" (F2223-66). Knox adds a preparation rule that
bears on any unprecedented device: twins and doubles "must not appear unless we have been duly prepared for
them", because "the dodge is too easy, and the supposition too improbable" (F2223-78). If the Eye trick is
something no other cipher uses, some element of the 1,027 glyphs should have prepared the reader for it.

**P3. The pre-answer check should be redundant, local and public.** Wilson's "checkpoints", the
crossword's letter-matching, GCHQ's assembled landmark names, the treasure hunts' on-site confirmers and
2209's 65/78 all describe the same thing: the solver can be sure before the answer is announced. In the
Eye material the only candidate redundancy is the eighteen matched windows under partial relabelling.
Prediction: under the correct trick, more than one window should become consistent *simultaneously* under
one shared convention, and the consistency should be visible without a language score. The absence of any
such joint consistency so far is evidence that the current frames are wrong — not that the text is
unreadable. Cain's Jawbone sharpens this: there the check was global (the hundred pages must form one
continuous narrative), which is why a single page order could be certified at all. For the Eyes the
analogue is that all nine bodies must read under one convention, not one window at a time. Knox's
definition adds a temporal clause: the elements must be "clearly presented … at an early stage"
(F2223-71), so a check that only becomes available in the ninth body would leave the first eight wasted.

**P4. Ambiguity is only tolerable where a key exists.** The genres divide exactly on this: answer-checked
puzzles demand uniqueness or an enumeration (fortenforge), while lateral puzzles accept "many possible
fitting answers" and confirm with the setter's yes/no (Sloane's genre; SPLAT's judge). The Eyes have no
judge, no key and no enumeration. Prediction: the literature expects *permanent, unresolvable* dispute
over short claimed Eye reads — precisely the Dorabella pattern recorded in 2221 — and expects the only
admissible test to be re-encryption plus independent prediction. That is the shape of the owner's gate,
and the canon supports the gate rather than replacing it. Cain's Jawbone is the limiting case: solved by
at least four people since 1935, and still not publicly verifiable, because the solution was never
released (F2223-41). A puzzle can be solved and remain unjudgeable at the same time.

**P5. "Obvious once seen" cannot certify a read.** With 37% of wrong solutions drawing above-average
"aha" ratings (Danek & Wiley 2017), the kick-yourself test is a statement about the maker's intent, not
an instrument. Prediction: any Eye reading defended by "it is obviously right once you see it" should be
treated as unconfirmed until it re-encrypts every message and predicts something not used in fitting.

**P6. Fairness is reachability, not effort — so the difficulty is not itself a defect.** If the contract
is "the answer is reachable and every step fair" (S2223-22), then a puzzle that resists expert attack for
years is still fair, and the 98%-plus-equivalence gate is the right shape of test. Dudeney said the same
in 1919: "it does not follow that a puzzle that has conditions that are easily understood by the merest
child is in itself easy" (F2223-64). The one thing the canon forbids is a *false path with no exit*: a decoy that consumes the solver's evidence and cannot be
resolved. Prediction: if an Eye reading depends on a decoy (a wrong alphabet order, a wrong reading
direction), there should exist a later, independent element that forces the correct one.

**P7. Nothing supplied may be wasted.** Wilson's elegance rule says "an elegant puzzle wastes nothing" and
that a stuck solver should be able to "look at what they haven't used yet, and use it" (F2223-54). The Eye
text has parts every model so far treats as decoration: the first glyph of each body (the c0 column), the
headline the nine bodies share, and the fifteen header positions counted separately in the record.
Prediction: the correct model assigns a role to those parts — a seed, a reset, an indicator, a framing
marker — rather than dropping them. A model that decodes the body while leaving the c0 and header positions
unexplained is, by this rule, incomplete.

**P8. A capstone should not need every feeder.** Wilson's meta rule: solvable with about three-quarters of
the answers, and "it definitely shouldn't require all of them", because one broken feeder must not block the
capstone (F2223-87). If the nine Eye bodies are nine feeders to one convention, the canon predicts the
convention should be confirmable on a subset — roughly six of nine, and certainly not all nine. Prediction:
a correct model can be checked by three bodies read consistently, with the rest as confirmation. A model
that only "works" when all nine are taken together is, by this rule, under-determined rather than elegant.

**P9. Where readings are ciphertext-equivalent, the confirmation cannot be "it is the only consistent solution".** Browne's 2015 result (R20) says that when several solutions exist the solver can only recover the setter's by repeating the setter's decision order, which no solver can be required to guess. The record already knows that ring-type near-class models admit thousands of ciphertext-equivalent plaintexts. Prediction: a correct Eye trick must produce an *order-independent* confirmation — a property of the whole ciphertext that is the same whichever window or body the solver starts from, the way the no-doubles law is order-independent. Cheapest contradiction: find that the eighteen windows only agree under a convention that depends on which window is fitted first.

**P10. A fair substitution would have left footholds, and the Eyes' counts are the opposite.** The only quantified cipher-fairness code found (R21) caps singletons at six and asks for at least eighteen distinct letters in a 75–90-letter crypt. With 83 values over 1,027 glyphs and nearly flat counts, almost every label is used about a dozen times — so
the Eyes are *not* short of repetition. But the arithmetic also cuts the other way, and it is worth stating
plainly: a fair cryptogram has one ciphertext symbol per plaintext letter, so ~27 symbols for English or
~30 for Finnish, whereas the Eyes use 83. A one-to-one substitution is therefore excluded by the inventory
alone unless most labels are synonyms for the same letter (a homophonic cipher) or the mapping is
state-dependent. Either way the footholds cannot be letter-frequency footholds of the cryptogram kind;
what the Eyes lack is any repeated structure that behaves like a word. Prediction: the footholds, if any, are in the geometry (the eighteen windows, the shared openings), not in label frequency; a model whose only evidence is frequency is out of contract before it starts. Cheapest contradiction: exhibit a frequency-based statistic on the published glyphs that predicts continuation in a held-out window.

**P11. "Never violated accidentally" makes the no-doubles law evidence, not noise.** The cipher genre's own rule (R21, F2223-98) is that a maker may break a rule on purpose but must never break it by accident. Prediction: the no-adjacent-doubles property of the nine bodies is either the deliberate signature of the mechanism or an artefact of how the glyphs were produced; it should not be treated as a coincidence to be averaged away. Cheapest contradiction: a documented maker statement that the glyph stream was filtered mechanically for aesthetics, which would make the law a production artefact rather than a cipher property.

**P12. "Not completely solvable by anyone" is compatible with fair, so non-solution is not evidence.** GCHQ's own 2015 card was designed so that it would "ideally not be completely solvable by anyone", and the prizes went to the closest reasoners (R22). Prediction: no argument of the form "a fair puzzle would have been solved by now" is admissible for the Eyes; the admissible arguments are about the material, and the gate's shape (98% plus certified equivalence — a reasoning-quality test) is the one this precedent supports. Cheapest contradiction: a maker statement that the Eyes were meant to be fully solved by an ordinary solver in one sitting.

**The three-part account, itemised against the Eye record.** The task names three parts — all information
present, one overlooked assumption, a decisive confirmation once the trick is seen — and the sources give
each a testable form. This table is the answer in one place; nothing in it was run.

| Part | What the canon actually requires | Eye instantiation | Cheapest contradiction |
| --- | --- | --- | --- |
| All information present | Rules must give "all necessary information (not too much, not too little)" (S2223-6); "if you have all the information, then you can extract the entire answer" (S2223-14); nothing may rest on a rule the solver was never given (S2223-22) | The 1,027 glyphs, nine bodies, 83-value inventory, shared openings and the eighteen matched windows; no room, sound or lore text needed | A model that needs an unstated external datum, or that leaves part of the supplied inventory unused |
| One overlooked assumption | A trick is licensed only when the plain reading has no solution (F2223-3); the override must be indicated, not merely available (S2223-7); a permitted freedom is legitimate only if the statement left it open (F2223-45) | Exactly one convention is wrong: a reading direction, an alphabet order, a clock, or a gauge | A proof that the plain reading *is* solvable, which would make any "trick" a quibble |
| Decisive confirmation | A check must fire before the answer (S2223-13/F2223-16); an enumeration or assembly step supplies it where the phrase is ambiguous (S2223-15, S2223-11); the maker must be able to say "within seconds … how does the solver know they are right?" (S2223-28) | The eighteen matched windows under one shared convention, and the nine bodies reading together | A correct-looking window that decodes under one convention and not the next, with no element forcing the choice |
| Ambiguity after the fact | Where no key exists, the genre accepts many fitting answers and confirms socially (S2223-17, S2223-20); "obvious once seen" does not certify (F2223-30/31) | No judge, no key, no enumeration; every short read is arguable | A claimed read that re-encrypts everything and predicts something it did not fit |

## Information

| ID | Kind | Statement and locator |
| --- | --- | --- |
| F2223-1 | definition | Dudeney divides puzzles into those "built up on some interesting or informing little principle" and those that "conceal no principle whatever" (S2223-1, Introduction). |
| F2223-2 | design rule | The same introduction requires conditions to be "at once clear and exact and not so prolix as to destroy all interest" (S2223-1). |
| F2223-3 | design rule | Dudeney: a trick is "perfectly legitimate" only "if there happens to be no solution without the trick"; solvers should not "hastily assume" a catch, and quibbling is "the last resort of the defeated" (S2223-1). |
| F2223-4 | maker practice | Dudeney closes loopholes by name in the answers: "there is no trick, such as folding the paper" (S2223-2, Problem 258). |
| F2223-5 | maker practice | Where an advertisement puzzle has no honest answer, Dudeney prints the best quibble and asks "What is the best answer the reader can devise that may be held to comply" (S2223-2). |
| F2223-6 | maker practice | Dudeney's answer to the eight-odd-node puzzle concedes a solution "by a trick, overriding the conditions as understood" (S2223-2). |
| F2223-7 | design device | Loyd's 1914 prize puzzles are identified by the absence of a printed solution, so the set is discoverable as a property of the book (S2223-3, "Notes"). |
| F2223-8 | design rule | Loyd's 1914 preface treats puzzles as "mental gymnastics" and dedicates the book to schoolchildren (S2223-3). |
| F2223-9 | definition | Loyd's 1924 rebus is "a word or name, represented pictorially by any sort of object … the spelling or pronunciation of which is similar to that of itself" (S2223-4). |
| F2223-10 | design rule | Loyd: "A solution is gained by reasoning along straight lines; by ingenuity and cleverness" (S2223-4). |
| F2223-11 | definition | Kim: "1. A puzzle is fun, 2. and it has a right answer" (S2223-5). |
| F2223-12 | design rule | Kim: the definition "doesn't insist that there be only one right answer", and the fix for a leak is "showing the particular alphabet of letters I have in mind" (S2223-5). |
| F2223-13 | design rule | Kim's GDC steps, as printed: rules "must be precise, give all necessary information (not too much, not too little)" (S2223-6). |
| F2223-14 | design rule | "You mustn't require an insight that's too obscure, or it will feel unfair"; the maze-with-knocked-down-walls example requires the maker to indicate that the override is possible (S2223-7). |
| F2223-15 | design rule | Puzzle author "should never intentionally lead a solver down a false path", and should eliminate false paths; excessive irrelevant information produces "guess what the author is thinking" (S2223-13, §3a). |
| F2223-16 | design rule | Authors should "add 'checkpoints' where the solver gets some sort of feedback that they are doing the right thing"; a crossword is "all mini-'checks'" (S2223-13, §3b). |
| F2223-17 | design rule | "If you have all the information, then you can extract the entire answer"; internal consistency "is more or less what it means for a puzzle to be 'fair'" (S2223-14). |
| F2223-18 | design rule | Where an answer phrase is ambiguous, publish "an explicit answer enumeration or sequence of blanks" so the puzzle has one unique answer (S2223-15). |
| F2223-19 | convention | Hunt solvers should not be required to "try everything"; conventions may be broken only if made clear (S2223-16, HC2). |
| F2223-20 | event practice | GCHQ 2024: seven puzzles each yield a UK landmark, assembled on the card front into the hidden message, with three further optional hidden layers (S2223-9, S2223-11, S2223-12). |
| F2223-21 | event practice | GCHQ supplied one hint per puzzle and encouraged their use; the hints are worked deductions, e.g. the E in the top-left box follows from GHEE and DENIM (S2223-10, S2223-12). |
| F2223-22 | event claim | GCHQ's Chief Puzzler: "you do not have to be a genius or top of the class to solve them" (S2223-8). |
| F2223-23 | event joke | The GCHQ 2024 news page carries the aside "[Can you find a secret message in Colin's quote?]", announcing an unannounced extra layer in its own prose (S2223-8). |
| F2223-24 | genre position | Situation puzzles "are inexact and many puzzle statements have more than one possible fitting answer"; the goal is the story "as the host has it in mind, not just any plausible answer" (S2223-17). |
| F2223-25 | critique | The genre attracts the objection that it becomes "guess what the author is thinking" through arbitrary details or cultural knowledge (S2223-17). |
| F2223-26 | critique | A catalogue review of Sloane 1991: some answers are "not an ingenious answer, but an implausible one. It works, but it makes no sense", with the upside-down bomber as the worked case (S2223-18). |
| F2223-27 | critique | A 2014 review: Sloane's answers "become more and more ludicrous", while quoting Sloane's own promise that the room "will groan when the obvious answer is revealed" (S2223-19). |
| F2223-28 | method | SPLAT (2024) formalises situation puzzles as a player-judge game with yes/no/irrelevant answers and a reference scenario; correct = "semantically aligns" with the reference (S2223-20). |
| F2223-29 | genre boundary | SPLAT: a puzzle solvable without the judge's guidance "typically resembles a regular puzzle requiring specific knowledge more than lateral thinking skills" (S2223-20). |
| F2223-30 | empirical | Danek & Wiley 2017: of 1,778 offered solutions to 35 magic tricks, 63.2% were incorrect, and 37% of incorrect solutions (417/1,124) drew "aha" ratings above the correct-solution average (S2223-24). |
| F2223-31 | empirical | The same paper: the results "cast some doubt on the assumption that the occurrence of an Aha! experience can serve as a definitive signal that a true insight has taken place" (S2223-24). |
| F2223-32 | contract | "The designer promises that the answer is reachable and every step fair. No solution should rest on a rule the solver was never given"; fairness is "reachability, not … effort" (S2223-22). |
| F2223-33 | contract | Misdirection is fair "so long as that wrong thing has an exit and the exit can be reached"; "a red herring is not a lie" (S2223-21). |
| F2223-34 | contract | The lateral leap "is fair only when the world genuinely affords the action and the affordance is reasonably visible", and "cannot depend on outside knowledge the solver has no way to possess" (S2223-23). |
| F2223-35 | contract | "The leap should feel inevitable in hindsight, hard to make yet obvious once made" (S2223-23). |
| F2223-36 | maker blind spot | "The designer cannot un-see the difference", so cue salience can only be measured by a solver who has never seen the puzzle (S2223-23). |
| F2223-37 | case | Z340 was solved in December 2020 after 51 years; the decisive step was an unannounced transposition ("9,9,2-vertical segment, 1,2-decimation") found among 650,000 tried, after which a standard homophonic solver finished the text (S2223-25). |
| F2223-38 | case | The Z340 reading was confirmed by the FBI's Cryptanalysis and Racketeering Records Unit on 5 December 2020 — an external answer key (S2223-25). |
| F2223-39 | case | *Cain's Jawbone* (Torquemada, 1934) is a 100-page narrative printed out of order; the article gives 100! ≈ 9.33 × 10^157 arrangements and states "there is only one correct order" (S2223-26). |
| F2223-40 | case | Two readers solved it in 1935 for £25 each and a third was congratulated but unpaid; Unbound's 2019 reissue offered £1,000 and was solved in 2020 by John Finnemore (S2223-26). |
| F2223-41 | case | The 2019 competition required "the correct order of the pages and a short explanation of how the solution was obtained", and "the solution to the puzzle has never been made public" (S2223-26). |
| F2223-42 | critique | The underlying theory of lateral thinking is itself contested: "Critics have characterized lateral thinking as a pseudo-scientific concept, arguing de Bono's core ideas have never been rigorously tested or corroborated" (S2223-27). |
| F2223-43 | design rule | The three-sentence design test: (1) what the solver sees at the end that they could not see at the start; (2) the enabling trigger, which must be "specific, findable, and necessary"; (3) "how, within seconds of the click, does the solver know they are right?" (S2223-28). |
| F2223-44 | design rule | Pointing at the insight deletes it — "The designer so badly wants the solver to reach the aha that the temptation is to point straight at it, and in pointing at it you delete it" — while an unafforded leap is "a guess that happened to land" (S2223-28). |
| F2223-45 | puzzle statement | Dudeney's *Franklin's Puzzle* trick is a permitted translation: the six bottles are not moved, "yet the sixteen need not occupy exactly the same position on the table as before. The square is, in fact, formed one step further to the left" (S2223-1, answer 22). |
| F2223-46 | maker limit | Dudeney on his own 15-row solution: "I cannot rigorously demonstrate that fifteen rows cannot be beaten, I have a strong 'pious opinion' that it is the highest number" (S2223-1, answer 21). |
| F2223-47 | maker instruction | Loyd prints the answers but asks the solver to commit first: "Don't look up the answer until you have worked out what you consider must be the correct solution" (S2223-4). |
| F2223-48 | event practice | GCHQ's 2023 card uses the same seven-puzzle, card-front-assembly architecture, and the archive labels it "what we described in 2023 as our 'hardest yet'", with a separate "Check your answers" sheet (S2223-29). |
| F2223-49 | design rule | Dudeney 1917: traps are intentional — "there is some more or less subtle pitfall or trap … It is good exercise to cultivate the habit of being very wary over the exact wording of a puzzle" (S2223-30). |
| F2223-50 | maker choice | Dudeney 1917 prints "only the mere answers" in many cases, leaving the method to the reader — the opposite of the Cain's Jawbone condition that the method be submitted (S2223-30, S2223-26). |
| F2223-51 | claim | Dudeney 1917: "Every puzzle that is worthy of consideration can be referred to mathematics and logic" (S2223-30). |
| F2223-52 | event practice | GCHQ's 2023 solutions name seven answers (TIME, DAY, PUDDING, TREE, STOCKING, CAROL, FILM), each with its derivation, then say "Each puzzle can be linked to an image on the front of the card, using the icon in the question number", and the indexed letters spell YULETIDE / FELICITATIONS — printed letter-spaced in the sheet, with the second word imperfectly OCR'd (S2223-31). |
| F2223-53 | design rule | "As puzzle-writer, you are ultimately playing to lose"; the goal is "to let the solver emerge victorious", not to win the battle of wits (S2223-13, §1). |
| F2223-54 | design rule | Elegance rule: "an elegant puzzle wastes nothing"; "all of the information is relevant. If the solver is stuck on what to do, they should able to look at what they haven't used yet, and use it" (S2223-13, §4a). |
| F2223-55 | design rule | Intended solution procedure: "After the solver has demonstrated to his satisfaction that it cannot be done in accordance with the conditions as he at first understood them, he should carefully examine the wording in order to find some flaw" (S2223-1, railway-puzzle answer). |
| F2223-56 | design rule | An unstated premise is licensed by uniqueness: "It is not stated that the river did not take its rise in the parish, and since it leads to the only possible solution, we must assume that it did" (S2223-1). |
| F2223-57 | design rule | A datum may be supplied outside the words: the height "was not stated in so many words, but it was none the less clearly indicated to the reader who is sharp in these matters" — in the illustration (S2223-1, donjon-keep answer). |
| F2223-58 | solver rule | "When we sit down to solve a puzzle, the first thing to do is to make sure, as far as we can, that we understand the conditions" (S2223-1, Introduction). |
| F2223-59 | rule | Van Dine 1928, rules 1–2: "The reader must have equal opportunity with the detective for solving the mystery. All clues must be plainly stated and described"; no "willful tricks or deceptions … other than those played legitimately by the criminal" (S2223-32). |
| F2223-60 | design taxonomy | Four named fairness failures: underdetermination (clues fit several answers), obscure-without-recourse (a needed fact with no signposted route), arbitrary selection ("take the third item" when nothing marks the third), and inconsistency (the same clue behaving differently, unsignalled) (S2223-21). |
| F2223-61 | warning | "The seductive failure is the clever rule only you know … From the inside it reads as inevitable; from the outside it is a wall with no handholds. … The solver does not owe you the leap" (S2223-21). |
| F2223-62 | event practice | The 2024 card states the final step only in general terms — "Use the names of these landmarks, and the front cover of the card, to discover what people across all of our GCHQ locations will be this Christmas" — and leaves the mapping to be found (S2223-9). |
| F2223-63 | event practice | The series began publicly in 2021 with "seven puzzles, which increase in difficulty as you progress, before linking each answer to the glowing node on the tree"; 2022 used "seven puzzles based on the seven disciplines" and again required "the design on the front of the card" to finish (S2223-33). |
| F2223-64 | design rule | Dudeney 1919 separates clarity from difficulty: "it does not follow that a puzzle that has conditions that are easily understood by the merest child is in itself easy" (S2223-1). |
| F2223-65 | maker practice | Dudeney 1919 poses a puzzle whose answer nobody knew: for 1,111,111,111,111,111,111 he writes "Nobody in the world knows yet whether that number has a divisor or not" — a maker publishing an open problem as a puzzle (S2223-1). |
| F2223-66 | design rule | Solvers carry "rules that only exist in the solver's mind"; a fair puzzle may break one, and "breaking one of those rules leads the solver to learn more about the underlying mechanisms" (S2223-14). |
| F2223-67 | rule | Knox 1929: "No accident must ever help the detective, nor must he ever have an unaccountable intuition which proves to be right" (S2223-34). |
| F2223-68 | rule | Knox 1929, long form: the detective "must not light on any clues are not instantly produced for the inspection of the reader" [sic]; the widely reprinted short form is "bound to declare any clues which he may discover" (S2223-34). |
| F2223-69 | maker judgment | Knox rules a rival's device unfair, with a reason: "Mr. Milne's secret passage in the Red House Mystery is hardly fair; if a modern house were so equipped … all the countryside would be quite certain to know about it" (S2223-34). |
| F2223-70 | maker judgment | Knox closes with the reader's verdict, not his own: "I wonder if you will think it fair?" (S2223-34). |
| F2223-71 | rule | Knox 1929 defines the form as "a mystery whose elements are clearly presented to the reader at an early stage in the proceedings" — presence is not enough; the elements must be presented before the answer (S2223-34). |
| F2223-72 | maker practice | The 1917 *Amusements* closes the same loophole as the 1919 Canterbury: "no trick or dodge, such as folding the paper, will be permitted" (in the compasses-only problem) (S2223-30). |
| F2223-73 | usage | Dudeney uses "trick" positively for a legitimate arithmetic shortcut: the four-7s problem ends "Can you discover the little trick?" (S2223-30). |
| F2223-74 | usage | Loyd's *Cyclopedia* uses "trick" for a performable feat: "the trick of cutting a five-pointed star with [one] clip with a pair of scissors" (OCR reads "tine"), taught by folding a rectangle of "five by three and [a] half inches" (S2223-3). |
| F2223-75 | event practice | The 2024 card's border is a run of 8-bit binary groups decoding to "seasons greetings" repeated between "/" separators — one of the three extra layers hidden in the card design (S2223-9). |
| F2223-76 | design rule | Dudeney's standard procedure in the 1917 answers: "As the conditions are generally understood, this puzzle is incapable of solution. This can be demonstrated quite easily. So we have to look for some catch or quibble in the statement"; and "In such a dilemma one always has to look for some verbal quibble or trick" (S2223-30). |
| F2223-77 | rule | Knox 1929 on intuition: inspirations are legitimate if the detective "afterwards verifies" them "before he acts on them, by genuine investigation", and "every detail of his thought-process … should be conscientiously audited when the explanation comes along at the end" (S2223-34). |
| F2223-78 | rule | Knox 1929: "Twin brothers, and doubles generally, must not appear unless we have been duly prepared for them. The dodge is too easy, and the supposition too improbable" (S2223-34). |
| F2223-79 | practice rule | Wilson's dos and don'ts: no unclued anagrams, no random ordering (alphabetising tells the solver order does not matter), and "Don't edit puzzles to make them harder. Do edit puzzles to make them easier"; in the 2014 Hunt every puzzle had three editors and two independent testsolves (S2223-13, §6). |
| F2223-80 | design rule | The puzzle must be meant to be solved: "that breakthrough needs to actually happen in order to feel rewarding", and "a puzzle should have a much narrower solution space than possibility space", so random actions do not stumble on the answer (S2223-14). |
| F2223-81 | design rule | Dudeney 1917 arranges puzzles with no difficulty order "and this is intentional, for it is well that the solver should not be warned that a puzzle is just what it seems to be" — the opposite of an advertised gradient (S2223-30). |
| F2223-82 | event practice | 2024, puzzle 7: the decoded text is an acrostic whose first letters give PRINCIPALITY STADIUM, and the text names its own mechanism ("primarily, leading and initially are clues to look at the first letters"); the seven landmark answers assemble to "UNITED IN PROTECTING THE KINGDOM" (S2223-11). |
| F2223-83 | convention | The Singapore guide's published conventions: hints and confirmation points are "designed into a puzzle" (GC2); "no extraneous information" and "key information provided should all be used" (GC3/GC3′); clue order is alphabetical iff it is unimportant (CC3/CC3′); blanks give the answer's length (CC5/CC6) (S2223-16). |
| F2223-84 | rule | Van Dine 1928, rule 15: "The truth of the problem must at all times be apparent — provided the reader is shrewd enough to see it … the solution had, in a sense, been staring him in the face — and … all the clues really pointed to the culprit" (S2223-32). |
| F2223-85 | puzzle statement | Dudeney's Miller's Puzzle secures uniqueness by a minimality clause: "As the Miller has stipulated in effect that as few bags as possible shall be moved, there is only one answer to this puzzle, which everybody should be able to solve" (S2223-1, puzzle 3). |
| F2223-86 | usage | Two senses of "fair" in the canon: equitable division (the cellarman's dole must be "fairly made"; the Manciple asks how the money "shall be fairly divided") versus fair play in the detective sense (information withheld) (S2223-1, puzzles 76 and 65). |
| F2223-87 | design rule | Metapuzzles "should generally be solvable with about three-fourths of the round puzzle answers. It definitely shouldn't require all of them", because a broken feeder should not block the capstone; 66–75% is the stated target (S2223-13, §5c). |
| F2223-88 | design rule | Uniqueness "guarantees that challenges can be solved by deduction alone, without guesswork or ambiguity", keeps setter and solver "playing from the same rule set without the need to make assumptions about implied or hidden rules", and "makes challenges self-checking; if the player has deduced a solution, then it must be the correct one" (S2223-35, §4). |
| F2223-89 | design rule | Relative uniqueness (picking a reading because the alternative would be ambiguous) fails in general: "To derive the same solution as the setter, the solver would have to follow the same sequence of decisions in the exact same order, but there is no way to enforce this in practice"; a three-solution Slitherlink yields two different "deduced" answers (S2223-35, §3.1). |
| F2223-90 | maker position | Nikoli "categorically state that uniqueness should not be exploited in this way to solve Kakuro, or any of their other pure deduction puzzles", yet "uniqueness is generally assumed for such puzzles rather than explicitly stated" (S2223-35, §2–3). |
| F2223-91 | design rule | Quoted from a designer: "Puzzle creators, not only solvers, mustn't defy rules, either" (Higashida, in S2223-35, §3, citing IFIP AICT 333, 2010). |
| F2223-92 | contributor rule | "A Grandmaster Slitherlink will have a unique solution that can be reached by logic alone" — an outlet's published design code for contributors (S2223-36). |
| F2223-93 | maker claim | Nikoli: "Our carefully reviewed puzzles will not cause solvers unnecessary stress. They don't require high levels of knowledge or any complicated hypothesis" (S2223-37). |
| F2223-94 | maker claim | Nikoli: "The expert may think they have figured out a trick the puzzle creator has hidden in the puzzle, but then walk straight into a trap" — traps are authored and expected even in easy puzzles (S2223-37). |
| F2223-95 | fairness code | NPL cryptogram rules "designed to ensure that they are fair to the solver": 75–90 letters; "no more than six singletons"; "at least 18 different letters" as a guideline; "ideally, no more than four proper nouns" (S2223-38). |
| F2223-96 | fairness code | A cryptogram's title must give "some indication of the crypt's subject or theme, but not so directly as to give away the answer" (S2223-38). |
| F2223-97 | fairness code | The ciphertext must not itself be a clue: "the puzzle should be just as hard or easy with ciphertext ABCCDBE" (S2223-38). |
| F2223-98 | solver rule | "Puzzle constructors love to add tricks, so you might find rules violated from time to time, but you should never find them violated accidentally" (S2223-39). |
| F2223-99 | design rule | "Great puzzle design is about an unspoken contract between the designer and the player—with the assumption that the player is given all the information they need to solve it, and it's just a matter of parsing it out" (S2223-40). |
| F2223-100 | fairness test | A fair puzzle must answer three questions from the material alone: "What is my Goal?", "What's stopping me?", "What do I have to Work With?"; puzzles solved by "designer logic" rather than the game's own rules feel arbitrary (S2223-40). |
| F2223-101 | maker practice | GCHQ's 2015 Christmas-card puzzle "needed to be something which would appeal to as many people as possible, but which ideally would not be completely solvable by anyone"; "No one completely solved the puzzle, although six people got very close – and three of these were chosen to win prizes based on the quality of their reasoning" (S2223-41, p. xvii). |
| F2223-102 | maker practice | GCHQ's hints are general topics, not answers: "These are all presented as general hints, not specific to any particular question. Hence by looking at the Hints, you aren't cheating – so you can still give yourself full credit when you solve the puzzle you were stuck on" (S2223-41, p. xxi); the book also says the puzzles get easier "once you are attuned to the mindset of the setters" (S2223-41, S2223-42). |
| F2223-103 | maker practice | The 2015 card's later stages included puzzles "some hidden, and some with more than one answer" — a maker shipping ambiguity inside one published puzzle (S2223-41, p. xvii). |
| F2223-104 | design finding | In a shipped puzzle game, the hint system highlights "the location of the earliest step not yet filled in by the player" or "the earliest mistake"; it "Requires the puzzle to have a logical solution path", and "A 'check my work so far' would have been better for many" (S2223-45). |
| F2223-105 | design practice | "Underclued grids", inspired by "one cell sudoku", are deliberately shipped with more than one solution to "force players into a logical mindset"; they "turned out to be a fan-favourite feature" (S2223-45). |
| F2223-106 | design method | "Forward design": "Design the puzzle's logical steps in the same order that the solver will experience them" (S2223-45). |
| F2223-107 | definition | A puzzle is "a problem with defined steps for achieving one or more defined solutions, such that the challenge contains all information needed to achieve its own solution"; "Puzzles are solved. Games are won" (S2223-43). |
| F2223-108 | convention | Crossword grid rules as a constructor lists them: "Fully-crossed: e.g., each (checked) letter appears in both an Across and Down clue"; a theme puzzle's reveal entry "usually … appears last" (S2223-44). |
| F2223-109 | usage (thin) | A 2017 game-design essay uses "fair" once, as a felt quality — "the solution is cunning but fair" — with no rule attached (S2223-46). |
| F2223-110 | maker intent (thin) | Selinker on the physical bookmark sold with a puzzle novel: "Using it like a guide to mark where you are in the maze as you flip around, it will both help you and confound you" (S2223-47). |
| F2223-111 | design rule | "Too much effort, and the puzzle is busywork. Too much inspiration, and the puzzle is a guessing game. Right in the middle, and the puzzle is worth my time" (Selinker & Snyder, *Puzzlecraft* 2013, p. 7, quoted at S2223-48). |
| F2223-112 | design rule | Traps are allowed in escape rooms but "should not take up too much of the players' time; otherwise, a player who spent a long time on a trap or a red herring can come away … truly disheartened" (S2223-48). |
| F2223-113 | design admission | "The problem with a-ha moments is that they create a frustrating situation for someone who can't come up with the a-ha. They are also very difficult to playtest, as they insert an element that can take a few seconds or can stump a team to the point of needing a clue" (S2223-48). |
| F2223-114 | design rule | Elumir's rule 3, "A Puzzle Should Have One Answer", is illustrated by a puzzle resolving to EFHLS where SHELF and FLESH were both live readings and the wrong one sent players at a secret door (S2223-49). |
| F2223-115 | design rule | Elumir's rule 4: "When the players solve a puzzle, they should be confident they have the correct answer without entering it into a device to validate the answer" — a self-validating answer (S2223-49). |
| F2223-116 | design rule | The same code: "Clue everything. … Eradicate any unknown in your puzzle by giving proper clues"; "I am not there to trick people. I am not there to mislead them. I do not put in roadblocks to ensure a humbling defeat" (S2223-49, rules 1–2). |
| F2223-117 | design practice | "When you or a playtester finds an alternate solution to a puzzle, you may end up editing the puzzle to disallow it, but also consider making a second puzzle where that alternate solution is actually forced" (S2223-50). |
| F2223-118 | design rule | Elumir's rule 6: "Some puzzles get critiqued for being 'too much in the designer's mind'. You can minimize that by having your correlations make sense. Or at least clue the correlation"; his counter-example is a "do-random-action-on-object" puzzle (S2223-49). |
| F2223-119 | design rule | Elumir's rule 11: "It is important to be consistent in your puzzles so the player will learn to trust you. If you constantly mislead them, they will not trust any puzzle you have in the room" (S2223-49). |
| F2223-120 | design observation | The same rule praises *The Witness* for setting "up its rules and elegantly guid[ing] the player through the game using non-verbal communication only" (S2223-49, rule 11). |
| F2223-121 | design rule | Traynor's strategy list includes "Build a setup with some invariant, such as a geometrical invariant, a topological invariant, a sequencing invariant, and build a puzzle around that" (S2223-50). |
| F2223-122 | design rule | Nicholson's "Ask Why" paper (Meaningful Play 2016) argues for "consistency between their genre, setting, world, and challenges", embedding the puzzle in the world so that each clue "suggest[s] the next possible paths of exploration" (S2223-48). |
| F2223-123 | generator rule | In Tatham's puzzle collection, generation parameters "which would not permit generation of a sensible puzzle should be faulted", and some puzzle types have a boolean option "controlling whether it enforces a unique solution" (S2223-51). |
| F2223-124 | generator rule | The same documentation gives a case where uniqueness is *impossible* for a region of the parameter space — "it turns out that it's impossible to generate a uniquely soluble puzzle with wrapping walls and width 2" — so uniqueness is checked at generation and its impossibility is stated as a property of the parameters (S2223-51). |
| F2223-125 | design rule | Nicholson on genre expectation: "While the designer can choose to break the expectation of what a game will contain, this should be done with care. … misrepresenting the genre to the players can lead to frustrating experiences" (S2223-48). |
| F2223-126 | adjudication code | "Every chess composition must be capable of being solved only by the author's solution. Special features of the author's solution (such as multiple solutions …) should be expressly stipulated" (S2223-52, art. 8). |
| F2223-127 | adjudication code | The codex names the failure modes: "cooked" (a solution differing in its first move, art. 9), "dual" (more than one method after the first move, art. 10), "short solution" (art. 11), "no solution" (art. 12); a composition "is unsound if it is cooked or has a short solution or no solution" (art. 13). |
| F2223-128 | design rule | The Ximenean triad, as Azed sums it: "A good cryptic clue contains three elements: a precise definition; a fair subsidiary indication; nothing else" (S2223-53, citing Ximenes 1966). |
| F2223-129 | design rule | A setter's reduction: "it is possible to sum up Ximenes's ideas in one sentence: CLUES MUST BE FAIR"; he adds that minor infringements can be acceptable "if the clueing is imaginative" and the result "still relatively fair" (S2223-54). |
| F2223-130 | design rule | The "nothing else" clause is the same "waste nothing" rule the hunt guides state (F2223-54), but codified in a crossword manual in 1966 — an independent, earlier statement of the elegance doctrine (S2223-53). |

## Ideas

Deferred; none was run. Each states what it predicts about the published glyphs and a rough cost. All use
the published text only; none narrows a cipher family and none touches a fitted key.

| ID | Status | Idea, prediction and cost |
| --- | --- | --- |
| I2223-1 | NOT RUN (gathering) | **The Dudeney audit.** For every "there is a trick here" claim in the record, ask whether it is backed by a proved impossibility of the plain reading or only by a capped search. Prediction: almost all are cap-backed, so a trick claim currently has no standing; the few that are proof-backed (e.g. the no-doubles law) are the ones to build on. Cost: 2–3 h, reading and bookkeeping only, no new data. |
| I2223-2 | NOT RUN (gathering) | **Joint-window consistency test.** Under one shared convention, more than one of the eighteen matched windows should relabel consistently at the same time. Prediction: correct models give ≥2 simultaneous window agreements with no fitted per-window freedom; wrong models give one window each. Cost: 1–2 h on published windows, structural only. |
| I2223-3 | NOT RUN (gathering) | **First-repeat checkpoint.** Wilson's crossword check predicts that the first repeated glyph pair in a window fixes a letter pair, and that a wrong model contradicts it within a few positions. Prediction: the correct frame survives the first repeat with no exception; the current frames should be scored on how early they break, not on final text. Cost: 1 h. |
| I2223-4 | NOT RUN (gathering) | **Inventory-as-alphabet test.** Kim's fix is to show the alphabet; the Eyes already display a flat 83-label inventory that uses every value. Prediction: a legal reading is a bijection on all 83 labels up to the shared gauge, so any claimed text that leaves labels unused or doubles them is out of contract before language scoring. Cost: 1 h, counting only. |
| I2223-5 | NOT RUN (gathering) | **External-datum audit.** List the inputs each candidate Eye model needs; flag any that is not in the glyphs. Prediction: the models that need a room, sound or lore datum are the ones that have never produced a check, consistent with P1. Cost: 1–2 h, bookkeeping. |
| I2223-6 | NOT RUN (gathering) | **False-path exit test.** For each decoy convention in the record (wrong reading order, wrong alphabet), check whether the material later contains an element that forces the alternative. Prediction: the true frame has an exit; the decoys do not. Cost: 2 h, needs the candidate conventions named first. |
| I2223-7 | NOT RUN (gathering) | **Claim-checklist (canon version).** Apply Dudeney R1, Wilson R9, ExtraTricky R10 and Kim R7 as four yes/no tests to any published Eye reading. Prediction: most fail at "all information present" or "no false path" before any scoring. Cost: 1 h per claim, reading only. |
| I2223-8 | NOT RUN (gathering) | **Late-trick analogy test.** Z340's missing piece was an unannounced operation applied before substitution. Prediction: if the Eyes' trick is of that type, the window repeats should be consistent with a single global permutation applied before the label map — a cheap structural check on the published windows. Cost: 1–2 h, no fitting. |
| I2223-9 | NOT RUN (gathering) | **Three-sentence audit.** For any candidate Eye model, write the click sentence (what becomes visible), the trigger sentence (the specific, findable, necessary element that makes it visible), and the confirmation sentence (how the solver knows within seconds). Prediction: no current Eye model can complete all three, which is why every claimed read needs a scorer; the correct one should. Cost: 1 h per model, reading only. |
| I2223-10 | NOT RUN (gathering) | **Global-continuity check (Cain's analogue).** The strongest historical check was that a single ordering made 100 pages read continuously. Prediction: a correct Eye trick makes all nine bodies read under one convention, so the cheapest disconfirmation of any proposed trick is that it decodes one body and not the others. Cost: 1 h per trick proposal, structural. |
| I2223-11 | NOT RUN (gathering) | **Singleton/foothold audit.** The only quantified cipher-fairness code caps singletons at six and asks for ≥18 distinct letters in 75–90 letters. Prediction: the Eyes have far more repetition than a fair cryptogram and still no word-shaped foothold, so the correct model must create footholds structurally; a model that needs frequency footholds is out of contract. Cost: 30–60 min, counting only, no fitting. |
| I2223-12 | NOT RUN (gathering) | **Order-independence test.** Browne's relative-uniqueness failure says a confirmation that depends on search order is not a confirmation. Prediction: the correct convention makes the eighteen windows agree whichever window is fitted first; the current frames do not. Cost: 1–2 h, structural, published windows only. |
| I2223-13 | NOT RUN (gathering) | **Deliberate-vs-accidental audit.** The genre rule is that a broken rule must be the trick, never an accident. Prediction: either the no-adjacent-doubles law is a designed signature (and should interact with the mechanism) or it is a production artefact; if neither, the law is being mis-modelled. Cost: 1 h, reading plus counting. |
| I2223-14 | NOT RUN (gathering) | **Title test.** A fair cipher puzzle's title indicates the subject "but not so directly as to give away the answer". Prediction: the shared opening glyph and the fifteen header positions are a title-like pointer to the subject (a key, a place, a language), not the answer itself; testing means asking whether the header can be read as a subject-naming token under any candidate convention. Cost: 1–2 h, structural. |
| I2223-15 | NOT RUN (gathering) | **"Check my work so far" inventory.** The shipped-game finding is that solvers want a local, incremental check, and that underclued puzzles work when the *path* is forced. Prediction: the Eyes should offer at least one body or window that can be checked on its own before the whole is read; the cheapest test is to ask which single body has the most self-consistent internal repetition. Cost: 1 h, counting only. |

## Found, not read

- *The GCHQ Puzzle Book* (Penguin, 2016) — the preface was the target; the Internet Archive copy is
  lending-restricted (`gchqpuzzlebook0000unse`, `access-restricted-item: true`) and its search-inside
  endpoint refused without a borrowing session. The event pages and the 2024 challenge were read instead.
- Paul Sloane, "The Top Ten Lateral Thinking Puzzles", *BBN Times*, 16 Nov 2021 — direct fetch returned
  HTTP 403; the page text appeared only as a search rendering, so it is not counted. Its argument (that
  "for any puzzle it is possible to construct various answers which fit", and that the proper answer is
  "the most apt and satisfying") is consistent with F2223-24 but is not used as a source here.
- Sloane & MacHale, *Improve Your Lateral Thinking* (Sterling 1995) — the introduction states the genre's
  rule directly ("not just any possible answer, but the answer given"), but the only full text offered
  online was a pirated upload, which was not used. Google Books (403) and the Internet Archive
  (metadata-only record `isbn_9780806944562`) gave no public body.
- Jed Hartman, "'Lateral thinking' puzzles?" (kith.org; page dated 1998) — host closed the connection on
  two attempts; the text is known only through a search rendering and is not counted. Its distinction
  (a good situation puzzle has "a clear definite best answer (even if there are other answers that fit)")
  would have supported F2223-24.
- Scott Kim, "How to Invent Puzzles" (2006) — the `.ppt` downloaded from the Wayback Machine (4.8 MB) is
  in legacy OLE format and no converter was available locally; not read, not counted.
- *Lateral Thinking Puzzlers* (Sterling 1991/1992) Google Books preview — HTTP 403.
- The Detection Club's oath (1930, written by Dorothy L. Sayers) — known here only through the design
  guide's quotation (S2223-21) of its refusal of "Divine Revelation, Feminine Intuition, Mumbo Jumbo,
  Jiggery-Pokery, Coincidence, or Act of God". Knox's Decalogue itself was read (S2223-34); the oath's
  primary text was not.
- Gardner's introductions to the Sam Loyd collections (*Mathematical Puzzles of Sam Loyd*, 1959/1960; *More
  Mathematical Puzzles of Sam Loyd*, 1960) — the Internet Archive copies are lending-restricted and their
  `.djvu.txt` endpoint returns HTTP 403 (`mathematicalpuzz0002mart`, `moremathematical00gard`,
  `moremathematical0000mart_j5r7`). Gardner is therefore present here only through his 1967 Dudeney
  edition (S2223-2).
- The 2021 and 2022 GCHQ cards themselves — only the archive summaries were read (S2223-33); the 2024 and
  2023 cards, hints and answers were read in full.
- *The Moscow Puzzles*, Smullyan's puzzle books and Gardner's *Aha! Insight* / *Aha! Gotcha* prefaces —
  not attempted; the canon's rule set was already saturated by S2223-1 to S2223-7.

- *The New York Times* crossword submission guidelines (page dated 18 Oct 2021) — the primary specs page
  returned HTTP 403 ("Please enable JS and disable any ad blocker"); the rules are present here only as
  quoted by S2223-44, and are not counted as a separate source.
- Atlas Obscura, "Inside Japan's Cult-Favorite Puzzle Laboratory" (article on Nikoli) — blocked by
  Cloudflare on one attempt; not read, not counted. Nikoli's own page (S2223-37) was read instead.
- Cruciverb, crossword-construction article (URL guessed, not found through a link) — Cloudflare block;
  not read. The grid rules were taken from S2223-44 instead.
- *The Guardian*, cryptic-crossword guides ("A–Z" and "How to solve cryptic crosswords"), 2017 — both
  returned HTTP 403; not read. This is the one place where a magazine's own construction doctrine would
  have added something (the Ximenean "every word must work" rule) and it could not be obtained.
- Gardner, *Aha! Insight* and *Aha! Aha! Insight* — archive.org metadata lists both as
  `access-restricted-item: true` (`ahainsight00gard`, `ahaahainsight00gard`); lending-restricted, so the
  earlier note's "not attempted" is now a recorded negative. Gardner is still present only via S2223-2.
- Browne, "The Nature of Puzzles", *Game & Puzzle Design* 1(1) — the guessed PDF path returned a 288-byte
  404; the same journal's sample PDF (S2223-35) was read instead, and the definition came from S2223-43.
- *The Crossword Constructor's Handbook* (Berry) — only a chapter list is publicly visible (via S2223-44's
  reading list); no body read, not counted.
- Paul Sloane's own sites — `lateralpuzzles.com` returned a 16-byte empty response and
  `destination-innovation.com/lateral-thinking-puzzles/` returned 404 on this attempt. The Stage 3 gap in
  Sloane's own rule statement therefore stands as recorded in the first session.
- *The GCHQ Puzzle Book II*, "How to Solve a Cipher" (p. 183) — named in the sample's contents but not
  included in the sample; the book's stated solving advice is therefore unread, not counted.
- *The GCHQ Puzzle Book* full preface — the publisher's public sample (S2223-41) covers pp. xvi–xxii only;
  the Princess of Wales preface and the Director's foreword are not in it and were not read.

## Limits

- No Eye statistic was computed, no glyph rendered or counted, and no cipher family narrowed. Nothing here
  is evidence for or against any Eye model.
- The rule statements are the authors' own, but they are prescriptions about *their* genres; several are
  post-hoc rationalisations of practice, and none of them has been validated as a predictor of solver
  success. They are design doctrine, not data.
- S2223-17 (encyclopedia summary), S2223-18 (undated catalogue note) and S2223-21 to S2223-23
  (self-published, undated guide) are thin sources and are used only for formulations that the dated
  sources also support.
- Sloane's own rule statement could not be read in a legitimate public copy; the genre's position here
  rests on the encyclopedia summary, two published critiques and the SPLAT formalisation, which is
  thinner than the book would have been, and is recorded as thin.
- Loyd's death in 1911, used only to mark the 1914 and 1924 prefaces as posthumous, is a standard
  biographical fact and was not separately sourced here.
- The canon is not unanimous that the maker knows the answer: Dudeney printed a puzzle whose answer he
  says nobody knew (F2223-65), so "the maker holds the key" is a genre norm, not a law.
- Loyd's prefaces are maker-voiced but posthumous; they are cited as the books' own statements, and
  quotations from the two OCR'd scans are corrected only where the scan is visibly broken (bracketed).
- Nothing here was tested. The twelve predictions in the section above are inferences from the sources, not
  results, and the fifteen ideas are costs, not findings.
- Second-session caveats: S2223-38 is a club article by four named authors, undated on its page (the site's
  section page carries a 2025-06-23 revision and the read copy is the 2026-07-13 archive snapshot); its
  numbers are one magazine's house rules, not a universal code. S2223-35 is a four-page "Short Note" from a
  journal sample, so its argument is compressed. S2223-41 and S2223-42 are publisher samples (pp. xvi–xxii
  and the Book II introduction), not the whole books. S2223-45 is a slide deck, so its statements are slide
  text rather than spoken argument. S2223-37 is the publisher's own marketing page — its fairness claims
  are self-description, not audited practice. S2223-44 is undated and quotes the NYT specs second-hand;
  S2223-46 and S2223-47 are thin and are used only as evidence of how practitioners talk, not as doctrine.
  The uniqueness rule attributed to Nikoli is Browne's report of it (S2223-35), not a statement on Nikoli's
  own English page, which says nothing about uniqueness.
- The NPL cryptogram numbers presume a roughly 26-letter plaintext alphabet and a one-to-one substitution.
  Applying them to an 83-symbol inventory is an analogy about *footholds*, not a rule the Eyes could satisfy
  or fail; no count of singletons or distinct labels was run here, and the 83-versus-27 arithmetic above is
  read from the record's published figures, not recomputed.

## Receipts

- [`results/gather_2223_20261201/sources_2223.tsv`](../../results/gather_2223_20261201/sources_2223.tsv)
  — every body, URL, local file, byte count and a 16-hex SHA-256 prefix.
- [`results/gather_2223_20261201/quotes_2223.md`](../../results/gather_2223_20261201/quotes_2223.md)
  — each quotation above with its locator.
- [`results/gather_2223_20261201/CHECKPOINTS.md`](../../results/gather_2223_20261201/CHECKPOINTS.md)
  — the stage clock.

The text extracts themselves sit in the ignored `results/gather_2223_20261201/generated/` area, because
the repository's `.gitignore` excludes `results/**/generated/`. The TSV records each file's byte count and
a 16-hex SHA-256 prefix so a later reader can re-fetch and check; the twenty PDFs and HTML dumps (about
18 MB) from the first session were deleted after extraction. The second session's extracts are in
`generated/ext2/` (eleven text files, about 235 KB); its PDFs and HTML dumps (the two GCHQ samples, the GDC
deck, the journal PDF, and five page dumps, about 31 MB) were deleted after extraction, and its blocked
responses (NYT, Atlas Obscura, Cruciverb, the Guardian, the dead Sloane hosts, the Gardner error page) were
deleted without being kept.
