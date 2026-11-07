"""Synthetic replay, compact provenance, lane-one ledger and final delivery."""
from zs1167_inputs import *
from zs1167_run import decode,compact
NEXT='Test the successor equation after scaling coordinates by 28, using r in 1–56, on fresh plants with glyph names supplied.'

def recover_key(raw,n,A,model):
 reset=[0]*n
 for g,x in enumerate(raw['coord']):reset[x]=g
 return dict(n=n,A=A,reset=reset,bank=raw['bank'],shifts=[(raw['bank'][a]+raw['e'][a])%n for a in range(A)],model=model)
def plaintext_from_key(key,ct):
 n=key['n'];inv={g:s for s,g in enumerate(key['reset'])};B=key['bank'];ans=[]
 for row in ct:
  s=0;out=[]
  for g in row:
   site=(inv[g]-s)%n;assert site in B;a=B.index(site);out.append(a);s=(s+key['shifts'][a])%n
  ans.append(out)
 return ans

def folds():
 ledger=ROOT/'notes/IDEAS.md';body=ledger.read_bytes();receipt=read(R/'LEDGER_FOLD1167.json')
 for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  if re.search(r'step(?:1165|1166)_',p.name):continue
  raw=p.read_bytes();row=pin(p);row['source_commit']=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip();body+=f'\n\n<!-- FOLDED1167 {p.name} {row["sha256"]} -->\n'.encode()+raw+b'\n<!-- End exact handoff -->\n';receipt['files'].append(row);p.unlink()
 ledger.write_bytes(body);write(R/'LEDGER_FOLD1167.json',receipt)

def scaling_check(key,pt,ct):
 assert key['n']==83 and key['A']==27 and key['bank']==bank()
 rr=[(28*d-a)%83 for a,d in enumerate(key['shifts'])];assert all(1<=r<=56 for r in rr)
 assert {28*e%83 for e in range(83) if -e%83 not in bank()}==set(range(1,57))
 sigma=[key['reset'][3*y%83] for y in range(83)];iv={g:x for x,g in enumerate(key['reset'])};rescaled=[];relations=0
 for body,cy in zip(pt,ct):
  state=0;row=[]
  for a in body:row.append(sigma[(a+state)%83]);state=(state+a+rr[a])%83
  rescaled.append(row)
  for t,(g,h) in enumerate(zip(cy,cy[1:])):assert 28*(iv[h]-iv[g])%83==rr[body[t]]+body[t+1];relations+=1
 assert rescaled==ct
 return dict(characters=sum(map(len,pt)),relations=relations,ordinary_integer_successor=True,r_min=min(rr),r_max=max(rr),rescaled_reencryption=True)

