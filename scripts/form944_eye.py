"""Stage4: published immutable freeze, full Eye-parent nulls, sole Eye run."""
from form944_common import *
from form944_search import search_menu,Counter
from form944_menu import group_menu
import form944_physical as physical
from form944_score import scorer

def freeze():
 clock('stage4_freeze_before');t=time.monotonic();gate=read(R/'GATE.json');menu=read(G/'MENU.json')['alphabets'];eligible=[dict(rule=r,A=A) for r in RULES for A in [27,30] if gate[r][str(A)]['label']=='GATE_PASSES'];p=R/'EYE_RUN944.md';assert not p.exists()
 p.write_text(f'''# Reserved predictions and frozen single Eye form run —944

Reserved predictions written before any Eye crib search: each passing rule/A will exhaust its exact retained natural template union; the working prediction is no admitted key in either the Eye or its four matched decoys. A contrary admitted key must decode all9 bodies, satisfy an individual complete fixed opening assignment, and independently re-encrypt every one of1027 symbols. We will quote every admitted text, even if unreadable. The longer shared-opening hypothesis predicts the named fixed positions and nothing semantic in unspecified positions. These are explicit menu tests, with no held-out-body or fresh structural-significance claim.

Menu SHA{sha(G/'MENU.json')}; group SHA{sha(G/'GROUPS.json')}. A27 {len(menu['27'])} entries; A30 {len(menu['30'])} entries. Rules T1,H2,H3,B3,L1,B2, fixed83-card short-rule engine with A27/A30, body resets and framing933 lengths{L}. Shapes: complete nine-body forms and partial multi-body corpus forms, represented by explicit per-position cribs. Every group search exhausts the intersection superset; admission filters all fixed positions of each individual member. Exact finite union, no score pruning, no key fitted from a relaxed opening.

Eligible cells: {canon(eligible)}. Nonpassing cells label NO_GATE_PASS and have no Eye search.120s/group, one numerical worker; a cap is INCOMPLETE, never zero. Working total forecast{read(R/'TIMING.json')['full_eye_plus_four_decoys_forecast_seconds']:.3f}s;2700s Eye reservation,90machine-minute overall cap and3.5-hour awake cap unchanged. If insufficient remaining reserve, stop and mark INCOMPLETE; no retry or solver/menu change.

Input is the owned byte-identical cached933 array SHA92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f. Stage1 previously read it solely for all36 agreement masks over64 and the shared tree, then proved conditional skeletons. No original raw Eye file is needed here. All9 lengths, opening tree, return masks and public repeated-isomorph facts were exposed; no claimed independent prediction uses them as fresh validation.

Four Eye-parent904-kernel decoys peralphabet, seeds944900000+100*A+i, i0..3; shared across rules with identical class. Preserve every first64 value, exact fork values, each body histogram, detected isomorph blocks/borders and no doubles. Final kernel call uses the original unchanged kernel with an expanded fixed64 mask. Construction certificates precede any search. Every passing rule/A exhausts the full SAME menu on all4 decoys; any key means DECOY_ACCEPTS, no Eye search. No cap means no authorization to infer zero; report INCOMPLETE. No source or seed redraw.

After this protocol and code/menu/gate pins are committed AND pushed to origin/main, exactly one grouped-union Eye run per eligible cell whose4 decoys exhaust empty. No replay search on eyes. Save all keys and full nine-body plaintext. Separately written physical encoder verifies exact re-encryption. Apply pinned917 A27v3; Finnish score/word hits report-only. Quote all candidates exactly in EYE_CANDIDATES.md. Labels TEMPLATE_MENU_EMPTY/TEMPLATE_KEY_FOUND/DECOY_ACCEPTS/INCOMPLETE/NO_GATE_PASS. No family exclusion or Tier2 promotion follows an empty finite menu.

Independent recount: all saved entry/group counts and word-completion totals; fixed-seed sample16 groups/cell with independent warmup enumeration plus at least one nonempty word catalogue where feasible under120s. Every native superset/admitted key gets physical replay. Gates had complete binary-domain independent catalogues before plants. One root executor, no subagents.
''')
 files=[p,R/'GATE.json',R/'TIMING.json',R/'SCORER_INPUTS.json',R/'SCORER_PRECHECK.json',G/'MENU.json',G/'GROUPS.json',G/'engine.dylib',G/'counter.dylib',G/'kernel.dylib',G/'detect759.dylib']+[q for q in sorted((ROOT/'scripts').glob('form944_*')) if q.is_file()]
 write(R/'EYE_FREEZE.json',dict(eligible=eligible,files={str(q.relative_to(ROOT)):sha(q) for q in files},protocol_sha256=sha(p),menu_sha256=sha(G/'MENU.json'),groups_sha256=sha(G/'GROUPS.json'),input_sha256='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f'))
 charge('stage4_write_freeze',time.monotonic()-t);clock('stage4_freeze_written',eligible=eligible)

