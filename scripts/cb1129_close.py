"""Independent literal puzzle replay, seed checks, recount and compact closeout."""
from cb1129_common import *
import statistics

def literal(m,ct,key):
 """Separate physical swap-then-left-rotate arrays; no circuit/model decoder."""
 inv=key['inverse_naming'];h=key['h'];assert sorted(inv)==list(range(m['n']));assert len(h)==m['A'] and all(0<=c<m['K'] for c in h);deck=[-1]*m['n']
 for g,s in enumerate(inv):deck[s]=g
 out=[];re=[]
 for row in ct:
  cards=deck[:];pt=[]
  for g in row:
   site=cards.index(g);assert site in m['bank'];a=m['bank'].index(site);pt.append(a)
   if h[a]:p,q=m['edges'][h[a]-1];cards[p],cards[q]=cards[q],cards[p]
   cards=cards[1:]+cards[:1]
  out.append(pt);cards=deck[:];rr=[]
  for a in pt:
   rr.append(cards[m['bank'][a]])
   if h[a]:p,q=m['edges'][h[a]-1];cards[p],cards[q]=cards[q],cards[p]
   cards=cards[1:]+cards[:1]
  re.append(rr)
 assert re==ct
 return out

def literal_all():
 clock('stage5_literal_before');keys=chars=calls=0;receipts=[];maxover=0.;coverage=collections.Counter();eye_counts={};seen_labels=set()
 frozen=read(R/'FREEZE1129.json');em=read(ROOT/frozen['entries']['path']);members={r['uid']:r['model'] for r in read(R/'MEMBERS1129.json')};es=read(R/'EYE_INPUT_SEAL1129.json');parents=[read(ROOT/es['parent']['path'])['ciphertext']]+[read(ROOT/p['packet']['path'])['ciphertext'] for p in es['nulls']]
 expected={k:[[str(len(r))+' '+' '.join(map(str,r))+'\n' for r in e['crib']] for e in v] for k,v in em.items()}
 # Enumerate only owned native run pairs, never unrelated research directories.
 for path in sorted((G/'runs').rglob('*.txt')):
  out=path.with_suffix('.jsonl');assert out.is_file();kc=cc=nc=0;seen_labels=set()
  eye=re.fullmatch(r'(new|replay)_u(\d+)',path.stem)
  if eye:
   phase,uid=eye[1],int(eye[2]);eye_counts[(phase,uid)]={k:collections.Counter() for k in ['real','decoy','nulls']}

  with path.open() as f,out.open() as o:
   def take():
    s=f.readline();assert s,'Truncated native input';return s
   blocks=int(take())
   for _ in range(blocks):
    n,A,K,B=map(int,take().split());bank=list(map(int,take().split()));U=[list(map(int,take().split())) for _ in range(K)];ct=[]
    for _ in range(B):
     v=list(map(int,take().split()));assert v[0]==len(v)-1;ct.append(v[1:])
    edges=[]
    assert U[0]==[(s+1)%n for s in range(n)]
    for u in U[1:]:
     T=[u[(s-1)%n] for s in range(n)];p=[s for s in range(n) if T[s]!=s];assert len(p)==2 and T[p[0]]==p[1] and T[p[1]]==p[0];edges.append(p)
    m=dict(n=n,A=A,K=K,bank=bank,edges=edges);block_pi=None
    if eye:
     mm=members[uid];assert (n,A,K,bank,U)==(mm['n'],mm['A'],mm['K'],mm['bank'],actions(mm))
    for _ in range(int(take())):
     line=take().split();label=line[0];sec=float(line[1]);crib=[take() for _ in range(B)];fixedn=take();fixedh=take()
     if eye:
      match=re.fullmatch(r'(new|replay)_u(\d+)_p(\d+)_(real|decoy)(\d+)',label);assert match
      ph,u,pi,kind,ci=match.groups();u,pi,ci=int(u),int(pi),int(ci);assert (ph,u)==(phase,uid) and 0<=pi<5
      assert label not in seen_labels;seen_labels.add(label)
      if block_pi is None:assert ct==parents[pi];block_pi=pi
      else:assert pi==block_pi
      assert sec==(60 if pi==0 and kind=='real' else 10) and int(line[2])==10000000;assert fixedn.strip()==fixedh.strip()=='0'
      assert crib==expected[('replay_' if phase=='replay' else '')+kind][ci],('CRIB_ADAPTER',label)
     raw=o.readline()
     if not raw:continue # A time-limited run may have an unstarted suffix.
     try:r=json.loads(raw)
     except json.JSONDecodeError:continue # Only interrupted final line; runner has certified this.
     assert r['label']==label,(path,label,r['label']);nc+=1;maxover=max(maxover,r['seconds']-sec);coverage[r['status']]+=1
     if eye:
      ec=eye_counts[(phase,uid)]['nulls' if pi else kind];ec['calls']+=1;ec['empty']+=r['status']=='EMPTY';ec['complete']+=r['status']=='COMPLETE';ec['caps']+=r['status']=='CAPPED';ec['legal_witnesses']+=len(r['keys']);value=sum(int(k['multiplicity']) for k in r['keys']);ec['complete_keys']+=value if r['status']!='CAPPED' else 0;ec['found_key_lower_bound']+=value

     for k in r['keys']:
      fn=list(map(int,fixedn.split()));fh=list(map(int,fixedh.split()));assert fn[0]==len(fn)-1 and fh[0]==len(fh)-1
      assert all(v<0 or k['inverse_naming'][g]==v for g,v in enumerate(fn[1:]));assert all(v<0 or k['h'][a]==v for a,v in enumerate(fh[1:]))
      pt=literal(m,ct,k);cribv=[list(map(int,s.split()))[1:] for s in crib];assert all(all(a<0 or a==p for a,p in zip(c,row)) for c,row in zip(cribv,pt));mult=math.factorial(n-len(set(sum(ct,[]))))*K**(A-len(set(sum(pt,[]))));assert int(k['multiplicity'])==mult;kc+=1;cc+=sum(map(len,pt))
     if r['status']=='EMPTY':assert not r['keys']
     if r['status']=='COMPLETE':assert r['keys']
   assert not f.read().strip();assert not o.read().strip()
  keys+=kc;chars+=cc;calls+=nc;receipts.append(dict(input=pin(path),output=pin(out),calls=nc,representatives=kc,characters=cc))
 assert maxover<=.1,('TIMER_OVERSHOOT',maxover)
 for phase,filename in [('new','EYE1129.json'),('replay','EYE_REPLAY1129.json')]:
  for one in read(R/filename)['per_member']:
   for k in ['real','decoy','nulls']:
    for field in ['calls','empty','complete','caps','legal_witnesses','complete_keys','found_key_lower_bound']:
     assert eye_counts[(phase,one['uid'])][k][field]==one[k][field],('INDEPENDENT_EYE_RECOUNT',phase,one['uid'],k,field)

 write(R/'LITERAL_REPLAY1129.json',dict(status='PASS',representatives=keys,characters=chars,calls=calls,status_counts=dict(coverage),Eye_adapter_and_raw_counts_verified=True,maximum_search_cap_overshoot=maxover,method='Independently infer physical swaps from supplied literal action permutations; literal card decode and reencrypt every emitted representative, exact crib checks and Python integer multiplicities. Every output reference counted, including repeated timing jobs.',runs=receipts));clock('stage5_literal_complete',keys=keys,characters=chars,calls=calls)