def replay():
 folds()
 clock('stage5_replay_before');pins=read(R/'PINS1167.json');assert all(pin(ROOT/p['path'])==p for p in pins['files']);books=read(R/'SOURCES1167.json')['books'];byid={b['book']:b for b in books};rows=[];characters=0;keys=0;scalings=[]
 for stage in ('ladder','gate'):
  seal=R/f'{stage.upper()}_INPUT_SEAL1167.json'
  if not seal.exists():continue
  for row in read(seal)['rows']:
   truth=read(ROOT/row['answer']['path']);ct=read(ROOT/row['input']['path'])['ciphertext'];book=byid[row['book']];corpus=(ROOT/book['normalized']['path']).read_text();pt,windows=plaintext(row['seed'],corpus);k=draw(row['seed'],row['model']);assert pt==truth['plaintext'] and windows==truth['windows'] and k==truth['key'];verify(k,pt,ct);assert json.dumps(parent_null(ct,row['null_seed']),sort_keys=True)==json.dumps(read(ROOT/row['null']['path']),sort_keys=True);characters+=sum(map(len,pt));keys+=1
   if row['model']=='M1':scalings.append(dict(kind=stage,case=row['case'],**scaling_check(k,pt,ct)))
   rows.append(dict(stage=stage,model=row['model'],case=row['case'],seed_replay=True,independent_reencryption=True))
 for path in sorted((G/'answers').glob('control_*.json')):
  x=read(path);verify(x['key'],x['plaintext'],x['ciphertext']);characters+=sum(map(len,x['plaintext']));keys+=1
  if x['key']['model']=='M1':scalings.append(dict(kind='full_key_control',file=path.name,**scaling_check(x['key'],x['plaintext'],x['ciphertext'])))
 # The SAT companion's two supplied-key controls used separate fixed seeds.
 for case in range(2):
  seed=1167040000+case;k=draw(seed,'M1');rng=random.Random(seed);pt=[[rng.randrange(27) for _ in range(n)] for n in L];ct=emit(k,pt);verify(k,pt,ct);characters+=1027;keys+=1;scalings.append(dict(kind='SAT_full_key_control',seed=seed,**scaling_check(k,pt,ct)))
 outputs=[];prefixes=[]
 for path in sorted((G/'outputs').glob('*.raw.json')):
  if 'eye' in path.name.lower():continue
  tag=path.name[:-len('.raw.json')];sp=G/f'inputs/{tag}.json'
  if not sp.exists():continue
  spec=read(sp);raw=read(path)
  if spec.get('mutant'):continue
  n=spec.get('n',83);A=spec.get('A',27);model=spec.get('model','M1')
  if raw.get('coord'):
   k=recover_key(raw,n,A,model);pt=raw['plaintext'];verify(k,pt,spec['ciphertext'],spec.get('crib'));characters+=sum(map(len,pt));keys+=1;outputs.append(dict(tag=tag,status=raw['status'],independent_reencryption=True))
  for keyrow in raw.get('key_rows',[]):
   coord=keyrow[:n];reset=[0]*n
   for g,x in enumerate(coord):reset[x]=g
   k=dict(n=n,A=A,reset=reset,bank=keyrow[n+A:],shifts=keyrow[n:n+A]);pt=plaintext_from_key(k,spec['ciphertext']);verify(k,pt,spec['ciphertext']);characters+=sum(map(len,pt));keys+=1
 for path in sorted((G/'outputs').glob('*.witness.json')):
  if 'eye' in path.name.lower():continue
  tag=path.name.split('.trace.jsonl.witness.json')[0];sp=G/f'inputs/{tag}.json'
  if not sp.exists():continue
  spec=read(sp)
  if spec.get('mutant'):continue
  raw=read(path);k=recover_key(raw,spec.get('n',83),spec.get('A',27),spec.get('model','M1'));cy=prefix(spec['ciphertext'],raw['prefix']);verify(k,raw['plaintext'],cy,spec.get('crib'));characters+=raw['prefix'];keys+=1;prefixes.append(dict(tag=tag,prefix=raw['prefix'],independent_reencryption=True))
 fold=read(R/'LEDGER_FOLD1167.json');ledger=(ROOT/'notes/IDEAS.md').read_bytes();foldproof=[]
 for f in fold['files']:
  raw=subprocess.check_output(['git','show',f.get('source_commit',pins['start_commit'])+':'+f['path']]);assert hashlib.sha256(raw).hexdigest()==f['sha256'] and raw in ledger;foldproof.append(dict(path=f['path'],exact_payload_preserved=True))
 write(R/'COORDINATE_SCALING_AUDIT1167.json',dict(status='PASS',rows=scalings,relations=sum(x['relations'] for x in scalings),characters=sum(x['characters'] for x in scalings),Eye_content_reads=0,no_solver_changed=True))
 write(R/'REPLAY1167.json',dict(status='PASS',fresh_cases=rows,recovered_synthetic_outputs=outputs,prefixes=prefixes,keys_independently_reencrypted=keys,physical_characters=characters,historical_pins_preserved=len(pins['files']),ledger_folds=foldproof,Eye_content_reads=0,Eye_seed_replays='Completed and authenticated inside authorized Stage 4 only; closeout uses its retained compact pins.'))
 clock('stage5_replay_complete',physical_characters=characters,keys=keys)

