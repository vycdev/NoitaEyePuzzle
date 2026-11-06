"""Static closeout after mandatory replay stop. Never runs another search."""
from cb1127_common import *
from cb1127_runner import canonical
import statistics

def literal(m,ct,key):
 """Separate swap-then-left-rotate card arrays, no circuit or model decoder."""
 inv=key['inverse_naming'];h=key['h'];assert sorted(inv)==list(range(m['n']));assert len(h)==m['A'] and all(0<=c<m['K'] for c in h)
 deck=[-1]*m['n']
 for g,s in enumerate(inv):deck[s]=g
 out=[];re=[]
 for row in ct:
  cards=deck[:];pt=[]
  for g in row:
   site=cards.index(g);assert site in m['bank'];a=m['bank'].index(site);pt.append(a)
   if h[a]:
    p,q=m['edges'][h[a]-1];cards[p],cards[q]=cards[q],cards[p]
   cards=cards[1:]+cards[:1]
  out.append(pt);cards=deck[:];rr=[]
  for a in pt:
   rr.append(cards[m['bank'][a]])
   if h[a]:
    p,q=m['edges'][h[a]-1];cards[p],cards[q]=cards[q],cards[p]
   cards=cards[1:]+cards[:1]
  re.append(rr)
 assert re==ct
 return out

def parse_input(path):
 lines=Path(path).read_text().splitlines();h=list(map(float,lines[0].split()));ne=int(h[4]);B=int(h[5]);start=2+ne
 ct=[list(map(int,s.split()))[1:] for s in lines[start:start+B]]
 crib=[list(map(int,s.split())) for s in lines[start+B:start+2*B]]
 return ct,crib

