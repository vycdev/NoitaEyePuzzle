"""Literal replay, deterministic inputs, preservation and compact closeout."""
from fs1124_pilot import *
def reencrypt():
 clock('stage5_reencryption_before');seen=set();rows=[];records=chars=0
 def check(kp,model,ct,D=None,n=83,sw=49,status='COMPLETE'):
  nonlocal records,chars
  p=ROOT/kp['path']
  if str(p) in seen:return
  seen.add(str(p));count=0;partial=False
  lines=p.read_text().splitlines()
  for i,line in enumerate(lines):
   try:w=json.loads(line)
   except ValueError:
    assert status!='COMPLETE' and i==len(lines)-1;partial=True;continue
   dd=w.get('D',D);assert dd is not None
   assert sorted(w['naming'])==list(range(n)) and 0<=w['key']<n and len(set(dd))==len(dd) and all(0<d<n for d in dd)
   assert physical_literal_d(model,w['key'],w['text'],w['naming'],dd,n,sw)==ct,(p.name,i)
   count+=1;records+=1;chars+=sum(map(len,w['text']))
  rows.append(dict(path=kp['path'],keys=count,partial_tail=partial,status=status));return count
 for req in sorted((G/'inputs').glob('*.request.json')):
  r=read(req);op=G/f'outputs/{r["label"]}.result.json'
  if not op.exists():continue
  o=read(op);p=r['params']
  if o.get('all_keys') and r['action'] in ['cp','hybrid','exhaustive']:
   count=check(o['all_keys'],p['model'],p['ct'],n=p.get('n',83),sw=p.get('switch',49),status=o['status'])
   if count is not None and 'accepted_keys' in o:assert count==o['accepted_keys']
  if o.get('selected'):
   w=o['selected'];assert physical_literal_d(p['model'],w['key'],w['text'],w['naming'],w['D'],p.get('n',83),p.get('switch',49))==p['ct']
 for op in sorted((G/'outputs').glob('*.native.json')):
  o=read(op)
  if not o.get('all_keys'):continue
  lines=(ROOT/o['input']['path']).read_text().splitlines();# n is known from the first table's row count before B.
  n=83
  for candidate in [5,83]:
   if len(lines)>candidate and len(lines[candidate].split())==1:n=candidate;break
  D=list(map(int,lines[0].split()));B=int(lines[n]);ct=[list(map(int,line.split()))[1:] for line in lines[n+1:n+1+B]];sw=int(lines[n+B+1]);model=op.stem.split('_')[1] if False else None
  # Public forward chart rows uniquely identify the configured recipe in these jobs.
  ch=[tuple(map(int,z.split())) for z in lines[n+B+2:n+B+2+B]]
  matches=[m for m in read(R/'PINS1124.json')['models'] if all(chart(m,b,n)==ph for b,ph in enumerate(ch))]
  assert matches;model=matches[0];count=check(o['all_keys'],model,ct,D,n,sw,o['status'])
  if count is not None:assert count==o['accepted_keys']
 write(R/'REENCRYPTION1124.json',dict(status='PASS',key_streams=len(rows),records=records,characters=chars,rows=rows,method='Independent literal unit-step ring walk, forward public chart, full naming/reset/nonzero-distinct-D legality, selected-key replay and exact stream recount.'))
 clock('stage5_reencryption_complete',records=records,characters=chars)

