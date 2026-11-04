"""Build the task note and compact summary from retained, audited receipts."""
from geo998_common import *

def phase_seconds(row,calls):return sum(calls[x['name']]['wall_seconds']for x in row['cases']+row['nulls'])
def summary():
 calls={x['name']:x for x in map(json.loads,(R/'CALLS998.jsonl').read_text().splitlines())};rows=[]
 for branch,base in [('A27',''),('A30','A30_'),('ARITH','ARITH_')]:
  pilot=read(R/f'{base}PILOT998.json');gate=read(R/f'{base}GATE998.json');eye=read(R/('EYE998_RESULT.json'if not base else f'{base}EYE998_RESULT.json'))
  for p in pilot['rows']:
   g=next(x for x in gate['rows']if x['prior']==p['prior']);e=next((x for x in eye['rows']if x['prior']==p['prior']),None)
   rows.append(dict(branch=branch,prior=p['prior'],domain=p['domain'],pilot=p,gate=g,eye=e,pilot_wall_seconds=phase_seconds(p,calls),gate_wall_seconds=phase_seconds(g,calls)))
 return rows

def main():
 rows=summary();audit=read(R/'RECOUNT998.json');assert audit['eye_keys']==0;close=read(R/'FRESHNESS_CLOSE998.json');budget=elapsed();freezes={k:read(R/v)['commit']for k,v in [('A27','FREEZE_PUSHED998.json'),('A30','A30_FREEZE_PUSHED998.json'),('ARITH','ARITH_FREEZE_PUSHED998.json')]}
 write(R/'SUMMARY998.json',dict(rows=rows,audit=audit|{'rows':None},freeze_commits=freezes,readable_eye=False,conservative_awake_machine_seconds=budget,freshness=close))
 text=f'''# Glyph-geometry card orders, step998

No readable Eye text appeared. All readable recovered text belongs to the locally generated puzzle controls. No actual key or plaintext was found.

Start: **{START.isoformat()}**. Report checkpoint: **{datetime.datetime.now(datetime.timezone.utc).isoformat()}**. The conservative awake and single-worker machine charge is **{budget/60:.3f} minutes**, below both the four-hour awake cap and 200-machine-minute budget. Serial solver wall time is **{audit['serial_solver_wall_seconds']/60:.3f} minutes**; child CPU is **{audit['serial_child_cpu_seconds']/60:.3f} minutes**. One numerical worker ran at a time; network/metadata administration did not add a second numerical worker. Every stage boundary checked the long-job status. Its copy and jl964 paths were untouched.

## Fixed domain and prior work

The 1,440 nominal conventions produce **720 distinct card orders**. A label y has digits `(y//25,(y//5)%5,y%5)`. One common permutation of the five direction names and one permutation of the three digit positions define a transformed base-five value. Sort all 83 existing labels by this value. Ascending/descending adds no orders: complementing every mapped digit reverses the value order. `order[site]=label`; `q[label]=site` is the inverse. The A27 chart has reader sites 3a; the A30 port has sites floor(83a/30). The first numerical label order is one historically tested member, included in the requested full census. No cyclic rotations were added.

The nearby 728-DIGIT-S5 ledger row says “1,728,000 products,432 stabilizers, orbit sizes 9,6,9,6,27,18,3,2,3.” Those were label-preserving actions, whereas this task pays for an initial naming. The Solitaire83 row retains “method3 keyword keying,numeric_mixed label order.” The 968-CL row pays a “complete 11,249,543,088-key lazy domain” under structured keyword naming. Step 990 instead uses SHA256-prioritized game-identifier naming coupled to complete action words, as documented in notes/MARATHON70_NOITA_NATIVE_20261104.md. These are different finite naming sources, not new foundational cipher mechanisms. The requested literal `new1360` identifier was absent from the pinned IDEAS/map; NEAREST998.json records this without inventing a quotation or novelty credit.

## Validation and freeze discipline

A27 and A30 each pass 5,000 separate physical round trips, 20 reduced complete-key-set/depth-histogram comparisons and 20 last-symbol mutants. The arithmetic fallback passes 6,000 round trips, 24 reduced complete-set/depth comparisons and 24 last-symbol mutants. The native search sees only ciphertext, the full frozen domains and caps. It receives no crib, corpus words, source windows, answer key or language model. Every body resets, every final symbol is checked, and every admitted witness is separately re-encrypted.

The fallback retains the six 996 scalar letter-step laws (QW,TD,RJ,LR,GJ,QR) and replaces their fixed output naming with GEO: x starts q, advances by m * step(a) mod 83, then emits GEO[x] + b mod 83. This is a replacement, not a composition with the old cubic/LFSR/bit-reversal names. All 82*83*83 keys are paid for each GEO order. The optimized census shares suffix calculations across q; each q still receives its exact legality result and depth count. Independent brute-force reduced key sets verify this quotient. QR's separate encrypter uses multiplication in F167.

Freeze commits before the corresponding gate plants: A27 `{freezes['A27']}`, A30 `{freezes['A30']}`, arithmetic `{freezes['ARITH']}`. GATE998.md/EYE_RUN998.md and their A30/ARITH counterparts pin solver, domains, framing, sources, nulls, caps, selection and acceptance. The main CL forecast was {read(R/'PRICE998.json')['forecast_seconds']:.3f} single-worker seconds, below 1,800; PRICE_A30998.json separately prices the port. All gates use a 1,200-second call cap, no retry/regrade, and output seals before answers. A cap is UNKNOWN for absence and never rejection.

The owner rule is >=98%, with every residual proved ciphertext-equivalent, complete legal-key re-encryption, at least 3 of 4 fresh recoveries and empty matched nulls. A unique plaintext requires exact recovery. The arithmetic reset phase can change the common first character in all nine bodies while preserving every later state; these at most nine-character differences are physical equivalence witnesses, not guessed repairs. Selection is minimum(orderID,keyword) or minimum(orderID,m,q,b), fixed before plants.

## Results

Pilot/gate times include their matched nulls and process/input overhead; Eye time is the actual single whole-domain call. Depth is the number of legal symbols in body order before rejection, with reset at each body, maximized over the whole nominal domain. It is descriptive only. The last column lists the Eye depth followed by the four parent-null depths.

|Prior|Nominal keys per call|Pilot qualifying/exact; seconds|Gate qualifying/exact; seconds|Eye verdict/keys; seconds|Eye/null maximum legal depths|
|---|---:|---|---|---|---|
'''
 for r in rows:
  p,g,e=r['pilot'],r['gate'],r['eye'];depth='/'.join(map(str,[z['max_legal_depth']for z in e['nulls']]))if e else'—'
  text+=f"|{r['branch']}/{r['prior']}|{r['domain']:,}|{p['qualifying']}/2; exact {p['exact']};{r['pilot_wall_seconds']:.3f}|{g['qualifying']}/4; exact {g['exact']};{r['gate_wall_seconds']:.3f}|{e['verdict'] if e else'NOT_RUN'}/{e['keys']if e else 0};{e['eye']['wall_seconds']if e else 0:.3f}|{e['eye']['max_legal_depth']if e else 0}/{depth}|\n"
 text+=f'''
All matched pilot/gate nulls and all {audit['eye_parent_null_searches']} certified Eye-parent null searches are empty. Every actual Eye call exhausted its frozen whole domain once; no rerun, cap, language fit or new Eye setting occurred. Early Eye/null depths often coincide because the null law preserves the opening and fork positions. These depths supply no additional family evidence, following the 966 lesson.

## Sources, audit and corrections

A27 gate books are 48001, 48002, 48003, 48007 (English). A30 development books are 54044, 57151 and its gate books 55248, 56225, 57084, 13581 (Finnish). The same frozen books are shared across priors with different frozen seeds; no across-prior book independence is claimed. All 36 opening forks and 18 copied 34-character passages are checked before solving. Each segment is a literal public-book window; conditioned seams do not make the whole packet one continuous document.

FRESHNESS998.json initially uses a deliberately conservative catalogue-inclusive metadata union. For Finnish ports that union included every catalogue candidate despite no use as source text. SOURCE_AUDIT_POLICY998.json fixes a semantic audit before any A30 plant: used/downloaded/reserved books remain excluded; catalogue-only and undrawn candidate lists do not count as prior books. Complete metadata hashes and collision checks are retained. Final collision audit credited={close['credited']}; collisions={close['collision_books']}. No source/plant is silently replaced after solving.

The initial pin commit mistakenly contained the expanded GEO JSON at 1,635,679 bytes before its artifact check. The next commit compacted the identical scientific list to 416,699 bytes; PIN_FORMAT998.json preserves both hashes and the canonical digest. Subsequent staged artifact checks pass; no historical blob or answer was removed or history rewritten. A pre-execution Python syntax typo and the catalogue-audit correction were resolved before their affected stages generated or solved plants.

RECOUNT998.json independently accounts for **{audit['calls']} calls**, **{audit['nominal_keys_checked']:,} nominal key checks**, **{audit['witnesses']:,} witnesses**, and **{audit['independently_reencrypted_characters']:,} physically replayed characters**. It rebuilds all 720 GEO orders with a different digit expression, verifies every input/output hash, exact domain and depth histogram count, and confirms **{audit['eye_searches']} actual Eye searches** with exactly four parent nulls each and zero repeats. It never invokes an Eye engine. Generated bulk, source bodies, packets, answers and complete solver outputs stay ignored with GENERATED_MANIFEST998.json and exact regeneration instructions. Separation is input-only subprocesses and output sealing by one executor; no OS-enforced or independent-human blinding is claimed.

No private fixture, historical answer, game data/process, login, installation, external research post, contact, unrelated process intervention, power/event log or persistent setting change was used. Other clones were read-only for the named public books and framed packet. All task/temp/cache writes remain repository-local. The 98% plus equivalence owner gate and historical receipts remain unchanged; AGENTS.md did not grow. No cipher SIGNAL or Tier 2 promotion results. Negative conclusions cover only the frozen finite naming/action priors.

Lane 1 folded the pending step994 and step997 rows into notes/IDEAS.md, deleted both handoffs, and added the five-sentence daily summary. The research map rebuilt successfully and all 11 map tests passed. Ledger fold hashes are in LEDGER_FOLD998.json; final staged checks are recorded in FINAL_CHECKS998.json.

NEXT: Test cyclic rotations of the 720 GEO orders for the small A4, A1, K1, G1 action priors on fresh synthetic pilots and owner gates; price CL separately before any new Eye authorization.
'''
 (ROOT/'notes/GLYPH_GEOMETRY_ORDERS_20261104.md').write_text(text)
if __name__=='__main__':main()
