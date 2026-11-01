# Frozen experiment and budgets

Start17:25:07Z; hard stop20:25:07Z; science cutoff19:55:07Z. Clock/checkpoint before
each stage. Paper within45 minutes. One serial scientific worker, one-thread libs.
No packages, downloads, agents, external data or other-clone access are needed.

Tiny: N=3,4,5, EVERY F subset, A=1..N-1, every p in C. If C empty retain one
NO_RESET row per (N,F,A); never execute it. If A>M-1 retain IMPOSSIBLE row with
branch certificate A>M-1; epsilon-only status explicit. Feasible cells enumerate
EVERY source length0..3, with reset p being every entering allowed coordinate.
Do not multiply by a second redundant entering coordinate. There are220 feasible
tiny parameter rows,220 impossible and9 no-reset. Native ONLY N83/A27,30,
Fempty, prefix size N-A-1 (M=A+1), prefix size N-A (M=A, IMPOSSIBLE), reset min C,
identity naming. Four native feasible cells, two impossible; no native word search
on impossible cells. ALL feasible native words length0..2.

Two count derivations before launch:
tiny=sum_{M=2..N} binom(N,M)*M*sum_{A=1..M-1}sum_{l=0..3} A^l;
equivalently group by A then by entering p: N*sum_A sum_{k=A..N-1}
binom(N-1,k)*sum_l A^l. N3:24+57=81; N4:48+228+236=512;
N5:80+570+1180+720=2550; total3143. Native2*(757+931)=3376;
total6519 per catalogue,224 epsilon,13916 emitted labels (tiny7286/native6630).
Six complete catalogues =39114 physical traces,83496 emitted wire labels.

Six catalogues: cold pilot A literal/safe-slot and B independent modular; two
FULL-domain physical mutants; main A; absent-storage rebuild B. The two mutants
retain every6519 trace, every455 configuration row and all fixtures, even unchanged.
Mask mutant: when F nonempty, physical emission naming replaces C[0] by min F,
leaving internal cyclic coordinates/reset and all other emitted names unchanged.
It accidentally uses a forbidden label exactly on traces visiting coordinate0.
Skip mutant: omit +1 in every transition. Every6295 nonempty trace differs from
the intended law;224 epsilon traces are unchanged; doubles occur when a=0.
Neither is a legal whole-rule relabelling. Consumers must finish every check and
report physical effect counts; schema/hash/exception failure earns no credit.

Copy fixtures: ONLY (N,F,A)=(3,empty,2),(4,{1},2),(5,{0},3),(83,prefix55,27),
(83,prefix52,30). Blocks: epsilon; [0]; [0,0,0]; [0,1,0,1]; range(min(A,3));
[1,0,1,1]. For each block use entering pairs (0,0),(0,M-1),(M-1,1), coordinates
modulo M; 90 fixtures per catalogue. Source prefix check uses same block with
one appended0; both entering-coordinate outputs, all unordered position pairs,
the full Q permutation incl F, exact output partition and reset/opening relations
are retained. No enumeration of all source-word pairs. Max block length4,
<=540 position pairs/catalogue,<=7470 full-Q permutation incidences/catalogue,
<=1440 fixture source/output transition positions/catalogue (conservative).

Small controls each use the same production pipeline on a FIXED MICRO domain:
N3,A1,F={0},p1; N3,A2,Fempty,p0; N3,A2,F={0},p1 impossible;
N3,A1,F=Q no-reset; N3,A1,F={0,1},p2 impossible; plus the first six copy fixtures.
All feasible words0..2:10 traces/control. Lawful baseline, whole-rule reversal
with transported F/reset/order, genuine empty catalogue, genuine no-change
identity and CAPPED-INCOMPLETE must pass. Faults: capacity off-by-one; wrong reset;
wrong transported order; inverse off-by-one; dropped impossible; dropped empty;
dropped epsilon; dropped zero check; dropped unchanged no-change row; free secret
mask/schedule cost; false full-range; false error-correction; altered report row;
altered verdict; cap-as-exact. Each yields a complete report parsed before oracle
comparison; law vs physical vs integrity/interface credit separated.

All control paths: constructor -> observer -> decision -> complete Markdown
renderer -> ENTIRE-report parser -> separate final consumer. No early abort on
semantic failure. Every row has state, wire, partial inverse, capacity, cost,
copy and decision fields as applicable. Empty/no-change/zero/infeasible tags stay.
State/wire/inverse/capacity/copy/cost streams plus decision/report/consumer are
sealed before A/B comparison. B begins absent storage, receives no A path, uses
rank/modular arithmetic and separate source enumeration, reads no A output.
C uses a separate partial-inverse consumer and closed-form coordinate prefix sums.
One author and shared definitions/schema/render/parser/helpers explicitly limit
independence; no human independence or blindness to published outcomes is claimed.

Operation bounds include preparation, attempts, controls, both pilot routes,
mutants, main/rebuild and delivery. 20 micro routes (15 faulty,5 lawful), each
<=5 config+10 trace+6 fixture rows, total<=420 observations. Six full catalogues
each6519+455+90=7064 rows give42384, total42804. Factor-two remaining forecast
uses EIGHT full catalogues,<=56932 observation rows, below100000. No all-pair
source enumeration; graph work0. Fixture pair work<=4320 for eight catalogues
plus<=1200 controls. Transition work bounded separately by 8*(13916+1440)*8
+controls20000 <1002784 primitive transition equations. Labels conservatively
charge every scalar source/output/inverse/replay/comparison scan plus parameter
and full-Q copy permutations: <=8*600000+controls200000+delivery100000=5100000
<6000000. Parser/consumer<=500000 record checks (41114/full catalogue, plus controls
and delivery); rows are parsed once then checked,
not recounted as new physical source observations. Bytes: <=512 MiB constructed,
serialized, read or hashed across all streams/reports/controls/delivery; each byte
touch counted at its stage. No graph search, no source-population draw, no native
parameter sweep. Runtime meters enforce the resource caps; conservative CPU
includes a240-second preparation/admin/delivery reserve plus launch tails and
actual supervised parent/child CPU, total<=600. At pilot: spent+twice measured
remaining+delivery and corresponding operation forecast MUST pass every cap.

Frozen source code/report/parser/consumer/faults are committed BEFORE outcomes.
Pre-pilot failures retain attempts, allow repair ONLY with new Git seal and
repeated affected controls. Failed/weak pilot stops dependent science. NO
post-pilot scientific repair, smaller domain or retrospective credit.

Launcher: unchanged results/prefix_acceptance_normalizer_20261101/boot754.py,
/Users/vycdev/eyeloop/venv/bin/python -I -S -B, non-login pipes. Entry marker,
faulthandler, inherited alarms disabled, task-local tmp/cache override at entry.
Rehearse interrupt forwarding on a newly created OWNED child; collect all handles.
Startup stall means <1 own CPU second after90 wall seconds; at most2 collected
relaunches. No unrelated inventory/intervention. Scientific runs should complete
far below90seconds, so normal wait/collection suffices; supervisor handles timeout.

Delivery: compact code/proof/receipts/note/pending844 only; generated bulk ignored
with hash/size manifest and exact regeneration. Staged artifact check, low-thread
Git, automatic maintenance disabled; preserve original freeze raw ID/UTC/blobs
across rebases. No ledger/map/README/AGENTS edits or map build. Owner gate unchanged.
