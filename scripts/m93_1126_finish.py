"""Serial replay, preservation receipts, and MARATHON93_NONE closeout."""
from m93_1126_controls import *

def preservation():
 pins=read(R/'PINS1126.json');rows=[]
 for p in pins['files']:
  now=pin(ROOT/p['path']);rows.append(dict(path=p['path'],unchanged=now==p));assert now==p,('PRESERVATION',p['path'])
 for p in pins['external_readonly']:
  q=Path(p['path']);ok=q.stat().st_size==p['bytes']and sha(q)==p['sha256'];assert ok
  rows.append(dict(path=str(q),unchanged=ok))
 owner=(ROOT/'AGENTS.md').read_text().split('# Superseded:')[0];assert hashlib.sha256(owner.encode()).hexdigest()==pins['owner_rule_sha256']
 write(R/'PRESERVATION1126.json',dict(status='PASS',pins=rows,owner_rule_unchanged=True,no_shared_file_edits=True,no_Eye_packet_import=True))
 extra=['scripts/m91w1117_measure.py','scripts/ct1085_measure.py','scripts/rt1065_screen.py','scripts/rt1065_native.cpp','scripts/m61_core751.cpp','generated/m91w1117/books/TRAIN11.txt','generated/m91w1117/books/TRAIN84.txt']
 write(R/'PIN_SUPPLEMENT1126.json',dict(files=[pin(p)for p in extra],qualification='PINS1126 disclosed one nonexistent optional path scripts/m91_1114_source.py. Actual source-builder definition is pinned rt1065_controls.py, extracted through the explicitly pinned read-only m91w1117_measure.py adapter. No historical module top-level executed and no earlier mutable paths used.',generic_python_alias_absent=True,interpreter=sys.executable,installation=False))

def replays():
 props=read(R/'PROPOSALS1126.json');controls=read(R/'CONSUMER_CONTROLS1126.json');reencrypted=0;chars=0;seeds=[];bridge=[]
 for row in props['rows']:
  m=row['id']
  for case in row['cases']:
   x=read(ROOT/case['artifact']['path']);key=x['key'];pt=x['plaintext'];ct=x['ciphertext'];assert literal_encode(m,key,pt)==ct and literal(m,key,ct)==pt
   reencrypted+=1;chars+=sum(map(len,pt));i=row['design_index'];j=case['case'];seed=1126010000+100*i+j;kr=random.Random(1126020000+100*i+j);key2=[kr.randrange(4),kr.randrange(1,83),kr.randrange(83)];assert key2==key
   corpus=(ROOT/f'generated/m91w1117/books/TRAIN{[11,84][j]}.txt').read_text().strip();base,_=base_source(seed,corpus)
   assert base[1]==x['provenance']['base_windows']
   # Replay the already persisted exact bridge input, before any new solve
   # or source construction can change a seed, model, prefix or output.
   ip=ROOT/x['provenance']['call']['input']['path'];old=read(ROOT/x['provenance']['call']['output']['path']);fresh,rec=call('bridge',ip.read_text(),f'replay_bridge_{m}_{j}',30);assert fresh==old
   bridge.append(dict(model=m,case=j,seed=seed,identical_output=True,attempts=fresh['attempts'],status=fresh['status'],call=rec))
   seeds.append(dict(model=m,case=j,source_seed=seed,key_seed=1126020000+100*i+j,key_replayed=True,base_windows_replayed=True,join_replayed=True))
 for row in controls['full']:
  m=row['model'];x=read(ROOT/row['artifact']['path']);i=MODELS.index(m);rng=random.Random(1126110000+i);key=[rng.randrange(4),rng.randrange(1,83),rng.randrange(83)];pt=[[rng.randrange(27)for _ in range(l)]for l in L];assert key==x['key']and pt==x['plaintext']and literal_encode(m,key,pt)==x['ciphertext']
  seeds.append(dict(model=m,case='full_control',seed=1126110000+i,key_and_all_source_letters_replayed=True))
 # Recheck every key emitted by every complete native census, reduced or full.
 returned=0;returnedchars=0
 for row in controls['reduced']+controls['full']:
  m=row['model'];o=read(ROOT/row['call']['output']['path']);n=row.get('n',83);A=row.get('A',27)
  # Literal input reader, independent of the decoder's output text.
  tokens=list(map(float,(ROOT/row['call']['input']['path']).read_text().split()));ix=0
  nn,aa,K=map(int,tokens[:3]);ix=3+K*nn*aa;B=int(tokens[ix]);ix+=1;ct=[]
  for _ in range(B):l=int(tokens[ix]);ix+=1;ct.append(list(map(int,tokens[ix:ix+l])));ix+=l
  assert nn==n and aa==A
  for w in o['witnesses']:
   assert literal_encode(m,w['key'],w['text'],n,A)==ct
   returned+=1;returnedchars+=sum(map(len,w['text']));reencrypted+=1;chars+=sum(map(len,w['text']))
 write(R/'REENCRYPTION1126.json',dict(status='PASS',reported_planted_and_returned_key_records=reencrypted,characters=chars,all_returned_census_records=returned,returned_census_characters=returnedchars,method='Independent per-glyph physical-position push simulation, inverse public actions; every emitted complete key record, not just selected display witnesses.',Eye_keys=0))
 write(R/'SEED_REPLAY1126.json',dict(status='PASS',development=seeds,bridge_replays=bridge,development_cases=len(bridge),uniform_full_cases=len(controls['full']),strict_null_draws=0,Eye_null_draws=0,qualification='No power pilot, gate or null cohort was generated because admission was empty. These are engineering replay checks only.'))
 return props,controls