def audit_existing():
 clock('stage5_static_audit_before');assert (R/'FAILED_CONTROL1127.json').exists()
 pr=sealed1122('PILOT_OUTPUT_SEAL1122.json');comp=sealed1122('COMPLETION_OUTPUT_SEAL1122.json');gate=sealed1122('GATE_OUTPUT_SEAL1122.json')
 # Preserve the original adapter's duplicated initial rows, and disclose them.
 pilot=pr['rows']+comp['rows'];selected=[r for r in pilot if r['rung']==151 or r['result']['status'] in ['COMPLETE','EMPTY']]+gate['rows']
 refs={f'replay{i}':r for i,r in enumerate(selected)};members={r['uid']:r['model'] for r in read(R/'MEMBERS1127.json')}
 rows=[json.loads(s) for s in (G/'runs/replay1122_synthetic.jsonl').read_text().splitlines()];unique={};matches=collections.Counter();disagreements=[];native=collections.defaultdict(list);historical=collections.defaultdict(list);keys=chars=0;prefix=0;seen_failure=False
 for r in rows:
  ref=refs[r['label']];ct,crib=parse_input(ROOT/ref['result']['input']['path']);m=members[ref['uid']];old=read(ROOT/ref['result']['output']['path']);ident=ref['result']['label'];unique[ident]=(r,ref)
  for k in r['keys']:
   pt=literal(m,ct,k);assert all(all(a<0 or a==p for a,p in zip(c,row)) for c,row in zip(crib,pt));seen=set(sum(ct,[]));used=set(sum(pt,[]));exactmult=math.factorial(m['n']-len(seen))*m['K']**(m['A']-len(used));assert int(k['multiplicity'])==exactmult;keys+=1;chars+=sum(map(len,pt))
  same=r['status']==old['status'] and sum(int(k['multiplicity']) for k in r['keys'])==ref['result']['complete_key_count'] and canonical(m,ct,r['keys'])==canonical(m,ct,old['keys'])
  if not same:disagreements.append(dict(label=r['label'],historical_label=ident,rung=ref['rung'],uid=ref['uid'],old=old['status'],new=r['status'],seconds=r['seconds'],nodes=r['nodes']));seen_failure=True
  elif not seen_failure:prefix+=1
  matches[(ref['rung'],same)]+=1
 unique_counts=collections.Counter();unique_matches=collections.Counter()
 for r,ref in unique.values():
  rung=ref['rung'];unique_counts[rung]+=1;ok=ref['result']['label'] not in {z['historical_label'] for z in disagreements};unique_matches[(rung,ok)]+=1
  if rung==151:native[ref['kind']].append(r['seconds']);historical[ref['kind']].append(ref['result']['wall_seconds'])
 speed={}
 for kind,v in native.items():
  old=historical[kind];speed[kind]=dict(calls=len(v),batch_native_median=statistics.median(v),batch_native_max=max(v),batch_native_total=sum(v),historical_subprocess_wall_median=statistics.median(old),historical_subprocess_wall_total=sum(old),comparison='Native call time excludes reused topology setup and input/output; historical wall includes launch/setup. Descriptive only, not a completed wall-time benchmark or price.')
 assert len(disagreements)==1 and disagreements[0]['historical_label']=='pilot_r18_wrong2_c6_u253'
 # Every already emitted key is checked, even outputs materialized before comparison stopped.
 for label in ['controls_reduced','faults','supplied']:
  rr=[json.loads(s) for s in (G/f'runs/{label}.jsonl').read_text().splitlines()]
  if label=='controls_reduced':
   control=read(R/'CONTROLS1127.json')['reduced'];lookup={f"tiny{x['case']}_{j}":(x['model'],x['packet'],c) for x in control for j,c in enumerate(x['cribs'])}
  elif label=='supplied':
   lookup={}
   for x in read(R/'CONTROLS1127.json')['supplied']:
    a=read(ROOT/x['fixture']['path']);lookup[f"supplied{x['case']}"]=(a['model'],a['ciphertext'],[r[:n] for r,n in zip(a['plaintext'],SHAPE)])
  else:lookup={f"fault{x['case']}":(x['model'],x['packet'],x['crib']) for x in read(R/'FAULT_PREMISES1127.json')['faults']}
  for r in rr:
   m,ct,crib=lookup[r['label'].removesuffix('_again')]
   for k in r['keys']:
    pt=literal(m,ct,k);assert all(all(a<0 or a==p for a,p in zip(c,row)) for c,row in zip(crib,pt));keys+=1;chars+=sum(map(len,pt))
 # Replay only this run's new randomization: the 12 frozen crib order permutations.
 shuffle=[];ctrl=read(R/'CONTROLS1127.json')['reduced'];allr=[json.loads(s) for s in (G/'runs/controls_reduced.jsonl').read_text().splitlines()]
 for x in ctrl:
  i=x['case'];order=[f'tiny{i}_{j}' for j in range(3)];random.Random(11271000+i).shuffle(order);actual=[r['label'].removesuffix('_again') for r in allr if r['label'].startswith(f'tiny{i}_') and r['label'].endswith('_again')];assert actual==order;shuffle.append(dict(case=i,seed=11271000+i,order=order,exact=True))
 write(R/'SEED_REPLAY1127.json',dict(orders=shuffle,exact=12,fresh_plants_generated=0,source_content_fetches=0,scope='Only new1127randomness was shuffled control order; synthetic ciphertext/crib fixtures reused immutable1122pins. No fresh gate generation or answers.'))
 write(R/'LITERAL_REPLAY1127.json',dict(status='PASS',representatives=keys,characters=chars,method='Independent literal swap then left rotate arrays; all already reported keys, including pre-materialized outputs after the mandatory comparison stop. Exact ciphertext and supplied crib checked. No circuit/search or new fitted calls.'))
 write(R/'REPLAY1127.json',dict(status='FAILED_CONTROL',calls_materialized=len(rows),distinct_calls=len(unique),duplicate_calls=len(rows)-len(unique),duplicate_cause='Adapter concatenated the initial1530row seal with the full2016row completion seal; completion already contains the initial rows. Repeated outputs are not new coverage. Original adapter and raw files preserved without retry.',prefix_comparisons_before_first_disagreement=prefix,static_closeout_recount=True,disagreements=disagreements,unique_by_rung={str(k):v for k,v in unique_counts.items()},unique_agreement={str(k):v for k,v in unique_matches.items()},timing_fields_excluded=True,continued_search_after_detection=0,subsequent_outputs='Batch had finished before Python comparison; static closeout compares existing bytes only, never resumes the stopped run.',speed=speed,input=pin(G/'runs/replay1122_synthetic.txt'),output=pin(G/'runs/replay1122_synthetic.jsonl')))
 write(R/'PRICE_DISPOSITION1127.json',dict(status='NOT_PRICED',reason='Stage1 mandatory FAILED_CONTROL stop before Stage2. Existing native-only timing is insufficient for the required end-to-end batch price.',full_remaining_real_entries=5495,equal_decoys=5495,Eye_and_null_parents=5,members=40,remaining_calls=5495*2*5*40,replay_calls=10000,total_proposed_calls=5495*2*5*40+10000,forecast_seconds=None,REQUEST_DRAFT_1127_READY='Not written: no passing replay or valid price; no menu prefix frozen.'))
 write(R/'EYE_DISPOSITION1127.json',dict(status='FORBIDDEN_AFTER_FAILED_CONTROL',raw_reads=0,raw_hashes=0,frozen_Eye_replay_calls=0,new_Eye_real_calls=0,new_Eye_decoy_calls=0,new_Eye_null_calls=0,keys=0,caps=0,readable_texts=0,previous_entries_tried=25,new_entries_tried=0,total_distinct_real_entries_tried=25,full_real_entries=5520,remaining_real_entries=5495,gate='UNRUN',FREEZE1127='NOT_CREATED'))
 clock('stage5_static_audit_complete',literal_keys=keys,literal_characters=chars,unique_replays=len(unique),disagreements=len(disagreements));return read(R/'REPLAY1127.json')