def run():
 clock('stage4_run_before');f=read(R/'EYE_FREEZE.json');p=R/'EYE_RUN944.md';assert subprocess.check_output(['git','show','HEAD:results/form_templates_20261102/EYE_RUN944.md'])==p.read_bytes(),'FREEZE_NOT_COMMITTED';head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip();remote=subprocess.check_output(['git','ls-remote','origin','refs/heads/main'],text=True).split()[0]
 assert subprocess.run(['git','merge-base','--is-ancestor',head,remote]).returncode==0,'FREEZE_NOT_PUSHED'
 for path,h in f['files'].items():assert sha(ROOT/path)==h,('FROZEN_PIN',path)
 assert not (R/'EYE_ACCESS.json').exists(),'SINGLE_EYE_RUN';write(R/'EYE_ACCESS.json',dict(freeze_commit=head,origin_head_at_access=remote,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),prior_use='equality-only masks',searches_before_freeze=0))
 assert sha(G/'EYE_INPUT.json')==f['input_sha256'];parent=read(G/'EYE_INPUT.json')['ciphertext'];menu=read(G/'MENU.json')['alphabets'];null=kernel();native=Native();decoys={};certs=[];start=time.monotonic()
 for A in [27,30]:
  decoys[A]=[]
  for i in range(4):
   seed=944900000+100*A+i;q=matched_decoy(null,parent,A,seed);cert=certify(q,parent);cert.update(first64_values=True,all36_first64_agreement_masks=True);ip=G/f'eye_decoy_{A}_{i}.json';write(ip,q);decoys[A].append(q['ciphertext']);certs.append(dict(A=A,i=i,seed=seed,certificate=cert,input_sha256=sha(ip)))
 write(R/'EYE_DECOYS.json',dict(all_certified=True,rows=certs));charge('stage4_fixed64_eye_decoys',time.monotonic()-start);clock('stage4_decoys_certified',packets=8)
 eligible={(r['rule'],r['A']) for r in f['eligible']};results={r:{str(A):dict(label='NO_GATE_PASS',keys=None) for A in [27,30]} for r in RULES};candidates=[];score=None
 for rule in RULES:
  for A in [27,30]:
   if (rule,A) not in eligible:continue
   clock('stage4_cell_before',rule=rule,A=A);t=time.monotonic();es=menu[str(A)];ds=[]
   for i,cipher in enumerate(decoys[A]):
    reserve(125+time.monotonic()-t);op=G/f'eye_decoy_outputs/{rule}_{A}_{i}.json';assert not op.exists();z=search_menu(native,cipher,A,rule,es);write(op,z)
    for h in z['admitted']:assert physical.physical(h['plaintext'],h['key'],rule)==cipher
    ds.append(dict(i=i,keys=z['admitted_keys'],caps=z['caps'],groups=z['group_count'],entries=z['entry_count'],tested_words=z['tested_words'],sha256=sha(op)))
   charge('stage4_'+rule+'_'+str(A)+'_decoys',time.monotonic()-t)
   if any(d['keys'] or d['caps'] for d in ds):
    results[rule][str(A)]=dict(label='DECOY_ACCEPTS' if any(d['keys'] for d in ds) else 'INCOMPLETE',keys=None,decoys=ds);write(R/'EYE_RESULTS.json',results);clock('stage4_cell_complete',rule=rule,A=A,label=results[rule][str(A)]['label']);continue
   clock('stage4_eye_search_before',rule=rule,A=A);t=time.monotonic();reserve(125);op=G/f'eye_outputs/{rule}_{A}.json';assert not op.exists();z=search_menu(native,parent,A,rule,es);write(op,z)
   for h in z['admitted']:
    assert physical.physical(h['plaintext'],h['key'],rule)==parent
    if score is None:score,rules=scorer()
    features=score.features_v3(h['plaintext'],A);accepts=score.accepts_v3(features,rules[str(A)],A);candidate=dict(rule=rule,A=A,entry_id=h['entry_id'],key=h['key'],plaintext=h['plaintext'],texts=[''.join(alphabet(A)[x] for x in b) for b in h['plaintext']],features=features,A27_v3_accepts=accepts if A==27 else None,A30_report_only_accepts=accepts if A==30 else None,word_hit_rate=1-features['oov_chars']/max(1,features['closed_chars']),physical_reencrypt_exact=True);candidates.append(candidate)
   label='INCOMPLETE' if z['caps'] else 'TEMPLATE_KEY_FOUND' if z['admitted_keys'] else 'TEMPLATE_MENU_EMPTY';results[rule][str(A)]=dict(label=label,keys=z['admitted_keys'],groups=z['group_count'],entries=z['entry_count'],caps=z['caps'],superset_keys=z['superset_keys'],tested_words=z['tested_words'],output_sha256=sha(op),decoys=ds);write(R/'EYE_RESULTS.json',results);write(G/'EYE_CANDIDATES.json',candidates);charge('stage4_'+rule+'_'+str(A)+'_eye',time.monotonic()-t);clock('stage4_cell_complete',rule=rule,A=A,label=label,keys=z['admitted_keys'])
 text='# Exact Eye candidates —944\n\n'
 if not candidates:text+='No key was admitted. No plaintext or readability score exists.\n'
 for i,c in enumerate(candidates):
  text+=f'## Candidate{i}: {c["rule"]}, A{c["A"]}, entry{c["entry_id"]}\n\nKey: `{canon(c["key"])}`. Exact physical re-encryption passes. A27v3={c["A27_v3_accepts"]}; Finnish report-only={c["A30_report_only_accepts"]}.\n\n'
  for name,body in zip(['E1','W1','E2','W2','E3','W3','E4','W4','E5'],c['texts']):text+=f'{name}:\n\n```text\n{body}\n```\n\n'
 (R/'EYE_CANDIDATES.md').write_text(text);clock('stage4_complete',keys=len(candidates),labels={r:{a:z['label'] for a,z in q.items()} for r,q in results.items()})

