"""Saved-output-only independent grades, compact receipts and lane3 handoff."""
from a30q954_common import *
import ast
import itertools,math
M=ROOT/'results/m62_a30_20261103';MG=M/'generated'
ORDER=['H3','H2','B3','T1','B2'];IDS=['K1','K2','R1','R2','D1','D2','D4']
ROUTES=list(itertools.permutations(range(6)))
ROUTE_ID={r:i for i,r in enumerate(ROUTES)}
def count_route(A,r):
 d=sum(a>b for a,b in zip(r,r[1:]));return math.comb(A+5-d,6)if A>d else 0
def independent_coverage(base,grade=False):
 """Stars-and-bars coverage and streamed seals; no engine or decoder import."""
 manifest=read(base/'MANIFEST.json');seal=read(base/'ALL_OUTPUTS_SEALED.json');assert sha(base/'MANIFEST.json')==seal['manifest_sha256']
 assert manifest['domain']==manifest['A']==30 and manifest['fixed']==[-1]*6
 rows=[]
 for row in manifest['rows']:
  s=next(x for x in seal['outputs']if x['case']==row['case']);ip=base/row['input'];assert sha(ip)==row['input_sha256']==s['input_sha256'];inp=read(ip)
  labels=inp['labels'];labelset=set(map(tuple,labels));assert len(labels)==len(labelset)
  assert all(0<=r<720 and 1<=m<83 and 0<=o<83 for r,m,o in labels)
  expected=sum(count_route(30,ROUTES[r])for r,m,o in labels)
  op=base/s['output'];assert sha(op)==s['output_sha256'];out=read(op);assert expected==row['total_words']==out['tested_words']and out['complete']
  hh=hashlib.sha256();hh.update(b'[');tested=0;hits=0;chunks=0
  for lo in range(0,expected,manifest['chunk_words']):
   cp=base/'chunks'/row['case']/f'{lo:016d}.json';assert sha(cp)==read(cp.with_suffix('.seal.json'))['sha256'];c=read(cp)
   assert c['lo']==lo and c['hi']==min(expected,lo+manifest['chunk_words'])and not c['incomplete']and c['rule']==manifest['rule']and c['input_sha256']==row['input_sha256']
   assert c['fixed']==[-1]*6 and c['domain']==30 and not c['result']['stats']['capped']and c['result']['stats']['tested']==c['hi']-lo
   if chunks:hh.update(b',')
   hh.update(json.dumps(c,sort_keys=True,separators=(',',':'),allow_nan=False).encode());chunks+=1;tested+=c['hi']-lo
   hs=c['result']['hits'];assert out['hits'][hits:hits+len(hs)]==hs;hits+=len(hs)
  hh.update(b']');assert hh.hexdigest()==out['chunk_hash']and tested==expected and chunks==out['chunks']and hits==len(out['hits'])==out['accepted_count']
  keys=set();texts={}
  for h in out['hits']:
   k=h['key'];assert k['A']==30 and len(k['w'])==6 and all(0<=x<30 for x in k['w'])
   route=tuple(sorted(range(6),key=lambda j:(k['w'][j],j)));assert(ROUTE_ID[route],k['mul'],k['off'])in labelset
   key=(tuple(k['w']),k['mul'],k['off']);assert key not in keys;keys.add(key)
   textid=hashlib.sha256(json.dumps(h['plaintext'],separators=(',',':')).encode()).hexdigest();texts[textid]=h['plaintext']
  result=dict(case=row['case'],kind=row['kind'],accepted_keys=len(keys),distinct_texts=len(texts),tested_words=expected,minimum_correct=None)
  if grade:
   ap=base/row['answer'];assert sha(ap)==row['answer_sha256'];answer=read(ap);assert answer['kind']==row['kind']
   if row['kind']=='PLANT':
    assert any(h['key']==answer['key']and h['plaintext']==answer['plaintext']for h in out['hits'])
    truth=sum(answer['plaintext'],[]);correct=[sum(a==b for a,b in zip(truth,sum(pt,[])))for pt in texts.values()];result['minimum_correct']=min(correct);result['pass_record']=min(correct)>=1007
   else:result['pass_record']=not hits
  rows.append(result)
 return rows
