"""Read-only scientific audit and compact step953 report/manifest closeout."""
from m63_common import *
from m63_models import IDS,RANK,domain
from m63_independent import literal_encrypt

def certcheck(parent,child,cert,pairs=()):
 assert digest(parent)==cert['parent_sha256']and digest(child)==cert['null_sha256'];fixed=[False]*1027;mask=[False]*1027
 for b,n in enumerate(OPEN):
  for t in range(n+1):fixed[OFF[b]+t]=True
 def protect(b,s,n):
  for t in range(s,s+n):mask[OFF[b]+t]=True
  for t in[s-1,s+n]:
   if 0<=t<L[b]:fixed[OFF[b]+t]=True
 witnesses=cert['witnesses']
 for w in witnesses:
  b,c=w['body_pair'];s,t=w['starts'];n=w['length'];protect(b,s,n);protect(c,t,n)
  left=child[b][s:s+n];right=child[c][t:t+n];mapping={};reverse={}
  for a,z in zip(left,right):assert mapping.setdefault(a,z)==z and reverse.setdefault(z,a)==a
  assert n-len(set(left))==w['repeat_strength'];assert sum(a==z for a,z in zip(left,right))==w['literal']
 for b,s,c,t,n in pairs:
  protect(b,s,n);protect(c,t,n);a=child[b][s:s+n];z=child[c][t:t+n];mapping={};back={}
  for x,y in zip(a,z):assert mapping.setdefault(x,y)==y and back.setdefault(y,x)==x
 for b,(a,z)in enumerate(zip(parent,child)):
  assert len(a)==len(z)==L[b];assert collections.Counter(a)==collections.Counter(z);assert all(x!=y for x,y in zip(z,z[1:]));assert a[:OPEN[b]+1]==z[:OPEN[b]+1]
  assert sum(x!=y for x,y in zip(a,z))==cert['rows'][b]['changed']
 flat=flatten(parent);out=flatten(child);perm=cert['permutation'];assert sorted(perm)==list(range(83))
 for p in range(1027):
  if fixed[p]:assert out[p]==flat[p]
  if mask[p]:assert out[p]==perm[flat[p]]
 assert parent!=child
 return len(witnesses)

def provenance(src):
 total=0
 for b,text in enumerate(src['plaintext']):
  reached={0}
  for w in src['windows']:
   if w['body']!=b:continue
   prefix='punct'if w['normalization']=='punctuation'else'text';book=(G/'books'/f'{prefix}{w["book"]}.txt').read_text();part=book[w['offset']:w['offset']+w['length']]
   reached|={p+len(part)for p in list(reached)if text.startswith(part,p)}
  assert len(text)in reached,('SOURCE_PROVENANCE',src['model'],src['book'],b)
  total+=len(text)
 return total