def fold_closing():
 rows=[];raw=(ROOT/'notes/IDEAS.md').read_bytes();deferred=[]
 subprocess.run(['git','-c','pack.threads=1','fetch','origin','main'],check=True)
 for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  rel=str(p.relative_to(ROOT));step=int(re.search(r'step(\d+)',p.name)[1])
  if step in [1124,1126]:deferred.append(dict(path=rel,reason='Task explicitly defers running namespace; payload unread'));continue
  log=subprocess.check_output(['git','log','origin/main','--format=%H %s','--grep='+str(step)],text=True)
  closes=[s for s in log.splitlines() if re.search(r'final.*(close|deliver|report|audit)|closeout|handoff|closing|stage5.*report',s,re.I)]
  if not closes:deferred.append(dict(path=rel,reason='No final close on origin/main; unread'));continue
  try:blob=subprocess.check_output(['git','show','origin/main:'+rel],stderr=subprocess.DEVNULL)
  except subprocess.CalledProcessError:continue
  save=G/'ledger_fold_closing'/p.name;save.parent.mkdir(parents=True,exist_ok=True);save.write_bytes(blob)
  if blob not in raw:raw+=b'\n\n'+blob
  rows.append(dict(path=rel,final_close_commit=closes[0].split()[0],pin=pin(save)));p.unlink()
 (ROOT/'notes/IDEAS.md').write_bytes(raw);write(R/'LEDGER_FOLD_CLOSING1127.json',dict(rows=rows,deferred=deferred));return rows