def seed_replay():
 clock('stage5_seed_replay_before');from cb1129_controls import plant
 from cb1129_sources import fragmented,strict_null
 reduced=read(R/'CONTROLS1129.json')['reduced'];orders=[]
 rr=[json.loads(s) for s in (G/'runs/controls_reduced.jsonl').read_text().splitlines()]
 for x in reduced:
  a=plant(x['seed'],x['model'],[8,9,10]);assert a['ciphertext']==x['packet'];i=x['case'];order=[f'tiny{i}_{j}' for j in range(3)];random.Random(1129120000+i).shuffle(order);actual=[r['label'].removesuffix('_again') for r in rr if r['label'].startswith(f'tiny{i}_') and r['label'].endswith('_again')];assert actual==order;orders.append(dict(case=i,seed=1129120000+i,order=order))
 for x in read(R/'CONTROLS1129.json')['supplied']:
  a=read(ROOT/x['fixture']['path']);assert plant(x['seed'],a['model'],L)==a
 gs=read(R/'GATE_INPUT_SEAL1129.json');gate=[]
 for p in gs['cases']:
  a=read(ROOT/p['answer']['path']);b=fragmented(a['model'],a['seed'],a['books']);b['member_uid']=a['member_uid'];assert b==a;gate.append(dict(seed=a['seed'],book=a['books'],exact=True))
 for p in gs['nulls']:
  parent=read(ROOT/gs['cases'][p['case']]['packet']['path'])['ciphertext'];ct,cert=strict_null(parent,p['seed']);old=read(ROOT/p['packet']['path']);assert ct==old['ciphertext'] and json.loads(json.dumps(cert))==old['certificate']
 eye=0
 if (R/'EYE_INPUT_SEAL1129.json').exists():
  s=read(R/'EYE_INPUT_SEAL1129.json');parent=read(ROOT/s['parent']['path'])['ciphertext'];oldseal=read(ROOT/'results/cribshare_1122_20261106/EYE_INPUT_SEAL1122.json')
  for p in s['nulls']:
   ct,cert=strict_null(parent,p['seed']);old=read(ROOT/p['packet']['path']);assert ct==old['ciphertext'] and json.loads(json.dumps(cert))==old['certificate'];hist=next(v for v in oldseal['nulls'] if v['seed']==p['seed']);assert ct==read(ROOT/hist['packet']['path'])['ciphertext'];eye+=1
 write(R/'SEED_REPLAY1129.json',dict(status='PASS',reduced=12,shuffle_orders=orders,supplied=4,gate_plants=gate,gate_nulls=4,Eye_nulls=eye,Eye_nulls_equal1122=eye,separation='Post-selection and post-answer grading only; original Eye source not reread.'))
 clock('stage5_seed_replay_complete',gate=4,nulls=4,Eye_nulls=eye)