def verify_seal(kind):
 seal=read(M/f'{kind}_OUTPUT_SEAL.json');fr=read(M/f'{kind}_FREEZE.json');rows=[]
 for x in seal['rows']:assert sha(MG/'outputs'/f'{x["label"]}.json')==x['sha256']
 for m in fr['models']:
  cases=[]
  for i in range(len(fr['books'])):
   label=f'{kind}_{m}_{i}';out=read(MG/'outputs'/f'{label}.json');null=read(MG/'outputs'/f'{label}_NULL.json');truth=read(MG/'answers'/f'{label}.json');expected=sum(truth['source']['plaintext'],[])
   for o in[out,null]:
    assert o['status']=='EXHAUSTIVE'and o['domain']==o['keys_tested']==30**2*83 and not o['cap']
    assert o['legal']==len(o['candidates'])
    assert all(sum(h.values())==74700 for h in o['body_depth_histograms'])
   assert any(c['key']==truth['key']and c['plaintext']==truth['source']['plaintext']for c in out['candidates'])
   texts={json.dumps(c['plaintext']):sum(c['plaintext'],[])for c in out['candidates']};correct=[sum(a==b for a,b in zip(expected,t))for t in texts.values()]
   ok=(len(out['candidates'])<=4 and len(texts)==1)if kind=='PILOT'else(min(correct)>=1007 and(len(texts)>1 or min(correct)==1027))
   cases.append(dict(qualifies=ok,null_legal=null['legal'],legal=out['legal'],texts=len(texts),minimum_correct=min(correct)))
  label=(('A30_TIGHT'if sum(c['qualifies']for c in cases)==2 and all(c['null_legal']==0 for c in cases)else'A30_LOOSE')if kind=='PILOT'else('GATE_PASSES'if sum(c['qualifies']for c in cases)>=3 and all(c['null_legal']==0 for c in cases)else'GATE_FAILS'))
  saved=next(x for x in read(M/f'{kind}_RESULTS.json')['rows']if x['model']==m);assert label==saved['label']and sum(c['qualifies']for c in cases)==saved['plant_passes'];rows.append(dict(model=m,label=label,cases=cases))
 return rows