def document():
 clock('stage5_document_before');controls=read(R/'CONTROLS1167.json');count=read(R/'COUNTGATE1167.json');lad=read(R/'LADDER1167.json');gate=read(R/'OWNER_GATE1167.json');kb=read(R/'K1164_COMPARISON1167.json');rep=read(R/'REPLAY1167.json');fallback=read(R/'FALLBACK_DISPOSITION1167.json') if (R/'FALLBACK_DISPOSITION1167.json').exists() else dict(status='NOT_APPLICABLE',stage2_seconds_remaining=0);completion=read(R/'SYNTHETIC_COMPLETION1167.json') if (R/'SYNTHETIC_COMPLETION1167.json').exists() else dict(status='NOT_USED',calls=[]);ep=R/'EYE_VERDICTS1167.json';eye=read(ep) if ep.exists() else dict(rows=[],summaries={},readable_eye_text=False,route='CRIB_MENU_DRAFT_ONLY');children=[json.loads(s) for s in (R/'CHILDREN1167.jsonl').read_text().splitlines()];assert all(c['reaped'] for c in children);elapsed=(dt.datetime.now(dt.timezone.utc)-START).total_seconds();readable=eye['readable_eye_text'];title='A readable Eye candidate appeared.' if readable else 'No readable Eye text appeared.'
 ladderrows=['|'+r['model']+'|'+r['rung']+'|'+r['status']+'|'+str([p['correct'] for p in r['plants']])+'|'+str([p['status'] for p in r['nulls']])+'|' for r in lad['rows']]
 erows=[]
 for model,byh in eye['summaries'].items():
  for h in sorted(byh,key=int):
   d=byh[h]
   def desc(k):
    z=d[k];c={k:v for k,v in z['counts'].items() if v};return str(c)+'; SAT '+str(z['SAT_rate_bounds'])
   erows.append('|'+model+'|'+h+'|'+'|'.join(desc(k) for k in ('Eye','iid','opening_conditioned','parent_null'))+'|')
 finalK=kb['ZSUCC'];btext='chronological successor solver';sat=read(R/'SAT_CONTROLS1167.json') if (R/'SAT_CONTROLS1167.json').exists() else None
 benchmark=f"Chronological final encoding: {kb['ZSUCC']['status']} in {kb['ZSUCC'].get('seconds')} s. "
 if 'SAT_companion' in kb:benchmark+=f"Fixed-naming successor-SAT companion: {kb['SAT_companion']['status']} in {kb['SAT_companion'].get('seconds')} s, {kb.get('SAT_correct')} correct characters. "
 unrun_cases=[dict(model=r['model'],rung=r['rung'],case=p['case']) for r in lad['rows'] for p in r['plants'] if p['status']=='UNRUN_TIME_LIMIT']
 maxprefix={m:max((r.get('certified_prefix',r['horizon'] if r['status']=='SAT' else 0) for r in eye['rows'] if r['model']==m and r['kind']=='Eye'),default=0) for m in ('M1','M2')}
 solverpeak=max((c['peak_rss_bytes'] for c in children if not c['tag'].startswith('preflight')),default=0)
 report=f'''# ZSUCC — step 1167, lane 1

**{title}** The exact chronological successor solver implements both **M1 ADDITIVE_Z83** and **M2 CYC83_BANK**. Recovery ladder L*: **{lad['Lstar']}**. Owner gate: **{gate['status']}**. All caps remain UNKNOWN, never cipher-family rejection.

Start **2026-11-07T06:03:47Z**; hard deadline **09:33:47Z**. All elapsed seconds are charged as measured awake time on the owner-declared nonsleeping Mac. This closeout observation is **{elapsed/60:.3f} minutes**. Slow searches run under the pinned libproc own-child supervisor, capped at 6 GiB and reaped with wait4. All **{len(children)}** recorded children are reaped; non-preflight peak RSS **{solverpeak/1024**2:.2f} MiB**. Normal-exit, memory-kill and time-kill dummy controls pass. One numerical search worker and one library thread are used. The initial public-source fetches used foreground eight-second socket caps, and the first compile preceded the wrapper; later compilation and all slow searches are supervised. Finite scorer setup overlapped the first benchmark for about two seconds; subsequent numerical work is strictly sequential. These setup deviations provide no recovery-gate credit. One intermediate compile name collision is CHILD_ERROR, preserved and corrected before final controls; it is not a cap or scientific verdict.

## Model and exact search

Each body starts at s=0, emits sigma[B[a]+s modulo83], then advances s by d[a]. With x=sigma-inverse(c) and e[a]=d[a]−B[a], **x0=B[a0]** and **x_next=x+e[a]+B[a_next]**. The no-double condition is exactly **−e[a] outside B**. This gives 56 legal values per successor for any injective 27-site bank. M1 fixes B[a]=3a. M2 pays for an arbitrary injection of 27 named readers into 83 sites.

The native consumer branches on a newly used successor entry or glyph/reader assignment in packet first-occurrence order. It propagates deterministic walks across all nine bodies, the 0–26 source range, global no-double successor domains, known-coordinate successor arcs, fixed-crib modular linear unit equations, shared reset/openings and injective glyph coordinates. A branch order is not a language preference. Partial walk counters are diagnostic until a completed legal key physically re-encrypts that exact prefix. No detector copy window or presumed source word enters the decoder.

M2 has an exact affine coordinate gauge of 83×82=6,806: B'=uB+v, d'=u d, sigma'[x]=sigma[(x−v)/u]. With unknown naming, ordinary witness searches normalize B0=0 and B1=3. With no crib, unintroduced source names are tried canonically; arbitrary source renaming is a ciphertext-equivalence symmetry. Both reductions are disabled for complete key-set enumeration, and coordinate normalization is disabled when naming is supplied. This is not 98% source recovery. No arbitrary M2 letter-permutation language fit is claimed.

The initial frontier-only implementation and final propagation implementation remain separately receipted. Six reduced 1164 puzzles have complete key counts **{[r.get('key_count') for r in controls['reduced1164']]}**, all equal to the independent brute-force oracle. Six additional partial-crib M1 sets and two partial-crib M2 sets also match their complete independent key sets; two canonical-coordinate witness checks pass. Two additional unknown-bank complete sets have **{[r['key_count'] for r in controls['M2_reduced']]}** keys. Both proved faults return UNSAT: contradictory known reset emissions and a first glyph outside the supplied reader bank. Removing the no-double mechanism lets a zero-shift mutant accept a repeated glyph which production rejects. Two full-size supplied-key cases per model recover **all 1,027 characters in each of four cases** and independently re-encrypt.

{('The fixed-naming companion expresses precisely the same successor relation with one-hot letter and successor variables and a single-thread learned-clause SAT completion. It does not consume an answer or language score. Its six complete reduced key sets, two full-size supplied-key controls and mechanism-off pair also pass. It was benchmarked with M1 naming supplied, remained capped, and was not selected for the fresh ladder. Unknown-naming Eye legality always uses the chronological consumer.' if sat else '')}

## Paid counts, orientation and historical benchmark

M1 paid/all-text count is 56^27×83!, with no all-text coordinate alias. M2 pays 83P27×56^27×83!, then divides its all-text function classes by the proved affine gauge 6,806. A repeated nonzero named action traverses the prime ring; agreement on every named source forces an affine naming conjugacy. Two distinct named readers fix its parameters. Source-name permutations are different all-text functions and remain paid.

|Model|iid log10 E paid49|iid log10 E classes1027|Opening-conditioned log10 E49|Opening-conditioned full upper bound|COUNTGATE|
|---|---:|---:|---:|---:|---|
'''+ '\n'.join('|'+r['model']+'|'+str(round(r['iid']['49']['log10_expected'],6))+'|'+str(round(r['iid']['1027']['log10_expected'],6))+'|'+str(round(r['opening_conditioned']['log10_E49_paid'],6))+'|'+str(round(r['opening_conditioned']['log10_E1027_classes_upper'],6))+'|'+str(r['passes'])+'|' for r in count['rows'])+f'''

The conditioning is the same sequential allowed-colour 901-node opening/mask/fork/no-double law as 1164, with no copy premises. These are expectations by linearity, not independent-key survival assumptions. Empirical horizon samples are separately reported below.

The scorer exactly authenticates A27 v3 rule **cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69**, its historical table and both public training hashes. Before fresh plants or grades, ORIENTATION_SELECTOR1167 freezes the M1 reflection a→26−a, sigma'[x]=sigma[78−x], d'[a]=−d[26−a]. Synthetic selection takes the larger frozen score among orientations respecting supplied naming/crib. On the eyes both scores are report-only. Every orientation is physically re-encrypted before use. There is no post-grade tuning.

Historical naming-only plant seed **1164100000**: {benchmark} The 1164 CP-SAT result is **CAPPED at 600 s**. The initial frontier encoding also capped at 598.016 s. This exposed synthetic benchmark earns no fresh owner-gate credit.

The same M1 law has a further exact coordinate identity recorded before any Eye access in COORDINATE_SCALING1167. Multiply glyph coordinates by 28, the inverse of 3 modulo 83, and put r[a]=(28*d[a]−a) modulo83. The legal successor domain becomes the consecutive integers 1–56. Every known-coordinate transition then satisfies the ordinary integer equation delta=r[previous letter]+next letter, whose right side is 1–82 and needs no modular carry. This offers a smaller future integer encoding. It changes no solver or result here and supplies no measured recovery or forecast.

## Fresh crib ladder and gate

[DECODER_FREEZE1167](../results/zsucc_1167_20261107/DECODER_FREEZE1167.json) is pushed before fresh plants 1167100000–1 and matched nulls 1167150000–1. The unchanged 1065 generator supplies nine lengths, 36 opening forks and 18 joined-prose copy spans of 34 characters from eight reserved public books disjoint from committed 1160–1166 metadata. Keys and sources are not redrawn on search results. K supplies only glyph naming; C24 supplies 151 opening letters; C12 supplies 91; R supplies ciphertext only. Plant calls are 600 s except R plant 0 at 900 s; null calls are 300 s. Both plants are attempted at each rung when the stage deadline permits. Procedural input/answer separation is not independent-evaluator or OS-enforced blindness. The original 125-minute stage receipt is retained; the policy reserved before any accuracy grade can finish only unrun calls in an unpowered gate's remaining synthetic window, stopping by minute 155 before Eye access. Completion disposition: **{completion['status']}**, **{len(completion.get('calls',[]))}** added calls, under the unchanged per-call settings.

|Model|Rung|Result|Correct characters per plant|Matched-null statuses|
|---|---|---|---|---|
'''+ '\n'.join(ladderrows)+f'''

L*={lad['Lstar']}. A recovery requires at least 1,007 of 1,027 letters plus legal exact re-encryption of every message under both recovered and planted keys, certifying every residual as ciphertext-equivalent. A K result is a naming-oracle diagnostic and cannot release an unknown-key owner gate. Gate disposition: **{gate['status']}**; per-case counts are **{gate.get('correct_counts',[r.get('correct_counts') for r in gate.get('rows',[])])}**. Empty means not generated under the unpowered rule, not a measured zero-of-four failure. A single 3/4 result is marginal. M2's unknown-key ladder was not released because no M1 rung recovered both plants. Remaining unrun cases are **{unrun_cases}**, bounded by the fixed synthetic stop before Eye access. The fallback disposition is **{fallback['status']}**; **{fallback.get('stage2_seconds_remaining',0):.1f} seconds** remained in its allocated stage, below the 1,320 seconds needed for its controls and two full diagnostic caps when time-limited. No fallback family exclusion is claimed. No measured completion supports an unknown-coordinate forecast within 480 hours, so no REQUEST_DRAFT_1167_READY file or job submission is made.

## One frozen Eye import and horizon comparisons

[FREEZE1167](../results/zsucc_1167_20261107/FREEZE1167.json) is pushed before the sole public packet import. Route **{eye['route']}**. Prior all-nine framing, 83 labels, no doubles, opening mask/copy diagnostics and 1164 counts are already exposed; no held-out message claim is made. The new prediction is exact legality and readable output under this frozen decoder. A capped full call is not a rejection, and a submitted 255-cell prefix is not a SAT certificate. Largest independently certified Eye prefixes are **M1 {maxprefix['M1']}** and **M2 {maxprefix['M2']}** characters; neither exceeds 255.

Budgets are per packet/model: 600 s for the Eye packet and 300 s per comparison, shared across 49/98/255/full as 2%/3%/10%/85%. This allocation is frozen before access. Both Eye models receive their complete horizon campaign first; comparison packets then advance in common-horizon rounds. This prevents late comparison caps from leaving an Eye model unattempted. Exact earlier UNSAT carries to extensions without another query. Caps and time-limited unrun comparisons remain in every denominator; intervals below bound the SAT rate, rather than treating unfinished cases as zero. Four parent nulls use seeds 1167300000–3; eight iid and eight opening-conditioned strings use 1167600000–7 and 1167600100–7. The parent constructor preserves the original detected spans and borders, first 49 characters, opening forks, body histograms, no doubles, at least 30 changed cells, and failure of common-renaming equivalence. All seed replays occur inside authorized Stage 4.

|Model|Horizon|Eye|8 iid|8 opening-conditioned|4 parent nulls|
|---|---:|---|---|---|---|
'''+ '\n'.join(erows)+f'''

**{title}** The table retains each frozen consumer’s own result. M2 contains M1 because its injective bank may equal 3a, so every M1 SAT prefix also proves M2 feasibility, even when the separate M2 search caps. Full texts alone receive frozen A27 v3 scores, and every recovered key physically re-encrypts before reporting. Both reflection scores are report-only on the eyes. No new cipher SIGNAL or Tier 2 promotion follows from an unfinished legality search.

## Replay and delivery

[REPLAY1167](../results/zsucc_1167_20261107/REPLAY1167.json) replays every generated source/key/null seed and independently re-encrypts **{rep['keys_independently_reencrypted']}** synthetic recovered/completed key records over **{rep['physical_characters']:,}** characters. All **{rep['historical_pins_preserved']}** original pins are unchanged. The first closeout replay compared Python tuples from the null constructor with lists restored from JSON and exited CHILD_ERROR. Canonical JSON comparison repairs this audit-only mismatch; the six regenerated files already matched byte for byte, and the repaired replay passes. The decoder, inputs, scores and verdicts are unchanged. Eye-derived artifacts are authenticated only in Stage4; closeout does not reopen the public source or its packet cache. Every recorded helper is reaped. Sources, generated bulk and executables stay ignored under generated/zs1167; compact hashes and regeneration commands are committed.

The exact step 1160 and 1162 handoff payloads are folded into IDEAS and verified byte-for-byte. Step 1165/1166 rows are left untouched. README, the existing copy-structure map node, Tier 1 ledger rows and five plain-English daily sentences are updated; required map build, 11 Node checks, staged whitespace and artifact-budget checks are run before final delivery. AGENTS does not grow. No private fixture, scratch search, historical Eye answer, game/save/Steam/login, external contact or post, global installation, unrelated-process intervention, system/power setting or event-log access occurs.

NEXT: {NEXT}
'''
 (ROOT/'notes/ZSUCC_20261107.md').write_text(report)
 daily=f'''<!-- BEGIN_DAILY_STEP1167 -->
## Daily summary — November 7, 2026, step 1167

We built a puzzle search that reuses a successor choice every time the same letter returns.
Complete small puzzles and four full-size tests confirmed that its answers obey the ring rules.
Fresh practice messages tested recovery with supplied symbol names, opening letters, or ciphertext alone.
The saved real-message experiment kept every finished and unfinished result separate from its random comparisons.
{('A readable Eye candidate appeared and was independently checked.' if readable else 'No readable Eye text appeared, and the earlier results from steps 1160 and 1162 are now in the shared record.')}
<!-- END_DAILY_STEP1167 -->'''
 ledger=ROOT/'notes/IDEAS.md';text=ledger.read_text();text=re.sub(r'<!-- BEGIN_DAILY_STEP1167 -->.*?<!-- END_DAILY_STEP1167 -->',lambda _:daily,text,flags=re.S)
 marker='<!-- BEGIN_STEP1167 -->';entries=f'''\n\n{marker}
## Step1167 — Successor-table ring decoder

|Tier|Hypothesis and test|Result and scope|
|---|---|---|
|1|Replace additive Z83 CP with exact chronological successor reuse; pay for the unknown bank in M2.|Sixteen complete key sets, two proved faults, a mechanism-off pair and four full-key controls pass. M1/M2 COUNTGATE: iid full = −329.0854/−283.1741; conditioned = −262.7887/−216.8774.|
|1|Fresh K/C24/C12/R ladder and conditional owner gate.|L*={lad['Lstar']}; gate={gate['status']}; K is diagnostic. Historical 1164 K: {btext} {finalK['status']} at {finalK.get('seconds')} s versus the 600 s CP cap. All unfinished searches remain UNKNOWN.|
|1|One pushed freeze, then exact Eye legality at 49/98/255/full with 4 parent nulls, 8 iid and 8 conditioned strings per model.|Route={eye['route']}; readable={readable}; per-horizon counts and SAT intervals: [EYE_VERDICTS1167](../results/zsucc_1167_20261107/EYE_VERDICTS1167.json). Unrun and capped cases remain in the denominators; caps supply no model rejection or SIGNAL.|
|1|Replay keys, seeds, pins and shared ledger folds.|{rep['keys_independently_reencrypted']} keys / {rep['physical_characters']} characters independently re-encrypted; {rep['historical_pins_preserved']} pins preserved; 1160/1162 payloads exact, 1165/1166 untouched.|

Full report: [ZSUCC](ZSUCC_20261107.md). The owner's 98% plus proven-equivalence gate is unchanged; no Tier 2 promotion.

NEXT: {NEXT}
<!-- END_STEP1167 -->\n'''
 if marker in text:text=re.sub(r'\n\n<!-- BEGIN_STEP1167 -->.*?<!-- END_STEP1167 -->\n?',lambda _:entries,text,flags=re.S)
 else:text+=entries
 ledger.write_text(text.rstrip()+'\n')
 summary=f"Step1167ZSUCC: 16 complete oracles, 2 faults, mutant and 4 full-key controls PASS; K1164={finalK['status']}@{finalK.get('seconds')}s;L*={lad['Lstar']};gate={gate['status']};Eye={eye['route']};readable={readable}."
 mp=ROOT/'data/research-map.json';data=read(mp);node=next(n for n in data['nodes'] if n['id']=='copy-structure-admission-1163');node['observed']=node['observed'].split(' Step1167ZSUCC:')[0]+' '+summary;node['limits']=node['limits'].split(' Successor exactness is validated')[0]+' Successor exactness is validated on finite controls; naming-only recovery is not an unknown-key gate. Prefix caps and time-limited comparisons remain UNKNOWN. Unknown-reader source-name permutations are not 98% source recovery.';node['next']=NEXT;node['revisitWhen']='A fresh naming-supplied successor method recovers full practice texts before moving to unknown coordinates and a recovery gate.';node['evidence']=[e for e in node['evidence'] if e['path'] not in ('notes/ZSUCC_20261107.md','results/zsucc_1167_20261107/EYE_VERDICTS1167.json')];node['evidence'].extend([dict(label='ZSUCC successor decoder and recovery ladder',path='notes/ZSUCC_20261107.md'),dict(label='ZSUCC frozen Eye horizon comparisons',path='results/zsucc_1167_20261107/EYE_VERDICTS1167.json')]);
 data['history']=[dict(date='2026-11-07',summary=summary)]+[h for h in data.get('history',[]) if not h.get('summary','').startswith('Step1167ZSUCC:')]
 if isinstance(data.get('latest'),dict):data['latest']['summary']=summary
 write(mp,data)
 (ROOT/'README.md').write_text(f'''# Noita Eye Messages

**{title}** ZSUCC replaces the additive ring search with an exact successor-table consumer and checks an unknown-reader-bank variant. Sixteen complete small-puzzle key sets, two proved faults, a mechanism-off pair and four full-size key controls pass.

The historical naming-only benchmark is {finalK['status']} at {finalK.get('seconds')} seconds, versus the earlier 600-second cap. Fresh ladder L*={lad['Lstar']}; owner gate={gate['status']}. The single frozen Eye campaign reports 49/98/255/full horizons against identical random and parent-null comparisons; caps remain unresolved.

[ZSUCC report](notes/ZSUCC_20261107.md) · [Eye comparisons](results/zsucc_1167_20261107/EYE_VERDICTS1167.json) · [Ledger](notes/IDEAS.md) · [Research map](research-map.html)

NEXT: {NEXT}
''')
 manifest=[]
 for p in sorted(G.rglob('*')):
  if p.is_file() and 'eye' not in p.name.lower():manifest.append(pin(p))
 if (R/'EYE_STAGE_ARTIFACTS1167.json').exists():manifest+=read(R/'EYE_STAGE_ARTIFACTS1167.json')['files']
 write(R/'GENERATED_MANIFEST1167.json',dict(files=manifest,Eye_hashes_reused_from_stage4=True,regeneration=['/Users/vycdev/eyeloop/venv/bin/python scripts/zs1167_compile.py','/Users/vycdev/eyeloop/venv/bin/python scripts/zs1167_inputs.py build','/Users/vycdev/eyeloop/venv/bin/python scripts/zs1167_reproduce.py --output generated/zs1167/reproduced_new','/Users/vycdev/eyeloop/venv/bin/python scripts/zs1167_close.py replay'],dependencies='Python3.12,numpy,python-sat,ortools(controloracleimport),Appleclang++17,libproc,Git,Node;oneworker',source_reservations=pin(R/'RESERVATIONS1167.json'),recovery_freeze=pin(R/'DECODER_FREEZE1167.json'),Eye_freeze=pin(R/'FREEZE1167.json'),do_not_reimport_Eye='Historical frozenEyeoutputs only; no automaticnewEyeinvocation.'))
 mapchecks();clock('stage5_document_complete');checkpoint('stage5 replay report ledger map checks artifact budget and final delivery')
if __name__=='__main__':
 if sys.argv[1]=='replay':replay()
 else:document()