def tally(x):
 return {k:{field:sum(r[k][field] for r in x['per_member']) for field in stats_fields} for k in ['real','decoy','nulls']}
stats_fields=['calls','empty','complete','caps','legal_witnesses','complete_keys','found_key_lower_bound','readable']

def recount():
 clock('stage5_recount_before');from cb1129_replay import historical_calls
 refs=historical_calls();assert len(refs)==2005;r=read(R/'REPLAY1129.json');assert r['matches']==2005 and not r['failures'] and not r['speed_gaps'];f=read(R/'FREEZE1129.json') if (R/'FREEZE1129.json').exists() else None
 out=dict(synthetic_replay=2005,matches=2005,speed_gaps=0,failures=0,Eye_reads=0,replay_calls=0,new_calls=0,total_entries_tried=25)
 if (R/'EYE1129.json').exists():
  replay=read(R/'EYE_REPLAY1129.json');new=read(R/'EYE1129.json');rt=tally(replay);nt=tally(new);assert replay['calls']==10000 and sum(v['empty'] for v in rt.values())==10000
  assert sum(v['calls'] for v in nt.values())==new['calls'];tried=min(r['real']['calls'] for r in new['per_member']) if len(new['per_member'])==40 else 0
  out.update(Eye_reads=1,replay_calls=replay['calls'],new_calls=new['calls'],replay=rt,new=nt,total_entries_tried=25+tried,new_entries=tried,remaining_entries=5520-25-tried,new_status=new['status'],new_unrun=new['unrun'],all40_members=len(new['per_member'])==40)
  if new['status']=='COMPLETE':assert new['calls']==f['real_entries']*400
  assert all(r['real']['complete']<=r['decoy']['complete'] for r in new['per_member']) or (R/'ALERT1129.json').exists(),'Survivors require exact lead review'
 write(R/'RECOUNT1129.json',out);clock('stage5_recount_complete',entries=out['total_entries_tried'],new_calls=out['new_calls']);return out