def recount():
 clock('stage3_recount_before');t=time.monotonic();pins=read(R/'PINS.json')
 for f,h in pins['files'].items():assert sha(ROOT/f)==h,('HISTORICAL_PIN',f)
 for f,h in read(R/'PUBLISHED_SOURCE_PINS.json')['files'].items():assert sha(ROOT/f)==h,('PUBLISHED_NOTE_PIN',f)
 for kind in ['PORTS','PILOT_FREEZE','GATE_FREEZE','EYE_FREEZE']:
  fr=read(M/f'{kind}.json')
  for f,h in {**fr.get('files',{}),**fr.get('runtime_files',{})}.items():assert sha(ROOT/f)==h,('M62_FROZEN_RUNTIME',f)
 assert sha(M/'GATE_OUTPUT_SEAL.json')==read(M/'EYE_FREEZE.json')['gate_seal_sha256']
 shorts=[]
 for A in[2,3,30]:assert sum(count_route(A,r)for r in ROUTES)==A**6
 # Explicit reduced brute enumeration checks the independent closed-form counts.
 for A in[2,3]:
  counts=[0]*720
  for w in itertools.product(range(A),repeat=6):counts[ROUTE_ID[tuple(sorted(range(6),key=lambda j:(w[j],j)))]]+=1
  assert counts==[count_route(A,r)for r in ROUTES]
 for rule in ORDER:
  if not(R/f'GATE_{rule}.json').exists():continue
  gate=read(R/f'GATE_{rule}.json')['result'];cert=read(R/f'GATE_RECOUNT_{rule}.json')if(R/f'GATE_RECOUNT_{rule}.json').exists()else gate
  for name in[f'OFFLINE_FREEZE_{rule}',f'EYE_FREEZE_{rule}',f'SLOT_FREEZE_{rule}']:
   p=R/f'{name}.json'
   if p.exists():
    fr=read(p)
    for f,h in {**fr.get('files',{}),**fr.get('runtime_files',{})}.items():assert sha(ROOT/f)==h,('STEP954_FROZEN_PIN',f)
  actual=independent_coverage(G/f'gate_{rule}',True)
  for a,b in zip(actual,cert['grades']):
   for f in ['case','kind','accepted_keys','distinct_texts','tested_words','minimum_correct','pass_record']:assert a[f]==b[f],('GATE_RECOUNT',rule,f)
  for f in ['grades','manifest_sha256','seal_sha256','gate_pass','plant_passes','null_passes']:assert gate[f]==cert[f]
  expected=sum(g['kind']=='PLANT'and g['minimum_correct']is not None and g['minimum_correct']>=1007 and g['all_keys_reencrypt']and g['equivalence_certified']for g in cert['grades'])>=3 and all(g['accepted_keys']==0 for g in cert['grades']if g['kind']!='PLANT')
  assert expected==cert['gate_pass'];row=dict(rule=rule,label=cert['label'],plant_passes=cert['plant_passes'],null_passes=cert['null_passes'],grades_equal_independent_collector=True)
  if(R/f'EYE_{rule}.json').exists():
   eye=read(R/f'EYE_{rule}.json')['result'];audit=read(R/f'EYE_RECOUNT_{rule}.json');assert audit['label']=='PASS'and audit['parent_accepted']==eye['accepted_keys']and audit['null_accepted']==eye['null_counts'];assert eye['source_sha256']==pins['framed_packet_sha256'];row.update(eye=eye['label'],null_counts=eye['null_counts'],accepted_keys=eye['accepted_keys'],coverage_recount_sha256=sha(R/f'EYE_RECOUNT_{rule}.json'))
   base=G/f'eye_{rule}';nn=independent_coverage(base/'null_search');pp=independent_coverage(base/'parent_search');assert[a['accepted_keys']for a in nn]==eye['null_counts']and pp[0]['accepted_keys']==eye['accepted_keys']
   assert read(base/'parent_search/MANIFEST.json')['null_seal_sha256']==sha(base/'null_search/ALL_OUTPUTS_SEALED.json')
   row['independent_stars_and_bars_and_all_chunk_seals']=True
  shorts.append(row)
 pilots=verify_seal('PILOT');gates=verify_seal('GATE');eyes=[]
 for row in read(M/'EYE_RESULTS.json')['rows']:
  m=row['model'];assert sha(MG/'outputs'/f'EYE_{m}.json')==row['output_sha256'];out=read(MG/'outputs'/f'EYE_{m}.json');assert out['legal']==row['legal']==len(out['candidates'])
  nullseal=read(M/f'EYE_NULL_SEAL_{m}.json');assert nullseal['before_parent']and nullseal['null_counts']==[0]*4
  certs=read(M/f'EYE_NULL_CERTIFICATES_{m}.json');assert certs['all_before_search']and len(certs['rows'])==4
  assert [c['seed']for c in certs['rows']]==read(M/'EYE_FREEZE.json')['parent_null_seeds'][m]
  assert all(c['label']=='NULL_CERTIFIED'and c['protected_spans']==18 for c in certs['rows'])
  for i in range(4):
   np=MG/'outputs'/f'EYE_{m}_NULL{i}.json';assert sha(np)==nullseal['rows'][i]['sha256'];n=read(np);assert n['legal']==row['null_counts'][i]==len(n['candidates'])==0 and n['keys_tested']==74700 and n['status']=='EXHAUSTIVE'and n['cap']==0
  assert out['keys_tested']==74700 and out['status']=='EXHAUSTIVE';depths=[max(map(int,h))for h in out['body_depth_histograms']];assert depths==row['body_max_depths'];eyes.append(dict(model=m,label=row['label'],keys=74700,null_keys=[74700]*4,legal=out['legal'],body_depths=depths))
 write(R/'FINAL_RECOUNT.json',dict(label='PASS',short_rules=shorts,m62_pilots=pilots,m62_gates=gates,m62_eyes=eyes,no_numerical_searches=True,scope='Saved coverage/seals/grades, plus the original independent physical collectors and full reverse native recounts; no new Eye enumeration'))
 for p in list((ROOT/'scripts').glob('a30q954_*.py'))+list((ROOT/'scripts').glob('m62a30954_*.py')):ast.parse(p.read_text())
 manifests=[]
 for root in[R,M]:
  full=root/'generated/MANIFEST954.json'
  entries=[dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p))for p in sorted((root/'generated').rglob('*'))if p.is_file()and p!=full]
  write(full,dict(files=entries,total_bytes=sum(x['bytes']for x in entries)))
  groups={}
  for x in entries:
   rel=Path(x['path']).relative_to(root.relative_to(ROOT)/'generated');key='/'.join(rel.parts[:2]);groups.setdefault(key,[]).append(x)
  compact=[dict(group=k,files=len(v),bytes=sum(x['bytes']for x in v),entry_sha256=hashlib.sha256(json.dumps(v,sort_keys=True).encode()).hexdigest())for k,v in sorted(groups.items())]
  write(root/'GENERATED_MANIFEST.json',dict(groups=compact,files=len(entries),total_bytes=sum(x['bytes']for x in entries),full_ignored_manifest=str(full.relative_to(ROOT)),full_manifest_sha256=sha(full),full_manifest_bytes=full.stat().st_size,owned_bulk_only=True));manifests.append(dict(root=str(root.relative_to(ROOT)),files=len(entries)))
 charge('stage3_saved_output_recount_and_manifest',time.monotonic()-t);clock('stage3_recount_checkpoint',manifests=manifests)