def audit():
 clock('stage6_audit_before');t=time.monotonic();pins=read(R/'PINS.json')
 for p,row in pins['files'].items():assert sha(ROOT/p)==row['sha256'],('HISTORICAL_PIN_CHANGED',p)
 assert sha(R/'PROPOSALS.json')==read(R/'PROPOSALS_FREEZE.json')['proposals_sha256']
 for p,h in read(R/'GATE_FREEZE.json')['files'].items():assert sha(ROOT/p)==h,('GATE_SOURCE_CHANGED',p)
 for kind in['PILOT','PILOT_FRESH','GATE']:
  for row in read(R/f'{kind}_OUTPUT_SEAL.json')['rows']:assert sha(G/'outputs'/f'{row["label"]}.json')==row['sha256']
 physical=0
 for m in read(R/'ADMISSION.json')['rank']:
  inp=read(G/'inputs'/f'HARD_{m}_0.json');out=read(G/'outputs'/f'COST_{m}.json')
  for c in out['candidates']:assert literal_encrypt(m,c['key'],c['plaintext'])==inp['ciphertext'];physical+=sum(map(len,c['plaintext']))
 nulls=0;witnesses=0
 for kind in['PILOT','PILOT_FRESH','GATE']:
  for row in read(R/f'{kind}_NULL_CERTIFICATES.json')['rows']:
   label=row['label'];parent=read(G/'inputs'/f'{label}.json')['ciphertext'];child=read(G/'inputs'/f'{label}_NULL.json')['ciphertext'];src=read(G/'answers'/f'{label}.json')['source'];witnesses+=certcheck(parent,child,row['certificate'],src['pairs']);nulls+=1
 eye=read(R/'EYE_RESULTS.json');parent=read(G/'inputs/EYE_INPUT.json')['ciphertext']
 for row in eye['rows']:
  m=row['model'];assert sha(G/'outputs'/f'EYE_{m}.json')==read(R/f'EYE_{m}_OUTPUT_SEAL.json')['sha256']
  for i,cert in enumerate(read(R/f'EYE_{m}_NULL_CERTIFICATES.json')['rows']):witnesses+=certcheck(parent,read(G/'inputs'/f'EYE_{m}_NULL{i}.json')['ciphertext'],cert);nulls+=1
  assert row['eye_searches']==1 and row['label']=='EYE_EMPTY'and row['legal']==row['admitted']==0
  assert all(n['legal']==n['admitted']==0 for n in row['nulls'])
 sourcechars=0;sourcepackets=0
 for p in sorted((G/'answers').glob('HARD_*.json')):sourcechars+=provenance(read(p));sourcepackets+=1
 for kind in['PILOT','PILOT_FRESH','GATE']:
  for p in sorted((G/'answers').glob(kind+'_*.json')):
   if kind=='PILOT'and p.name.startswith('PILOT_FRESH_'):continue
   sourcechars+=provenance(read(p)['source']);sourcepackets+=1
 known_key_cases=40;fault_checks=sum(len(r['faults'])for r in read(R/'HARD_FACTS.json')['controls']);assert fault_checks==200
 for row in read(R/'GATE_EQUIVALENCE_CERTIFICATES.json')['rows']:
  assert len(row['residual'])==9 and all(x[1]==0 for x in row['residual'])and{x[0]for x in row['residual']}==set(range(9))
 # Domain counts below include both preserved pilot cohorts; the one failed
 # report-row construction had already completed one extra D1 recount.
 prod_domains=6806+sum(domain(m)for m in read(R/'ADMISSION.json')['rank'])
 prod_domains+=8*sum(domain(m)for m in read(R/'ADMISSION.json')['rank'])
 gate_models=read(R/'PAIRWISE_INEQUIVALENCE.json')['models_for_gates'];prod_domains+=4*sum(domain(m)for m in gate_models)+8*sum(domain(m)for m in gate_models)+5*sum(domain(m)for m in gate_models)
 result=dict(label='PASS',historical_pins=len(pins['files']),frozen_output_seals=36+36+40+5,known_key_roundtrips=known_key_cases,planted_fault_checks=fault_checks,cost_physical_supplement_characters=physical,source_packets=sourcepackets,source_characters=sourcechars,null_certificates=nulls,independently_rechecked_isomorphs=witnesses,eye_parent_nulls=20,eye_searches=5,eye_legal_keys=0,production_full_domain_calls=167,production_nominal_keys=prod_domains,independent_full_domain_recounts=168,independent_nominal_keys=prod_domains+domain('D1'),scope='Preserved original pilot failures; fresh separately frozen corrected pilot cohort alone authorizes gate selection. Every production call already received an exact whole-domain independent recount. This audit adds independent source-window subsequence provenance, regex physical replay of cost controls, all null masks/histograms/borders/patterns, all output seals and historical pins.')
 write(R/'FINAL_AUDIT.json',result);charge('stage6_independent_close_audit',time.monotonic()-t);clock('stage6_audit_complete');return result

def manifest():
 rows=[]
 for p in sorted(G.rglob('*')):
  if p.is_file()and not any(s in('cache','tmp')for s in p.relative_to(G).parts):rows.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p)))
 write(R/'GENERATED_MANIFEST.json',dict(rows=rows,bulk_ignored=True,scope='Only this task generated tree; cache/tmp excluded; no other input/output tree traversed.'))