def fold_pending():
 subprocess.run(['git','-c','pack.threads=1','fetch','origin','main'],check=True);raw=(ROOT/'notes/IDEAS.md').read_bytes();rows=[];deferred=[]
 for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  rel=str(p.relative_to(ROOT));step=int(re.search(r'step(\d+)',p.name)[1])
  if step==1128:deferred.append(dict(path=rel,reason='Explicit running1128deferred; unread'));continue
  log=subprocess.check_output(['git','log','origin/main','--format=%H %s','--grep='+str(step)],text=True);closes=[s for s in log.splitlines() if re.search('final.*(close|deliver|report|audit|verification)|closeout|handoff|closing',s,re.I)]
  if not closes:deferred.append(dict(path=rel,reason='No final close on origin/main; unread'));continue
  blob=subprocess.check_output(['git','show','origin/main:'+rel]);q=G/'ledger_fold_closing'/p.name;q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(blob)
  if blob not in raw:raw+=b'\n\n'+blob
  rows.append(dict(path=rel,pin=pin(q),close=closes[0]));p.unlink()
 (ROOT/'notes/IDEAS.md').write_bytes(raw);write(R/'LEDGER_FOLD_CLOSING1129.json',dict(rows=rows,deferred=deferred));return [r['path'] for r in rows]