def report(props,c):
 passed=[];anatomy=collections.Counter();cases=[]
 for row in props['rows']:
  anatomy.update(row['killing_facts']);cases+=row['cases']
  passed += [dict(model=row['id'],case=s['case'],all_except_mask_and_source=all(v for k,v in s['checks'].items()if k not in ['mask49','joined_source']))for s in row['cases']]
 disposition=dict(verdict='MARATHON93_NONE',stage0='COMPLETE',stage1='COMPLETE:12proposals,6scopedNEW,0admitted',stage2='NO_ADMITTED_DESIGN:required per-admitted controls not triggered; optional all12consumer checks PASS',stage3='NOT_TRIGGERED:0admitted,0power plants,0strict nulls,0POWERED,0PRICED',stage4='NOT_AUTHORIZED:FREEZE1126notissued,0Eyeimports,0EyeorEye-parent-nullcalls',stage5='NO_GATE:0freshownerplants,0gatepasses,0Eyedecodes',Eye_packet_imports=0,Eye_verdict='NOT_RUN',Eye_null_OPEN_rate=None,owner_gate_credit=0,request_draft_ready=False,scientific_external_blockers=[],readable_Eye_text=False)
 write(R/'STAGE_DISPOSITION1126.json',disposition)
 write(R/'REJECTION_ANATOMY1126.json',dict(proposals=12,scoped_new=6,admitted=0,development_cases=len(cases),source_gap_caps=sum(s['source_status']!='PASS'for s in cases),source_attempts=sum(sum(s['source_attempts'])for s in cases),mask_failures=sum(not s['checks']['mask49']for s in cases),all_other1054checks_pass_cases=sum(s['all_except_mask_and_source']for s in passed),per_design_killing_fact_counts=dict(anatomy),all_development_zero_doubles=all(s['metrics']['doubles']==0 for s in cases),all_supplied_development_inverses_exact=all(s['checks']['supplied_key_inverse']for s in cases),full_control_key_counts={r['model']:r['keys']for r in c['full']},scientific_scope='Source gaps exhaust the frozen10000draw contract, not all A27five-letter bridges or the complete natural-source space. No parameter/key/book redraw. They fail admission but are UNKNOWN for general cipher-family exclusion. PREFIX_FOLD alone has a separate universal necessary-F exclusion.'))
 hdr='''# Marathon93 — new small puzzle mechanisms, step1126

No readable Eye text appeared. **MARATHON93_NONE:12 proposals,6 scoped new complete action rules,0 admitted.** No Eye packet import, freeze, power pilot, owner gate or Eye decode occurred. The one certified exclusion is PREFIX_FOLD under the933 reset/clock framing; the other eleven admission failures do not exclude their general mechanisms.

Start **2026-11-06T14:07:43Z**, lane3; limit12,600 measured awake seconds. Every elapsed second on the nonsleeping Mac is charged. The stage0 and stage1 checkpoints were pushed within their20/60minute deadlines. One serial worker/thread; no subagents, helper leftovers or other-process intervention. Git push races were resolved by ordinary pull/rebase/push. Shared ledgers, README, AGENTS, maps and other pending files were not edited.

Four unused reasoning perspectives were **glycan biosynthesis pathway curator; volcanic tephra shard classifier; nematode cell-lineage tracer; foraminifera chamber morphometrist**. Exact occupation stems and names were checked against every earlier marathon note, IDEAS and the research map before development calls. These are one executor's perspectives. [PERSONAS1126](../results/marathon93_1126_20261106/PERSONAS1126.json) and [NOVELTY1126](../results/marathon93_1126_20261106/NOVELTY1126.json) preserve the review. NEW concerns each complete source-dependent action rule in the local ledger; packet deals, trees, sorting, chip firing, interval exchanges and right-action deck transport are credited prior primitives. No new abstract cipher family or worldwide novelty is claimed. Reflection-word reduction is explicitly an extension.

The class was inverted before catalogue trials. It emits deck[a] at27distinct readers and then pulls the whole83-card deck by a public per-letter permutation. A reserve safety deal maps every reader to a nonreader origin, proving no adjacent doubles for all source strings. The paid key is two mechanical bits plus one of6,806affine initial namings: **27,224parameter tuples per design,14.733bits**. There is no scalar cumulative ring, public or derived output chart, unknown letter-class map, LETTER_TICK counter or form menu. R83_LITERAL_CENSUS1126 completely enumerates that small domain with deterministic inverse decoding; it does not claim unrestricted83!naming coverage. [CLASS_INVERSION1126](../results/marathon93_1126_20261106/CLASS_INVERSION1126.md) gives the decoder and copied-source transport. A genuine copied word traces the same right-action site path in both entering decks, so Dj*Di^-1 maps its entire output even at a nonzero positional offset. No detected window is treated as proof of copied plaintext.

Stage0 pins the933/959 packet's92163ee3metadata, WHOLE1117, the lane2 read-only1089circuit, strict1084null law,1054/1076builder, SELECTOR1076, A27v3, unchanged owner98%plus-proven-equivalence gate and the1125inventory of26certificates/241physical facts. The old ring chart/step UNSAT premises do not apply to a dynamic deck; each distinct-glyph physical edge alone has an affine-naming witness, and joint compatibility is not inferred. [CORE_APPLICABILITY1126](../results/marathon93_1126_20261106/CORE_APPLICABILITY1126.json) states this limit. No Eye packet was reconstructed from the facts.

The fail-closed exact-path administrative audit observes4,632accessible records across1004and1006–1126, asserting its allowlist before content access. Protected1066aliases, cs1122/fs1123/fs1124and long-job namespaces are excluded; missing/protected descriptors give no freshness assurance. [RESERVATIONS1126](../results/marathon93_1126_20261106/RESERVATIONS1126.json) reserves320book IDs before prose access; none is fetched or used because no design reaches the fresh pilot. Development uses only the already known1076training prose copied earlier under generated/m91w1117. No freshness or recovery-gate credit is assigned to it.

[PROPOSAL_PLAN1126](../results/marathon93_1126_20261106/PROPOSAL_PLAN1126.json) and runnable model/consumer sources were pushed before development calls. Each of11F-admitting designs received two fixed development source/key draws. The inherited1054opening/copy builder and1084five-character first49bridges permit exactly10,000draws per gap, with full equal continuations tested. Every design exhausted that contract at the first bridge in both draws; no key, source or seed was redrawn. These are bounded source-admission failures, not solver UNSAT. Every development packet has no doubles and exact supplied-key inverse decoding. Additional1054failures are below.

|Design|Novelty|Screen verdict and killing facts|
|---|---|---|
'''
 text=hdr
 for r in props['rows']:
  text+=f"|{r['id']}|{r['novelty']}|"+('; '.join(r['killing_facts']))+'|\n'
 text+='''
PREFIX_FOLD fails1100F for every mechanical key. An independent literal check of all108action tables proves that every action interchanges the same two27-site banks and fixes the remaining29sites. Outputs at even and odd clocks therefore have disjoint origin sets in every body, so the known cross-body neighbouring-clock glyph equality is impossible under any injective naming. This also limits the read alphabet to54origins. [UNARY_CERTIFICATE1126](../results/marathon93_1126_20261106/UNARY_CERTIFICATE1126.json) certifies this finite family without importing the packet. No old ring-chart impossibility verdict is reused.

[SOUNDNESS1126](../results/marathon93_1126_20261106/SOUNDNESS1126.md) was written before optional consumer controls. All **12reduced complete key/text sets** match independent exhaustive enumeration of80keys each; **48reduced F checks** agree with actual source-word/deck enumeration. All **12full-size supplied-key uniform plants** retain the true key and independently re-encrypt every emitted key. Four independently proved adjacent-double faults and four proved cross-body F faults all exhaust empty. No scientific control failed or build repair was required. These optional checks make every proposal's decode consumer runnable and qualify the separate unary certificate; they do not reopen failed admission or earn owner-gate credit. [CONSUMER_CONTROLS1126](../results/marathon93_1126_20261106/CONSUMER_CONTROLS1126.json) records exact counts and timings.

With0admitted designs, all dependent power/price/Eye/gate conditions are false. Per-design pilot verdict is **NOT_ADMITTED** for all12, with no pilot key counts. Eye verdict/null OPEN rates are **NOT_RUN/not applicable**, not zero-key deaths or0/4null power. No FREEZE1126 or REQUEST_DRAFT_1126_READY was issued. No readable language selection ran. [STAGE_DISPOSITION1126](../results/marathon93_1126_20261106/STAGE_DISPOSITION1126.json) distinguishes these false conditions from unfinished work; no external blocker is claimed.

Closeout independently re-encrypts every reported planted key and native returned key through per-glyph push-position simulation, replays22development source/key/bridge outputs and12uniform full draws, and verifies all inherited source/owner pins. [REENCRYPTION1126](../results/marathon93_1126_20261106/REENCRYPTION1126.json), [SEED_REPLAY1126](../results/marathon93_1126_20261106/SEED_REPLAY1126.json) and [PRESERVATION1126](../results/marathon93_1126_20261106/PRESERVATION1126.json) contain the receipts. The optional nonexistent source-adapter pin and explicit venv interpreter are disclosed in PIN_SUPPLEMENT1126; the actual historical builder definitions are pinned. All temporary/cache/bulk writes stay under ignored generated/m93_1126, with compact hashes and regeneration instructions in GENERATED_MANIFEST1126. No package install, private fixture, historical answer, protected output, other-clone write, game/Steam/login/save access, contact/external research post, global software, system/power setting or power/event-log access occurred. No cipher SIGNAL or Tier2promotion.

NEXT: Prove or refute first-49 rejoin feasibility for the six new deck operators using an exact synthetic constraint solver with exhaustive reduced controls.
'''
 (ROOT/'notes/MARATHON93_20261106.md').write_text(text)
 pending='''# Step1126 lane3 handoff

Marathon93 tested twelve small letter-dependent permutation-deck designs from four unused persona domains, with six scoped new complete action rules and no admission. Eleven exhausted the fixed natural-prose opening-bridge construction; PREFIX_FOLD has an independently certified neighbouring-clock equality obstruction, so no Eye input, power pilot or owner gate ran.

|Tier|ID|Hypothesis/test|Result|
|---|---|---|---|
'''
 for r in props['rows']:
  pending+=f"|1|1126-{r['id']}|{r['novelty']}; exact27224-key whole-deck consumer,1054/Fadmission|"+'; '.join(r['killing_facts'])+'; 0Eyeimports. [Report](../MARATHON93_20261106.md).|\n'
 pending+='|1|1126-CONTROLS|Independent push simulation, exact reduced sets and proven faults|PASS:12reduced,12full,48unary,8faults;0gatecredit.|\n\nNEXT: Prove or refute first-49 rejoin feasibility for the six new deck operators using an exact synthetic constraint solver with exhaustive reduced controls.\n'
 (ROOT/'notes/pending/step1126_IDEAS_ROWS.md').write_text(pending)
 return disposition

def manifest():
 files=[]
 for p in sorted(G.rglob('*')):
  if p.is_file():files.append(pin(p))
 write(R/'GENERATED_MANIFEST1126.json',dict(files=files,bytes=sum(p['bytes']for p in files),bulk_ignored=True,regenerate='Use the owner venv Python. Run scripts/m93_1126_regenerate.py --synthetic in this repository; it writes only generated/m93_1126/regeneration and never invokes Git or imports Eye inputs.',history_preserved=True))

def main():
 clock('stage5_none_close_before');preservation();props,c=replays();assert not props['admitted'];d=report(props,c);manifest()
 clock('stage5_none_close_complete',verdict=d['verdict'],Eye_imports=0);checkpoint('close MARATHON93_NONE with replay receipts and lane handoff')
if __name__=='__main__':main()