def report():
 x=read(R/'REPLAY1127.json');lit=read(R/'LITERAL_REPLAY1127.json');speed=x['speed'];lines=[]
 for kind,s in speed.items():lines.append(f"|{kind}|{s['calls']}|{s['batch_native_median']:.6f}|{s['batch_native_max']:.6f}|{s['historical_subprocess_wall_median']:.6f}|")
 text=f'''# CRIBBATCH — step 1127

No readable Eye text appeared. **FAILED_CONTROL** stops this run before pricing,
fresh gate generation, FREEZE1127 or Eye access. The independent batch engine
passes its physical/exhaustive controls, but fails the required replay under the
frozen caps. This is a performance/verdict disagreement, not a contrary legal key
or a refutation of 1122's EMPTY result. Caps remain UNKNOWN.

Start **2026-11-06T14:15:58Z**, hard 12,600 measured awake seconds on the nonsleeping
Mac. One native search worker, one numerical thread, no subagents. All task writes,
compiler temporary files, caches and bulk stay under this repository, principally
ignored generated/cb1127. No game, saves, login, private fixture, scratch search,
historical Eye answer, protected1066 alias, running fs1124/m93_1126 scientific
namespace, long-job copy, m69 queue-generated area, other-process intervention,
settings or power/event-log access. No AGENTS.md completion section was added.

Stage0 pins metadata packet92163ee3 and933/959 framing, forty KTIER1110 members,
SOUNDNESS/FREEZE/MENUS/EYE/GATE/PILOT1122 and its request draft, read-only lane2
1089 menus/projection/decoys, joined-prose source builder, strict1084 null law,
SELECTOR1076, A27v3 and unchanged owner98%plusprovenequivalence rule. The fail-closed
administrative audit reads **4,408 observations**, reserves **62 book IDs** before
source content, and asserts allowlists both before batch access and per blob.
Freshness is limited by inaccessible/excluded metadata; no source was fetched.
Final handoffs1120/1121 were folded at Stage0;1122/1125 were already folded.
1123's committed stage5 report is folded at closeout;1124/1126 stay deferred.

Stage1 independently implements literal permutation circuits from model definitions
and [SOUNDNESS1122](../results/cribshare_1122_20261106/SOUNDNESS1122.md), without
copying cs1122/ks1119 search source. One packet/member circuit serves multiple
cribs; origin, naming, source, action and shared-map domains roll back on an undo
trail. A perfect-matching filter enforces reset naming. No learned state crosses
cribs and language never prunes. [SOUNDNESS1127](../results/cribbatch_1127_20261106/SOUNDNESS1127.md)
was written before controls. **36/36** exhaustive conditioned/unconditioned/wrong
crib comparisons on **12 reduced packets**, **36/36** shuffled-order repeats,
**4/4** supplied-key full-size controls and **4/4** independently exhaustive
faults (including a wrong crib) pass.

The replay batch materialized **{x['calls_materialized']} calls**, representing
**{x['distinct_calls']} distinct historical calls**, before the Python comparison
started. An adapter bookkeeping defect concatenated the initial seal with the
full completion seal, repeating **{x['duplicate_calls']} calls**; repetitions earn no
new coverage. Original source and outputs are preserved without tuning or retry.
The first disagreement follows **{x['prefix_comparisons_before_first_disagreement']} matching materialized outputs**:
`pilot_r18_wrong2_c6_u253`, plant2, real wrong-crib index6/menu index2, member253.
1122 completed **EMPTY**,2,439nodes,6.602019search seconds (6.680135wall).
1127 returned **CAPPED**,zero keys,1,024nodes,12.531573seconds under the10second,
10million-node settings. Checking time only every256nodes allowed a **2.531573s**
overshoot. The timer cadence is inadequate and needs repair in a later task.

The mandatory FAILED_CONTROL stop applies even though the difference is a cap.
No new search occurred after detection. Static closeout compares only the
already materialized bytes: all **992 distinct151-rung calls** (672pilot+320gate)
and all **663 completed52-rung calls** agree in verdict and canonical key set;
**340/341 completed18-rung calls** agree, with the single cap discrepancy above.
This descriptive recount does not undo the stop or earn fresh gate credit.
The322 capped1122short-rung calls were outside the required completed-call replay.

Existing151-rung native timings are descriptive only:

|Call kind|Distinct calls|1127native median s|1127native max s|1122subprocess wall median s|
|---|---:|---:|---:|---:|
{chr(10).join(lines)}

Native times exclude reused circuit setup and I/O, while1122wall includes launch
and setup. They are not an end-to-end speedup or valid price certificate.
Stage2 therefore remains **NOT_PRICED**, with no forecast and no frozen prefix.
The proposed remainder is **2,198,000calls** (5,495real+5,495decoy entries,
fiveparents,40members), plus10,000replaycalls. No REQUEST_DRAFT_1127_READY was
issued because no passing replay or valid price supports one.

Stage3's fresh crib-conditioned owner gate is **UNRUN**. No1127source content,
plants,nulls,selected answers or gate outputs were generated. Stage4 is explicitly
blocked by the task's replay-stop rule: **zero Eye reads/hashes, zero1122Eye replay
calls, zero new real/decoy/null calls, zero keys and zero caps**. Prior coverage
stays **25/5,520real entries**, leaving **5,495**. An untried entry is not EMPTY;
no member exclusion or new cipher SIGNAL follows. Owner gate unchanged.

Stage5 independently verifies **{lit['representatives']} emitted key representatives /
{lit['characters']} characters** using literal swap-then-left-rotate card arrays,
checking every supplied crib and exact re-encryption, including outputs already
materialized after the first comparison failure. Exact integer multiplicities
and all12new shuffled-order seeds replay. No fresh source/key seed exists to
replay. GENERATED_MANIFEST1127 binds bulk inputs, outputs, binaries, dependencies,
seeds and exact commands. Historical pins and owner rule are rechecked unchanged.
Ledger/map tests, whitespace and staged artifact budget complete before delivery.

NEXT: Repair batch short-crib propagation cost and timer checks on the first18-rung replay discrepancy, then rerun the complete synthetic agreement suite.
'''
 # Fill exact completed-call rung counts from the audit rather than a historical narrative.
 for rung in [52,18]:
  good=x['unique_agreement'].get(str((rung,True)),0);bad=x['unique_agreement'].get(str((rung,False)),0)
  if rung==52:text=text.replace('663 completed52-rung',f'{good} completed52-rung')
  else:text=text.replace('340/341 completed18-rung',f'{good}/{good+bad} completed18-rung')
 text=text.replace('The322 capped1122short-rung calls','The331 capped1122short-rung calls')
 (ROOT/'notes/CRIBBATCH_20261106.md').write_text(text)
 p=ROOT/'notes/IDEAS.md';s=p.read_text();start=s.index('## November 6, 2026 — CRIBBATCH step 1127');end=s.index('\n\n',s.index('\n\n',start)+2)
 summary='## November 6, 2026 — CRIBBATCH step 1127\n\nAn independent batch program passed small exhaustive checks and four known-key puzzle controls. It matched the long-opening synthetic results but ran out of time on one shorter-opening replay that the earlier program completed. The required stop rule kept the fresh recovery gate and all Eye tests unrun. No readable Eye text appeared, and only the earlier 25 of 5,520 opening guesses remain tried. The next task is to fix the slow short-opening case and timer checks before repeating synthetic validation.'
 s=s[:start]+summary+s[end:];s+='\n\n| Tier | Idea / scope | Result | Evidence |\n|---|---|---|---|\n|1|new1770 / CRIBBATCH1127: independent batched crib engine and exact CRIBSHARE1122 replay before full151menu|UNCLEAR / FAILED_CONTROL:12reduced packets,36exhaustive+36shuffle comparisons,4supplied plants,4faults pass;992distinct151calls agree; one completed18call becomesCAPPED; no fresh gate or Eye calls|[CRIBBATCH note](CRIBBATCH_20261106.md); results/cribbatch_1127_20261106/REPLAY1127.json|\n'
 p.write_text(s)