def report(x):
 d=read(R/'DIAGNOSTIC_PROFILE1129.json');rep=read(R/'REPAIR_PROFILE1129.json');g=read(R/'GATE1129.json');p=read(R/'PRICE1129.json');lit=read(R/'LITERAL_REPLAY1129.json');pins=read(R/'PINS1129.json');res=read(R/'RESERVATIONS1129.json');readable=x.get('new',{}).get('real',{}).get('readable',0)+x.get('new',{}).get('decoy',{}).get('readable',0)
 text=f'''# CRIBBATCH2 — step1129

No readable Eye text appeared. The repaired batch runner passed every control,
the corrected distinct-call replay and a fresh crib-conditioned owner gate.
The entire frozen remaining151-character menu was priced and run after FREEZE1129
was pushed. This is a finite opening-guess screen, not a member exclusion.

Start **2026-11-06T14:34:24Z**, hard12,600measured-awake seconds on the nonsleeping
Mac; one native worker and one numerical thread, no subagents. Every stage has
UTC receipts and a pushed checkpoint. All writes, compiler temporaries, caches
and bulk are task-local under ignored generated/cb1129 (explicit ignore added
at Stage2; no bulk was staged). No game, login, private fixture, scratch search,
historical Eye answer, protected1066 alias, scientific fs1124/dr1128/m93_1126,
long-job copy, m69queuegenerated, other-process intervention, persistent settings
or power/event-log access. AGENTS.md was not extended.

Stage0 asserts the fail-closed filename allowlist before batch content access
and per blob, covering1004and1006–1129with excluded/missing namespaces disclosed.
It records {res['audit']['observations']} administrative observations and reserves
{len(res['reserved_ids'])} fresh candidate IDs before source content. Freshness is
conditional on accessible allowed administrative descriptors; inaccessible and
excluded reservations are not claimed audited. Packet92163ee3 under933/959,
40KTIER1110members,1122receipts,1089lane2menus/decoys/projection,1119joined prose,
1084strict nulls,SELECTOR1076,A27v3,SOUNDNESS1127and1127source are pinned.
Final1124and1126handoffs were folded from origin/main;1128remains deferred.

## Diagnosis and repair

DIAGNOSIS1129 preceded runner changes. The isolated old call
`pilot_r18_wrong2_c6_u253` capped at {d['baseline']['result']['seconds']:.6f}s /
{d['baseline']['result']['nodes']}nodes, versus historical1122EMPTY at
2,439nodes /6.602019s search /6.680135s subprocess wall. The old256-node clock
cadence caused a1.930874s isolated overshoot (historically2.531573s).
About81%of instrumented constraint time was perfect matching; undo was negligible.
The old isolated cost was {1000*d['baseline']['result']['seconds']/d['baseline']['result']['nodes']:.3f}ms/node.

SOUNDNESS1129 was written before two speed levers:fixed-array exact matching
with the same alternating-cycle support rule, and allocation-free local bit
iteration plus immutable precomputed gate inputs. No language pruning, branch
order change or state crossing cribs. The repaired isolated call is EMPTY at
{rep['rows'][0]['nodes']}nodes /{rep['rows'][0]['seconds']:.6f}s /
{1000*rep['rows'][0]['seconds']/rep['rows'][0]['nodes']:.3f}ms/node.
Search timing starts after supplied constraints, matching1122; setup, packet
loading and I/O enter pricing. Checks occur at every DFS entry and within
propagation/matching. Six cap probes overshoot by at most
{rep['max_cap_overshoot']:.9f}s; all emitted run timings independently pass<=0.1s.
The outer timeout can terminate only this controller's own child at total budget.
CLARIFICATIONS1129 notes that standard stable_sort may retain a small workspace;
the allocation reduction concerns domain storage and recursive bit iteration.

Fresh controls pass36/36conditioned/unconditioned/wrong-crib exhaustive sets on
12reduced packets,36/36shuffled repeats,4/4supplied-key plants at1129100000–3,
and4/4independently exhaustive faults including wrong cribs.
REPLAY_CONTRACT1129 precedes replay:completion seal replaces initial pilot,
asserting2,005distinct calls,zero repeated materializations. All2,005match in
canonical verdict/key set:992at151,663at52,350at18;zeroSPEED_GAPs,zero failures,
zero10xreruns. A cap versus completion would rerun alone at10x; only a completed
key-set disagreement is FAILED_CONTROL. A151speed gap would stop Eye access.

## Price and fresh gate

The final end-to-end benchmark covers81,920true,81,920wrong and81,920nullcalls,
including serialization, launch, circuit setup, packet loading, I/O, output parsing
and hashing. Largest mean={p['measured_max_mean']:.9f}s/call; with1.5margin,
price={p['per_call_seconds']:.9f}s/call. Historical1122gate subprocess mean=
{p['old1122_gate_wall_per_call']:.9f}s/call. Forecast for2,198,000new plus10,000replay
calls is{p['full_forecast_seconds']:.3f}s /{p['full_forecast_seconds']/60:.3f}minutes,
inside85minutes. All5,495remaining real entries and their paired decoys fit;
REQUEST_DRAFT_1129_READY records no remainder, and was not submitted externally.
A pre-watchdog benchmark was superseded by the final complete adapter benchmark;
compact earlier receipts remain in Git, while the timing-output paths were reused.
The final manifest binds the current final benchmark bytes only.

The inherited title-only prose filter admitted PG213, whose content is verse
([Gutenberg genre](https://www.gutenberg.org/ebooks/213)). Before any gate search
or answer-file access, all initial sealed plants/nulls were withdrawn and preserved
in place; their original seals and source pins are retained as INITIAL_* receipts.
SOURCE_AMENDMENT1129 records this source-only correction, with no outcome tuning.
A new pushed pre-generation freeze selected fresh prose-qualified reserved books
1059/1441/2373/3031, verified against public genre metadata. The exact1119fragment
builder and requested unused seeds1129400000–3 /1129450000–3 were retained;
corrected plants live separately under gate_prose. Joins2/5/9/20/24/28/32/36/49,
first49mask and36forks are disclosed. These are joined natural fragments, not
one continuous passage. Search and selector receive no answer paths; this is
procedural separation in one executor, not OS isolation.

All320fresh gate outputs and fixed-selector choices were sealed and pushed before
answer access. Gate **{g['status']}**, {g['successes']}/4successes; correct counts=
{[r['correct'] for r in g['plants']]}of1027; exact texts=
{sum(r['exact'] for r in g['plants'])}/4. Every selected text exactly reencrypts;
residuals are certified under legal frozen-model keys. Allfour strict nulls are
readable-free with every one of40members decisive. This is the explicitly weaker
crib-conditioned gate; the owner98%plusprovenequivalence rule is unchanged.

## Eye screen and limits

FREEZE1129 binds runner, levers,151rung, exact entry lists/order,1089decoys,
60srealEye/10sdecoy/null/10million-node caps, strict nulls and verdict rules.
Only after its push and gate pass was the frozen original packet read once and
hashed from that same byte buffer. The four1122300000–3nulls independently replay
exactly to1122. First10,000historical calls reproduce10,000EMPTY,zero caps/keys.

New calls: **{x.get('new_calls',0):,}**. Real=
{x.get('new',{}).get('real',{}).get('calls',0):,}; decoy=
{x.get('new',{}).get('decoy',{}).get('calls',0):,}; null=
{x.get('new',{}).get('nulls',{}).get('calls',0):,}. All are EMPTY; zero legal
witnesses, complete keys, caps or readable candidates. The per-member tables in
EYE1129 give all40members and separate real,decoy,null totals and null menu kind.
Every member has5,495real /5,495decoy /43,960null calls. No real entry survives
more often than decoys. **{x['total_entries_tried']:,}/5,520real entries are now
tried**, including the earlier25; no menu remains untried under this freeze.
Empty guessed entries exclude only their member/crib pairs, never the members.
No cipher SIGNAL or general recovery claim follows. Caps would remain UNKNOWN.

Stage5 independent literal card replay checks {lit['representatives']:,} emitted
key references /{lit['characters']:,}characters across {lit['calls']:,}outputs,
including repeated synthetic timing jobs. Exact integer key multiplicities,
all fresh source/key/shuffle/null seeds and entry/count totals pass. The seed
verifier compares canonical JSON certificates because saved tuple-valued runs
become JSON arrays; ciphertexts already matched before that format correction.
SEED_REPLAY_COMPARISON_FIX1129 records allfour exact matches. The final
manifest binds ignored bulk, binaries, scripts, dependencies and regeneration
commands. Inherited1127pins and the owner rule are unchanged. Ledger/map tests,
whitespace and staged artifact budget are checked before the final push.

NEXT: Develop a52-character crib batch search that passes fresh hidden-member
recovery and strict-null controls before pricing its frozen menu.
'''
 (ROOT/'notes/CRIBBATCH2_20261106.md').write_text(text)
 ledger=ROOT/'notes/IDEAS.md';s=ledger.read_text();a=s.index('## November 6, 2026 — CRIBBATCH2 step 1129');b=s.index('\n\n',s.index('\n\n',a)+2)
 summary='## November 6, 2026 — CRIBBATCH2 step 1129\n\nWe repaired the batch puzzle search and all two thousand and five earlier synthetic results agreed. Fresh artificial puzzles passed the supplied-opening recovery gate, with every character recovered and no readable output from the comparison nulls. The full remaining menu of five thousand four hundred and ninety-five opening guesses fit the measured budget and was tested across forty puzzle decks. Every real guess, decoy guess and matched random comparison finished empty, so no readable Eye text appeared and all five thousand five hundred and twenty guesses have now been tried. The next task is to qualify a search that needs a shorter opening, since empty long guesses do not rule out the deck models.'
 s=s[:a]+summary+s[b:]
 s+='''\n\n<!-- BEGIN_STEP1129 -->
| Tier | ID | Hypothesis / expected observation / test | Result and numerical scope |
|---|---|---|---|
|1|1129-REPAIR|Matching allocations and timer cadence cause the short-crib cap; repair without changing legal key sets.|NOTHING for a contradiction: formerly capped call EMPTY in4.293s/2439nodes;<=0.000031s cap-probe overshoot;36exhaustive+36shuffle+4plants+4faults PASS. [Report](CRIBBATCH2_20261106.md).|
|1|1129-REPLAY|Correct cap-aware seal replay agrees on all required completed1122calls.|PASS2005/2005;151/52/18=992/663/350;0duplicates,0SPEED_GAPs,0failures.|
|1|1129-PRICE|End-to-end batch cost admits the complete remaining151menu within85minutes.|PRICED:245760synthetic calls;1.442ms/call with1.5margin;53.064minute forecast;5495real+5495decoy,5parents,40members plus10000replay.|
|1|1129-GATE|Fresh supplied-opening98%pluscertified-equivalence gate with hidden member among40rejects null readability.|PASS4/4exact1027characters;4/4strictnulls readable-free;320decisive calls. Initial verse-source set withdrawn before search; corrected source freeze and original artifacts preserved.|
|1|1129-EYE|Remaining1089opening guesses yield legal readable keys more often than matched decoys.|NOTHING:10000replayEMPTY;219800real+219800decoy+1758400nullnew calls allEMPTY;0keys/0caps/0readable.5520/5520entriestried;membersnotexcluded.|
|1|1129-VERIFY|Literal card replay and independent recount preserve every key, seed and owner rule.|PASS; exact counts, physical reencryption and source/nullseed replay; compact receipts and manifest.|
<!-- END_STEP1129 -->
'''
 ledger.write_text(s)