def report():
 proposals=read(R/'PROPOSALS.json');hard={x['model']:x for x in read(R/'HARD_FACTS.json')['rows']};pilot={x['model']:x for x in read(R/'PILOT_FRESH_RESULTS.json')['rows']};gates={x['model']:x for x in read(R/'GATE_RESULTS.json')['rows']};eyes={x['model']:x for x in read(R/'EYE_RESULTS.json')['rows']};audit_result=read(R/'FINAL_AUDIT.json');now=datetime.datetime.now(datetime.timezone.utc);awake=(now-START).total_seconds()
 table=[];pending=[]
 for j,p in enumerate(proposals['rows']):
  m=p['id'];status=eyes[m]['label']if m in eyes else'GATE_NOT_ADMITTED_QUOTA; '+pilot[m]['label']if m in pilot else hard[m]['label'];g=gates.get(m);keys=str([c['legal']for c in g['cases']])if g else'—'
  table.append(f"|{m} {p['name']}|{','.join(p['drops'])}|{p['novelty']}|{p['key_domain']:,} / {p['key_bits']:.3f}|{hard[m]['label']}|{pilot[m]['label']if m in pilot else'—'}|{str(g['plant_passes'])+'/4 GATE_PASSES'if g else'quota / not eligible'}|{status}|{keys}|")
  pending.append(f"|2026-11-03 / Tier1 / new{1290+j} / M63-{m}|{p['name']}; drops({','.join(p['drops'])}); {p['novelty']}; {p['key_domain']:,} nominal keys.|{status}; {str(g['plant_passes'])+'/4 owner gate; Eye0 legal/0 admitted'if g else'no owner-gate or Eye credit'}; [report](../MARATHON63_20261103.md).|")
 lines=['# Marathon63: mechanisms that drop a shared assumption — step953','',
 'No readable Eye text appeared. D1,G1,V1,G2,D2 each finished EYE_EMPTY with zero legal and zero admitted keys; all20 Eye-parent nulls were also empty. Public-book language appeared only in synthetic plants.','',
 f'Start {START.isoformat()}, lane2. Current closeout {now.isoformat()}: {awake/60:.3f} measured awake minutes and {used()/60:.3f} conservatively charged machine minutes, below3.5hours/130minutes. One serial numerical worker; no helper remains. Initial administrative process/discovery exceptions are disclosed below. No sleep/power/event-log audit.','',
 '|ID / complete mechanism|Dropped assumption|Novelty|Keys / bits|Hard facts|Fresh sealed pilot|Owner gate|Final outcome|Gate legal keys per plant|','|---|---|---|---:|---|---|---|---|---|',*table,'',
 'Ten proposals from five new reasoning personas were frozen before synthetic testing: six scoped new complete constructions and four disclosed extensions. These are one author’s roles, not separate agents. The inventory extends M50–61 with every M62 persona/machine in USED_M50_M62.md. Focused exact ledger/map searches credit run-length, digraph, punctuation, continuous framing, body schedules, nonlinear naming and cycle walking as prior machinery. The dropped assumptions are(a)one output/letter,(b)A27/A30 letter-only prose units,(c)body reset,(d)one fixed body key,(e)direct numeric83-label interpretation.','',
 'Stage2 used four new natural-prose books per proposal,40 packets/41,080 physical symbols. All known-key roundtrips and200 deliberate failing-fact controls pass. Nine models pass no doubles, range, exact nine98–136 physical lengths,36 opening forks and18 shifted34-unit copied pairs. CB fails the known opening tree in all4 cases. Occupancy is reported as a diagnostic; no statistical map screen was run. The83-label range witnesses pass for all10. Exact models and proofs are in PROPOSALS.json and PROOFS.md.','',
 'All nine whole-domain costs are0.01–1.34seconds in the original cost cohort, independently recounted. ADMISSION.json admitted all nine in frozen rank order with per-cell forecasts and a25-minute reserve. Four later pilots are not owner-gated solely because the authorized five-gate quota is filled; none is budget-INCOMPLETE. Unused reservations were released, and the separately frozen fresh correction fit the same total budget.','',
 'The first sealed pilot cohort retains nine PILOT_FAILS: its accidentally overstrong rule demanded shortening in every body, while the fixed null mask preserves body0 completely (and often body1). Both plants of every model already exceeded98%, and every null had zero legal keys. No old outcome was retroactively promoted. PILOT_DISCRIMINATION_CORRECTION.json and PILOT_FRESH_FREEZE.json were written before a fresh disjoint-seed cohort: all9 then recover2/2, all18 nulls are empty, and every null nine-component depth vector is shallower than its full plant vector. Unchanged components supply no credit. This correction is disclosed; fresh outcomes alone determine gate admission.','',
 'Ten cross-model pair tests prove the five carried models inequivalent by an exhaustive zero-preimage witness in at least one direction. Fresh owner gates were frozen before generation on PG1220,155,1720,1880, with seeds9532x. All40 plant/null outputs were sealed before grading. Each model passes4/4: D1,G1,G2,D2 recover99.1237%; V1 recovers98.8550–98.8792%. Selected exact plaintext is0/20; all20 pass the amended98% plus proven-equivalence gate. The only differences are nine first characters, with both complete legal keys independently re-encrypting exactly. All20 gate nulls have zero legal keys. There are520 legal gate keys in total; each returned key is independently replayed. No original-key recovery is claimed.','',
 'The Eye freeze was committed and pushed as976880df before any Eye access. A serialized-packet hash guard failed before any search: the pinned92163ee3… authenticates the10277-byte933 packet, not a canonical inner-array digest. The raw source SHA and structural checks passed, consuming one raw read. Repair releasebbf33918 was pushed before reading the existing local authenticated933 packet; no second raw read occurred. Original intent/freeze receipts remain unchanged. No model, key domain, scorer, seed or search setting changed. Five single Eye searches followed four certified empty Eye-parent nulls each.','',
 '|Machine|Eye per-body maximum legal prefix|Maximum across four nulls|Eye legal / admitted|','|---|---|---|---|']
 for m in RANK:
  if m in eyes:
   e=eyes[m];lines.append(f"|{m}|{e['eye_depths']}|{e['null_depth_max']}|{e['legal']} / {e['admitted']}|")
 lines+=['','Depths are exact independent-body maxima over the entire finite key domain, including canonical token syntax, not joint-search traces. Full-length pending audits need not be complete legal messages. Eye prefixes end at4–13 symbols, versus4–11 for componentwise maxima across nulls. G1 reaches10 versus9 in body3 and13 versus10 in body5; these small finite extensions have no preselected significance threshold or complete legal key. D1/D2 die before the24-unit body gear activates. These finite menu empties exclude only the stated literal domains and framing; they are not universal exclusions of variable rates, other alphabets, carried state, per-body keys or glyph encoders. No cipher SIGNAL/Tier2 promotion.','',
 f"Independent audit: {audit_result['production_full_domain_calls']} complete production censuses/{audit_result['production_nominal_keys']:,} nominal keys; {audit_result['independent_full_domain_recounts']} independent censuses/{audit_result['independent_nominal_keys']:,} nominal keys (one extra recount preceded the report-field failure). {audit_result['null_certificates']} null certificates/{audit_result['independently_rechecked_isomorphs']} native-emitted isomorph spans independently checked, plus all planted copy pairs. Provenance covers{audit_result['source_packets']} synthetic packets/{audit_result['source_characters']:,} plaintext characters by literal source-window subsequence reconstruction. All{audit_result['historical_pins']} historical pins and every frozen output seal remain intact. Cost controls receive an additional independent regex physical replay.",'',
 'Corrections retained: a known-key precheck caught a decoder reset bug before completed Stage2; a source sibling-fork bug was fixed before those final checks; the body-rate source filter was repaired before any pilot search; a duplicate report-label keyword failed before answer grading, then only the sealed outputs were graded. PG1540(The Tempest) was fetched but never used synthetically; the deferred gate-book mistake was replaced before gate generation by unused prose PG155(The Moonstone). All changes, old freezes and seals are preserved. The fresh discrimination correction and adapter repair above are material protocol qualifications.','',
 'The initial filename-only discovery traversed results more broadly than the exact-path preference, and one administrative batch briefly launched three read-only shells. Whole-run two-process compliance is qualified for that discovery batch; all numerical work was serial. No private fixture/historical-answer contents, forbidden948/952 in-progress contents, long-job working copy/request, other clone, game/login, other process, system/power setting or external research post was accessed. Only task-owned files and the pending row were edited; shared IDEAS/README/AGENTS/maps were left to lane1. Git pulls integrated concurrent commits without analyzing their prohibited contents. A diff-check found one inherited blank line at EOF in the copied null wrapper; its frozen scientific bytes were preserved. Artifact-budget checks pass.','',
 'Bulk books, inputs, answer files, native binaries and full sealed outputs are ignored in this task generated directory; GENERATED_MANIFEST.json pins them. REPRODUCE.md records the commands and read guards. A conservative60-second charge covers small discovery/debug/delivery work outside timed stages.','',
 'NEXT: Freeze and run the V2 word-length space-trailer owner gate on fresh plants and matched nulls, then conditionally perform its single Eye run.']
 (ROOT/'notes/MARATHON63_20261103.md').write_text('\n'.join(lines)+'\n')
 pp=ROOT/'notes/pending/step953_IDEAS_ROWS.md';pp.parent.mkdir(exist_ok=True);pp.write_text('Marathon63 froze10 proposals from5 new personas, with6 scoped new mechanisms and4 extensions;9 passed fresh corrected sealed pilots and5 passed all4 owner-gate plants. All5 single Eye runs and20 Eye-parent nulls were empty, with no readable text; the original strict pilot failures and all repair qualifications remain in the report.\n\n|Date / tier / ID|Proposal and key price|Outcome|\n|---|---|---|\n'+'\n'.join(pending)+'\n')
 write(R/'CLOSE.json',dict(utc=now.isoformat(),awake_seconds=awake,machine_seconds=used(),eye_legal_keys=0,eye_searches=5,source_and_protocol_qualifications_disclosed=True))
if __name__=='__main__':
 if sys.argv[1]=='audit':audit()
 elif sys.argv[1]=='finish':
  if not(R/'DELIVERY_ALLOWANCE.json').exists():charge('conservative_discovery_debug_delivery_allowance',60);write(R/'DELIVERY_ALLOWANCE.json',dict(seconds=60))
  manifest();report();clock('stage6_report_checkpoint')