def recount():
 clock('stage5_recount_before');t=time.monotonic();counter=Counter();n=Native();menu=read(G/'MENU.json')['alphabets'];parent=read(G/'EYE_INPUT.json')['ciphertext'];results=read(R/'EYE_RESULTS.json');rows=[];totals=collections.Counter()
 for rule in RULES:
  for A in [27,30]:
   summary=results[rule][str(A)]
   if summary['label'] not in ['TEMPLATE_MENU_EMPTY','TEMPLATE_KEY_FOUND','INCOMPLETE'] or not summary.get('output_sha256'):continue
   op=G/f'eye_outputs/{rule}_{A}.json';assert sha(op)==summary['output_sha256'];z=read(op);groups=group_menu(menu[str(A)]);assert z['entry_count']==len(menu[str(A)]) and z['group_count']==len(groups)
   assert z['admitted_keys']==len(z['admitted']) and z['tested_words']==sum(g['tested_words'] for g in z['groups'])
   totals['eye_entries']+=z['entry_count'];totals['eye_groups']+=z['group_count'];totals['eye_keys']+=z['admitted_keys']
   for g in z['groups']:
    assert g['capped'] or g['tested_words']==sum(routewords(A,r) for r,_,_ in g['labels'])
   picks=random.Random(944980000+RULES.index(rule)*100+A).sample(range(len(groups)),min(16,len(groups)));nonempty=[i for i,g in enumerate(z['groups']) if g['labels']]
   if nonempty and not any(i in picks for i in nonempty):picks.append(nonempty[0])
   for i in picks:
    reserve(125+time.monotonic()-t);kn=groups[i]['known'];labels=counter.warm(parent,A,kn);assert labels==z['groups'][i]['labels'];cc=counter.count(parent,A,rule,kn,labels);assert not cc['capped'] and cc['keys']==z['groups'][i]['count'];rows.append(dict(rule=rule,A=A,group=i,label_count=len(labels),**cc));totals['independent_groups']+=1;totals['independent_nonempty_word_groups']+=bool(labels)
   for h in z['admitted']:assert physical.physical(h['plaintext'],h['key'],rule)==parent
 write(R/'RECHECK.json',dict(passed=True,totals=dict(totals),rows=rows));charge('stage5_independent_eye_recount',time.monotonic()-t);clock('stage5_recount_complete',totals=dict(totals))
if __name__=='__main__':{'freeze':freeze,'run':run,'recount':recount}[sys.argv[1]]()