def manifest():
 rows=[pin(p) for p in sorted(G.rglob('*')) if p.is_file() and not any(k in p.parts for k in ['cache','tmp']) and p.name!='generated_manifest.json'];p=G/'generated_manifest.json';write(p,dict(files=rows));write(R/'GENERATED_MANIFEST1129.json',dict(index=pin(p),files=len(rows),bytes=sum(r['bytes'] for r in rows),excluded=['cache/','tmp/','generated_manifest.json self-reference'],scripts=[pin(p) for p in sorted((ROOT/'scripts').glob('cb1129_*')) if p.is_file()],binary=pin(G/'batch'),dependencies=dict(python=sys.version,clang=subprocess.check_output(['clang++','--version'],text=True).splitlines()[0]),seeds=dict(reduced=list(range(1129110000,1129110012)),shuffle=list(range(1129120000,1129120012)),supplied=list(range(1129100000,1129100004)),gate=list(range(1129400000,1129400004)),gate_nulls=list(range(1129450000,1129450004)),Eye_nulls=list(range(1122300000,1122300004))),regeneration=['python -B scripts/cb1129_stage0.py','python -B scripts/cb1129_diagnose.py','python -B scripts/cb1129_controls.py','python -B scripts/cb1129_replay.py','python -B scripts/cb1129_price.py','python -B scripts/cb1129_gate.py freeze','python -B scripts/cb1129_gate.py inputs','python -B scripts/cb1129_gate.py calls','python -B scripts/cb1129_gate.py select','python -B scripts/cb1129_gate.py grade','python -B scripts/cb1129_eye.py freeze','python -B scripts/cb1129_eye.py run','python -B scripts/cb1129_close.py'],commands_are_documentation_not_authorization=True,python_executable='/Users/vycdev/eyeloop/venv/bin/python',regeneration_scope='Reuse frozen reservations, final source IDs and pinned sources. Timings and external catalogue snapshots are not byte-deterministic. Never overwrite a prior run directory; copy code/receipts into a new authorized task namespace. Eye one-read guard forbids repeating actual-input commands here.',source_amendment=pin(R/'SOURCE_AMENDMENT1129.json')))