def note():
 clock('stage3_note_before');audit=read(R/'FINAL_RECOUNT.json');pilot={x['model']:x for x in read(M/'PILOT_RESULTS.json')['rows']};gates={x['model']:x for x in read(M/'GATE_RESULTS.json')['rows']};eyes={x['model']:x for x in read(M/'EYE_RESULTS.json')['rows']}
 table=[];cells=[];a27={x['rule']:x for x in read(R/'A27_PUBLISHED_HANDOFF.json')['rows']}
 for rule in['T1','H2','H3','B3','L1','B2']:
  if rule=='L1':g=read(ROOT/'results/joint_labelprop_20261102/STAGE_G/L1_COLLECTOR.json');e=read(ROOT/'results/joint_labelprop_20261102/STAGE_G/L1_EYE_RESULT.json');source='948'
  elif(R/f'GATE_{rule}.json').exists():g=read(R/f'GATE_{rule}.json')['result'];e=read(R/f'EYE_{rule}.json')['result']if(R/f'EYE_{rule}.json').exists()else dict(label='INCOMPLETE');source='954'
  else:g=dict(label='REQUESTED'if(R/'REQUEST954.json').exists()and read(R/'REQUEST954.json').get('rule')==rule else'INCOMPLETE',plant_passes=0);e=dict(label='INCOMPLETE');source='954queue'
  cells.append(dict(alphabet='A30',rule=rule,gate=g['label'],plants=g['plant_passes'],eye=e['label'],source=source,body_depths=None,body_depth_reason='UNAVAILABLE_FROM_FROZEN_942_COUNTERS: cumulative partial decoder calls combine bodies and unresolved keyword bindings'))
  cells.append(dict(alphabet='A27',rule=rule,**{k:v for k,v in a27[rule].items()if k!='rule'},body_depths=None,body_depth_reason='UNAVAILABLE_FROM_FROZEN_COUNTERS; published aggregate counts combine bodies and partial assignments'))
  if source=='954'and(R/f'GATE_{rule}.json').exists():
   z=read(R/f'GATE_{rule}.json');ee=read(R/f'EYE_{rule}.json')if(R/f'EYE_{rule}.json').exists()else None
   actual=read(R/f'SLOT_DELIVERY_{rule}.json')['slot_wall_seconds']if(R/f'SLOT_DELIVERY_{rule}.json').exists()else z['wall_seconds']
   table.append(f"|{rule}|{g['label']} ({g['plant_passes']}/4)|{e['label']}|{actual:.1f} / {z['forecast942_hours']*3600:.1f}|"+(f"{ee['wall_seconds']:.1f} / {ee['forecast942_hours']*3600:.1f}"if ee else'—')+'|')
 write(R/'TWELVE_SHORT_RULE_CELLS.json',dict(rows=cells,body_order=['east1','west1','east2','west2','east3','west3','east4','west4','east5']))
 now=datetime.datetime.now(datetime.timezone.utc);awake=(now-START).total_seconds()/60
 lines=['# A30 short-rule queue and Marathon62 ports — step954\n','**No readable Eye text appeared.** Start '+START.isoformat()+'. Lane3. The original3.5hour awake limit and140machine-minute budget apply across the restart.\n',
 '|Rule|Gate|Eye|Gate seconds actual /942 forecast|Eye seconds actual /942 forecast|','|---|---|---|---:|---:|']+table
 lines+=['\nSlot gate times above include launcher wall time; the original collector charge is also retained in each GATE receipt. Snapshot, launch, copying, verification and numerical worker time are all charged in MACHINE.jsonl.\n',
 'Every completed short-rule gate retains its original942model, configuration, books, seeds, null laws, full nominal domain, integer pruning, seals and independent collector. All six51-file packages (306pins) and949ENGINE_SOUND note were authenticated. Offline freezes changed generated paths and delivery only; raw and normalized public-book hashes passed. Each offline and earned Eye freeze was committed and pushed before use. Frozen seeds were retained exactly; new experiments use954xxxxxx.\n',
 'All accepted short-rule gate keys were independently physically decoded and re-encrypted. Every actual Eye call has its original exhaustive chunk audit, independent domain arithmetic and null-first release seal. No partial or capped result earns a pass. Zero keys applies to these finite rules, alphabet, initial deck and framing; it is not a cipher-family exclusion.\n',
 '|Alphabet|Short rule|Gate|Eye|Source step|Aggregate maximum|','|---|---|---|---|---|---|']
 for cell in cells:lines.append('|'+cell['alphabet']+'|'+cell['rule']+'|'+cell['gate']+'|'+cell['eye']+'|'+cell['source']+'|'+(str(cell['aggregate_max'])if cell.get('aggregate_max')is not None else'—')+'|')
 lines+=['\nAll twelve short-rule cells are shown above. A27 cells are carried from the published947/952 notes, not searched or regraded here.952 completed L1 and deferred H2,T1,H3,B2 for its measured machine budget. No952run path was opened or hashed. All short-rule per-body depths remain unavailable from their frozen counters.\n','|M62 machine|A30 pilot|Gate|Eye|Eye per-body maximum legal prefixes|','|---|---|---|---|---|']
 for m in IDS:lines.append('|'+m+'|'+pilot[m]['label']+'|'+gates.get(m,{}).get('label','NOT_RUN')+'|'+eyes.get(m,{}).get('label','NOT_AUTHORIZED')+'|'+str(eyes.get(m,{}).get('body_max_depths','—'))+'|')
 lines+=['\nAll seven ports pay 30² × 83 = 74,700 nominal keys (16.19 bits). Keyword alphabets and label residue sorting use 30 letters. K2 increments are reduced modulo 83. The K/R machines retain their increment equations. The D machines replace the original A27 bank at sites 3a with floor(83a/30), using the specified 936/939 A30 bank convention; their named deck routes and actions are preserved on that expanded bank. This bank replacement was explicit in PORTS.json before any test. No route or move requires exactly 27 letter types. Direct Python decks/encoding and reverse native key reconstruction/face positions agree. Full-domain independent recounts check every production call and all nine per-body depth histograms. Body order is east1, west1, east2, west2, east3, west3, east4, west4, east5.\n',
 'K1,K2,R1,R2each returned30legal keys and30distinct texts in BOTH pilots (minimum1018/1027correct), with zero null keys. This fails the explicitly stronger tightness rule; those four stop without gates or Eye access. D1,D2,D4each had one exact pilot text and passed4/4fresh gate texts exactly; their twelve gate nulls and twelve Eye-parent nulls were empty. D4has two equivalent keys in its fourth gate case, both exact text. All three single Eye runs are empty. No legality-only text was promoted to Tier2 because none was admitted.\n',
 'The supplied A27 context understated K/R legal-key multiplicity: the historical gate receipt has27–81legal keys per plant, not1–2. CONTEXT_CORRECTION.md records the exact counts without regrading the historical gates. M62 body depths are independent maxima over all74,700keys; a single key need not attain every maximum. No depth cutoff or readability claim is inferred.\n',
 'Pilot books are PG13140and10492; gate books10480,13164,11295,13173. Raw and normalized hashes, source windows and public URLs are retained. None is an Hbook10927/13850/13919/11296. Synthetic masks protect the detector spans plus18planted copy pairs and their borders, with unchanged904/759native code. Actual Eye nulls use the unchanged938/943detector-only law and seeds954900000+4j+i; all four certify and exhaust empty before their parent search. No Finnish language scorer or selected-text reranking was introduced.\n',
 'All pilot outputs were sealed before any pilot answer grading; all24Dgate outputs were sealed before gate grading. Inputs and answer directories are procedurally separated in the same executor, not an OS-enforced blind enclave. The solver reads input packets only. Equivalence certificates and all legal keys/texts stay in owned generated output; compact receipts and manifests are committed.\n',
 'The loop restart left H3sealed and independently passed. An unsealed M62D1control recount was charged a conservative full120second allowance; unchanged setup controls were repeated and passed. No Eye had begun at restart. The shell lacked the advertised python alias, so the venv interpreter was used explicitly. An exact own-helper process lookup was denied by sysmon and returned no process information; no process was changed.\n',
 'The twelve short-rule cells are also in TWELVE_SHORT_RULE_CELLS.json. Historical947supplies B3/A27;952supplies L1/A27 and four explicit deferrals;948supplies L1/A30. Exact per-body short-rule prefixes cannot be recovered from frozen942counters: partial decoder calls combine bodies and unbound keyword contexts. This requested diagnostic is blocked by the unchanged-engine rule. The new M62counters do supply exact per-body prefixes for every nominal key.\n',
 f'At report generation: {used()/60:.3f} conservatively charged machine minutes and {awake:.3f} awake minutes; final totals and slot status are in CLOSE.json. Two numerical workers maximum; Stage 2 used one worker, interleaved only after a Stage 1 pool had sealed/closed and at most its single collector remained. All helper sessions finish or are handed to the authorized slot. All writes, temporary files, caches and bulk stay in owned repository paths. Shared IDEAS, README, AGENTS, map and other pending files are untouched. No private fixture, historical Eye answer, game/save/login, installation, external research post/contact, other-process intervention or system/power/event-log change occurred.\n',
 'Reproduction: use the venv Python with -B. a30q954_run.py pins; offline --rule RULE; gate --rule RULE; freeze_eye --rule RULE; eye --rule RULE. NEVER rerun an Eye command: audit its sealed outputs instead. M62ports/setup/pilot/gate are in m62a30954_run.py; freeze_eye/eye are also one-shot and must not be replayed. Synthetic reproduction requires a new owned output directory before any freeze. Builds use clang++ -O3 -std=c++17 -dynamiclib; Python dependencies are NumPy and the installed standard library. Exact seeds and source hashes are in the freezes.\n',
 'Receipts: [short-rule recount](../results/a30_queue_954_20261103/FINAL_RECOUNT.json), [twelve cells](../results/a30_queue_954_20261103/TWELVE_SHORT_RULE_CELLS.json), [M62 pilots](../results/m62_a30_20261103/PILOT_RESULTS.json), [M62 gates](../results/m62_a30_20261103/GATE_RESULTS.json), [M62 Eye/depth results](../results/m62_a30_20261103/EYE_RESULTS.json), [historical count correction](../results/m62_a30_20261103/CONTEXT_CORRECTION.md), and [queue](../results/a30_queue_954_20261103/QUEUE954.md).\n',
 'NEXT: Run the frozen H2 A27 gate from the published 952 handoff, then validate its runner before one conditional Eye attempt. This is a proposed next task; it was not started here.\n']
 (ROOT/'notes/A30_QUEUE_M62A30_20261103.md').write_text('\n'.join(lines))
 pending=['# Step954 Tier1 rows\n','The A30 short-rule queue was completed using the unchanged offline step 942 packages, exact planted recovery and certified null-first single Eye runs. Seven M62 A30 ports were tested: four failed tightness and stopped, while D1, D2 and D4 passed exact gates and returned no legal or readable Eye text.\n','|Idea|Expected observation / test|Result|Numerical receipt|','|---|---|---|---|']
 for row in audit['short_rules']:pending.append(f"|954 A30 {row['rule']} R2 legality|Frozen gate then one earned Eye run|{'NOTHING'if row.get('eye')=='EYE_EMPTY'else'UNCLEAR'}|{row['plant_passes']}/4plants;{row['null_passes']}/4nulls;{row.get('eye','INCOMPLETE')}|")
 for m in IDS:pending.append(f"|954 M62 {m} A30|2plant/2null tightness then4plant/4null gate|{'NOTHING'if m in eyes else'UNCLEAR'}|{pilot[m]['label']};{gates.get(m,{}).get('label','no gate')};{eyes.get(m,{}).get('label','no Eye authorization')}|")
 pending+=['\nScope: finite keyword models and framing only; no new cipher SIGNAL or family exclusion. Report: [A30 queue and M62 A30](../A30_QUEUE_M62A30_20261103.md).']
 (ROOT/'notes/pending').mkdir(exist_ok=True);(ROOT/'notes/pending/step954_IDEAS_ROWS.md').write_text('\n'.join(pending)+'\n')
 (R/'REPRODUCE.md').write_text('See notes/A30_QUEUE_M62A30_20261103.md and the exact frozen JSON protocols. All runtime directories, book hashes, package pins, seeds, command entry points and generated manifest hashes are retained. Reproduce synthetic tests in a NEW owned output directory; never rerun the one-shot Eye entry points.\n')
 clock('stage3_note_checkpoint')
if __name__=='__main__':
 import sys
 globals()[sys.argv[1]]()