def manifest():
 files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file() and p.name not in ['generated_manifest.json','close.log'] and not any(s in p.parts for s in ['cache','tmp'])]
 index=G/'generated_manifest.json';write(index,dict(files=[p for p in files if p['path']!='generated/cb1127/generated_manifest.json']))
 write(R/'GENERATED_MANIFEST1127.json',dict(excluded=['cache/','tmp/','close.log (live controller transcript; scientific receipts are separate)','generated_manifest.json (bound by the committed index pin)'],index=pin(index),files=len(files),bytes=sum(p['bytes'] for p in files),regeneration=['/Users/vycdev/eyeloop/venv/bin/python -B scripts/cb1127_stage0.py','/Users/vycdev/eyeloop/venv/bin/python -B scripts/cb1127_controls.py controls','/Users/vycdev/eyeloop/venv/bin/python -B scripts/cb1127_controls.py replay # expected FAILED_CONTROL; never proceed to Eye','/Users/vycdev/eyeloop/venv/bin/python -B scripts/cb1127_close.py'],commands_are_documentation_not_authorization=True,seeds=dict(control_shuffle=list(range(11271000,11271012)),fresh_gate_plants='UNGENERATED',fresh_gate_nulls='UNGENERATED'),dependencies=dict(python=sys.version,compiler=subprocess.check_output(['clang++','--version'],text=True).splitlines()[0]),sources='No source content fetched; inherited administrative pins and immutable synthetic fixtures only.',binary=pin(G/'batch'),owned_scripts=[pin(p) for p in sorted((ROOT/'scripts').glob('cb1127_*')) if p.is_file()]))

def main():
 audit_existing();folds=fold_closing();report()
 p=read(R/'PINS1127.json');assert all(sha(ROOT/f['path'])==f['sha256'] for f in p['files']);assert hashlib.sha256((ROOT/'AGENTS.md').read_text().split('# Superseded:')[0].encode()).hexdigest()==p['owner_gate_sha256']
 subprocess.run([sys.executable,'-B','scripts/build_research_map.py'],check=True);subprocess.run(['node','tests/test_research_map.cjs'],check=True);manifest()
 write(R/'FINAL_VALIDATION1127.json',dict(status='PASS_STATIC_CLOSEOUT_RUN_FAILED_CONTROL',historical_pins_unchanged=True,owner_rule_unchanged=True,research_map_tests='PASS11',literal=pin(R/'LITERAL_REPLAY1127.json'),seed=pin(R/'SEED_REPLAY1127.json'),manifest=pin(R/'GENERATED_MANIFEST1127.json'),Eye_reads=0,Eye_hashes=0,helper_processes_remaining=0))
 clock('stage5_complete');checkpoint('stage5 static literal recount manifest failed-control report ledger and map',extra=['notes/IDEAS.md','research-map.html',*[r['path'] for r in folds]])
if __name__=='__main__':main()