def main():
 clock('stage5_before')
 if '--resume-after-literal' in sys.argv:
  lit=read(R/'LITERAL_REPLAY1129.json');assert lit['status']=='PASS' and lit['Eye_adapter_and_raw_counts_verified']
  for row in lit['runs']:
   for k in ['input','output']:assert sha(ROOT/row[k]['path'])==row[k]['sha256']
  clock('stage5_literal_seal_reverified',calls=lit['calls'],representatives=lit['representatives'])
 else:literal_all()
 seed_replay();x=recount();folded=fold_pending();report(x)
 f=read(R/'FREEZE1129.json')
 for k in ['runner','adapter','controller','binary','entries','models','gate','price','null_rule','selector','scorer','levers','decoy_law']:assert sha(ROOT/f[k]['path'])==f[k]['sha256'],k
 for row in f['runtime']:assert sha(ROOT/row['path'])==row['sha256']
 gf=read(R/'GATE_FREEZE1129.json');assert all(sha(ROOT/row['path'])==row['sha256'] for row in gf['runtime'])
 p=read(R/'PINS1129.json');assert all(sha(ROOT/f['path'])==f['sha256'] for f in p['files']);assert hashlib.sha256((ROOT/'AGENTS.md').read_text().split('# Superseded:')[0].encode()).hexdigest()==p['owner_gate_sha256']
 subprocess.run([sys.executable,'-B','scripts/build_research_map.py'],check=True);subprocess.run(['node','tests/test_research_map.cjs'],check=True);manifest();write(R/'FINAL_VALIDATION1129.json',dict(status='PASS',frozen_runtime_pins_unchanged=True,intermediate_bulk_preservation_lapse='First benchmark timing streams reused; final byte pins verified; seeCLARIFICATIONS1129.',historical_pins_unchanged=True,owner_rule_unchanged=True,research_map_tests=11,literal=pin(R/'LITERAL_REPLAY1129.json'),seed=pin(R/'SEED_REPLAY1129.json'),recount=pin(R/'RECOUNT1129.json'),manifest=pin(R/'GENERATED_MANIFEST1129.json'),helpers_remaining=0,Eye_raw_reads=1));clock('stage5_complete');checkpoint('stage5 literal replay seeds recount manifest report ledger and map',extra=['notes/IDEAS.md','research-map.html',*folded])
if __name__=='__main__':main()