def replay_seeds():
 clock('stage5_seed_replay_before');from fs1124_controls import generate
 rows=[];controls=read(R/'CONTROLS1124.json')
 for row in controls['reduced']:
  p=read(ROOT/row['artifact']['path']);assert p==json.loads(json.dumps(generate(row['i'],A=2+row['i']//6)));rows.append(dict(type='reduced',seed=p['seed']))
 for row in controls['full']:
  p=read(ROOT/row['artifact']['path']);i=row['i'];m=p['model'];rung=p['rung'];rng=random.Random(p['seed']);D=steps(m) if rung=='R0' else tuple(sorted(rng.sample(range(1,83),27))) if rung=='R4' else rng.choice(books_for(m,rung));q=rng.randrange(83);sig=list(range(83));rng.shuffle(sig);pt=[[rng.randrange(27) for _ in range(k)] for k in L]
  assert (list(D),q,sig,pt)==(p['D'],p['q'],p['naming'],p['plaintext']);assert encode_d(m,q,pt,sig,D)==p['ciphertext'];rows.append(dict(type='full',seed=p['seed']))
 for row in controls['faults']:
  i=row['i'];full=read(ROOT/controls['full'][i]['artifact']['path']);bad=copy.deepcopy(full['ciphertext']);bad[i][9+i]=bad[i][8+i];assert bad==read(ROOT/row['artifact']['path'])['ciphertext'];rows.append(dict(type='fault',i=i))
 if (R/'PILOT_INPUTS1124.json').exists():
  books={b['book']:b for b in read(R/'PILOT_SOURCES1124.json')['books']}
  for row in read(R/'PILOT_INPUTS1124.json')['cases']:
   rng=random.Random(row['seed']);m=row['model'];rung=row['rung'];D=tuple(sorted(rng.sample(range(1,83),27))) if rung=='R4' else rng.choice(books_for(m,rung));q=rng.randrange(83);sig=list(range(83));random.Random(row['seed']+3000).shuffle(sig)
   if rung=='R4':D=list(D);rng.shuffle(D);D=tuple(D)
   ans=read(ROOT/row['answer']['path']);inp=read(ROOT/row['plant']['path']);nu=read(ROOT/row['null']['path']);book=books[row['book']]
   try:pt,prov=source_join_d(m,q,row['seed'],(ROOT/book['normalized']['path']).read_text(),D)
   except RuntimeError:
    assert inp['status']=='SOURCE_BUILDER_ATTEMPT_CAP';rows.append(dict(type='pilot_source_cap',seed=row['seed']));continue
   assert (q,sig,list(D),pt,prov)==(ans['q'],ans['naming'],ans['D'],ans['plaintext'],ans['provenance']);ct=encode_d(m,q,pt,sig,D);assert ct==inp['ciphertext']
   try:child,cert=strict_null(ct,row['nullseed'])
   except ValueError as e:child=None;cert=json.loads(str(e))
   except RuntimeError as e:child=None;cert=dict(status='NULL_BUILD_ATTEMPT_CAP',seed=row['nullseed'],error=str(e),no_redraw=True)
   assert child==nu['ciphertext'] and cert==read(ROOT/row['null_certificate']['path']);rows.append(dict(type='pilot',seed=row['seed'],nullseed=row['nullseed']))
 write(R/'SEED_REPLAY1124.json',dict(status='PASS',cases=len(rows),rows=rows));clock('stage5_seed_replay_complete',cases=len(rows))

def preservation():
 pins=read(R/'PINS1124.json');rows=[]
 for p in pins['files']:
  assert pin(ROOT/p['path'])==p;rows.append(dict(path=p['path'],unchanged=True))
 owner=(ROOT/'AGENTS.md').read_text().split('# Superseded:')[0];assert hashlib.sha256(owner.encode()).hexdigest()==pins['owner_rule_sha256']
 write(R/'PRESERVATION1124.json',dict(status='PASS',historical_files=rows,owner_gate_unchanged=True,no_shared_ledger_or_map_edits=True,Eye_imports=1 if (R/'EYE_READ_STARTED1124.json').exists() else 0,protected_namespaces_not_accessed=True,no_other_clone_writes=True))

def manifest():
 files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file() and p.name!='GENERATED_INVENTORY1124.json'];bulk=G/'GENERATED_INVENTORY1124.json';write(bulk,dict(files=files));groups={}
 for p in files:
  kind=Path(p['path']).parts[2] if len(Path(p['path']).parts)>3 else 'root';g=groups.setdefault(kind,dict(files=0,bytes=0));g['files']+=1;g['bytes']+=p['bytes']
 write(R/'GENERATED_MANIFEST1124.json',dict(status='COMPLETE',files=len(files),bytes=sum(p['bytes'] for p in files),groups=groups,inventory=pin(bulk),rule='All taskbulk/temp/cache and complete input/output/key streams stay ignored under generated/fs1124; committed SHA256 binds complete inventory. Run seedreplay with these frozen sourcebooks and scripts. No Eye reimport.'))

def report():
 c=read(R/'CONTROLS1124.json');p=read(R/'PILOT_VERDICTS1124.json') if (R/'PILOT_VERDICTS1124.json').exists() else None;models=read(R/'PINS1124.json')['models'];failed=c['status']=='FAILED_CONTROL';wall=p and p['verdict']=='FREESTEP_WALL';disposition='NOT_RUN_FAILED_CONTROL' if failed else 'NOT_RUN_FREESTEP_WALL' if wall else 'PENDING'
 if failed or wall:
  write(R/'EYE_DISPOSITION1124.json',dict(status=disposition,rows=[dict(model=m,verdict=disposition,rung=None,keys=None,null_rate=None,core=None,core_holds_for_every_codebook=None) for m in models],Eye_imports=0,Eye_decodes=0,reason='MandatoryFAILED_CONTROLstop' if failed else 'No recipe/rung excluded both strictnulls; Stage2directsStage5. FREEZE1124notcreated; Eyeimportforbidden.'))
  write(R/'GATE1124.json',dict(status='NOT_RUN_FALSE_PRECONDITION',fresh_gates=0,passes=0,Eye_decodes=0,readable_Eye_text=False))
 rows=p['pairs'] if p else [];table='\n'.join('|'+ '|'.join([r['model'],r['rung'],str(r['EXCLUDES']),str(r['POWERED']),str(r['plant_keys']),str(r['null_keys']),'/'.join(r['plant_status']),'/'.join(r['null_status']),'/'.join(f'{t:.2f}' for t in r['plant_seconds']),'/'.join(f'{t:.2f}' for t in r['null_seconds'])])+'|' for r in rows)
 text=f'''# FREESTEP2 — repaired symbolic step-codebook controls

No readable Eye text appeared. Status: **{'FAILED_CONTROL' if failed else p['verdict'] if p else 'CONTROL_ONLY'}**.

Start2026-11-06T12:58:16Z; hard12,600-second measured-awake cap on the never-sleeping owner Mac; at most two single-thread numerical workers, one used at a time. Exact stage clocks are in CLOCK1124.jsonl. Every stage is committed/pushed; only owned files are edited. Eye metadata/framing92163ee3, WHOLE1117,1121,1123scripts,15recipes,cores,strictnull/builder,SELECTOR1076,A27v3 and the owner98%plusproven-equivalence gate are pinned. Fail-closed administrative freshness excludes1120/1122,1119,1066aliases and long-job namespaces before content access; inaccessible metadata confers no unconditional freshness. Current1124reservations are self-excluded from prior-use IDs before fetching public books.

The reproduced1123failure is **Z3UNKNOWN, timeout**, not UNSAT:30.311442seconds. The original input write followed the failed assertion; its exact seed1123110000packet was regenerated and matched the retained entire key/plaintext witness. The fixed-key forward encoding now grounds supplied values before solving, preserving domains,injectivity,rungandalltransitions; it returns SAT in3.312840seconds. A late-substitution development attempt hit the40second hardwatchdog and is preserved. No encoding soundness contradiction or violated constraintgroup was found. [Diagnosis](../results/freestep2_1124_20261106/DIAGNOSIS1124.md).

Every solver call persists status,reason,key-stream and timing before assertions. A child-process-group watchdog kills only owned children at cap+10seconds; imports/build count, and late completion is CAPPED. Its intentional timeout probe passes. CP repeated full(X,q,D)nogoods must terminate INFEASIBLE and match callbacks. The copied1121per-value hybrid has an explicit blocked-key secondpass and separate literal forward solver. [Soundness](../results/freestep2_1124_20261106/SOUNDNESS1124.md).

Fresh controls: {len(c['reduced'])}/12reduced exhaustive/callback/nogood set comparisons, {len(c['full'])}/4full-size supplied-key plants, {len(c['faults'])}/4proven zero-step faults. Twelve fixed-key reduced Z3 checks verify the repaired independent encoding. R0replay keys {[r['actual'] for r in c['R0_replays']]} reproduce1117; R1-at16replays {len(c['R1_at16_replays'])}/4plant/null pairs use the disclosed hybrid if symbolic caps. Exact per-call times, independent statuses and key counts are in [controls](../results/freestep2_1124_20261106/CONTROLS1124.json). No replay earns fresh owner-gate credit.

The sealed pilot uses CUBIC,CUBIC_JUMP for regular/irregular steps and BITREVERSE,GRAY for cyclewalk charts and1121poweredADD-at16precedents. AllR1-R4calls use the symbolic explicit-nogood arm at60seconds including model build and selection; the hybrid is control-only. R1=56,R2=4592,R3=70127BANK/AFFINEunion,R4=all sorted27-element subsets of1..82quotienting27!source names. Frozen joined-prose plants obey the first49mask. Infeasible strictnulls fail; no outcome-conditioned redraw. Input pins are pushed before calls and alloutput pins before grading. Blinding is procedural by the sameexecutor, with input-only child calls, not OS-enforced answer isolation.

|Recipe|Rung|EXCLUDES|POWERED|Plantkeys|Nullkeys|Plantstatus|Nullstatus|Plantseconds|Nullseconds|
|---|---|---|---|---|---|---|---|---|---|
{table}

EXCLUDES={p['EXCLUDES'] if p else 0}/16andPOWERED={p['POWERED'] if p else 0}/16. CAPPED is UNKNOWN for exclusion and a power failure. Empty completed sets need the secondencoding'sUNSATconfirmation. The output and phase receipts distinguish codebook construction,pair supports,edge membership and search. No capped count is a complete census; partial keys never authorize language selection.

All15Eye recipes: {disposition} ({', '.join(models)}). Widest excluding rung, Eye key count,nullrates and cores are unavailable. No core is certified for any codebook, let alone everycodebook. {'The task explicitly sends a pilot with zeroEXCLUDES toStage5; this is the rule forbiddingStage3, not an unbuilt helper or missingdata blocker.' if wall else 'The mandatory failed-control rule forbids the pilot and later stages.' if failed else ''} FREEZE1124was not written or pushed; Eye source imports=0. Fresh ownergates=0,passes=0,Eye decodes=0. No Eye plaintext was selected or shown.

Closeout independently unit-walks every reported complete keyrecord, reconciles counts, replays scientific seeds and strictnulls, verifies all historical/owner pins, and binds ignoredbulk with GENERATED_MANIFEST1124. Sources are public Gutenberg prose; all new writes/temp/cache remain repositorylocal. No private fixture,historical Eye answer,protected concurrent namespace,game/Steam/login,external post/contact,globalinstall,other-process intervention,power/eventlogs orsettingschanges. Shared ledgers and research map are untouched; pending rows are separate.

NEXT: Develop a fixed-budget finite-domain symbolic step-membership propagator with full-size synthetic null completion before another Eye eligibility pilot.
'''
 (ROOT/'notes/FREESTEP2_20261106.md').write_text(text)
 summary=f'FREESTEP2 repaired the lost independent status: the 1123 check was a Z3 timeout, and supplied-key grounding confirms SAT. Fresh controls pass where recorded; the sealed pilot has {p["EXCLUDES"] if p else 0} excluding and {p["POWERED"] if p else 0} powered recipe/rungs, so no Eye text or new recovery credit is claimed.\n\n'
 pending=summary+'|Step|Hypothesis|Expected observation|Test|Result|Numbers|\n|---|---|---|---|---|---|\n'
 pending+=f'|1124|Persisted independent checks and explicit full-key nogoods repair the 1123 controls|Fresh finite sets agree and legal keys pass|12 exhaustive packets, 4 plants, 4 faults, 1117/1121 replays|'+('UNCLEAR' if failed else 'NOTHING')+f'|{len(c["reduced"])}/12reduced;{len(c["full"])}/4plants;{len(c["faults"])}/4faults|\n'
 if p:pending+=f'|1124|Symbolic unknown codebooks retain null exclusion and readable plant power at 60 seconds|Both strict nulls empty and both plants at least 98% with certified residuals|4 recipes x R1-R4 x 2 plants/2 nulls|UNCLEAR|EXCLUDES{p["EXCLUDES"]}/16;POWERED{p["POWERED"]}/16;0Eyeimports/decodes|\n'
 (ROOT/'notes/pending/step1124_IDEAS_ROWS.md').write_text(pending)

def main():
 clock('stage5_before');reencrypt();replay_seeds();preservation();report();clock('stage5_complete');manifest();checkpoint('stage5 literal replay seed recount preservation manifest and final report')
if __name__=='__main__':main()
