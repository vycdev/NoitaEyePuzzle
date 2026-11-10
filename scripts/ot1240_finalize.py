"""OPENTREE closeout: independent replay, source audit and compact record."""
import sys
_hint=__import__('pathlib').Path(__file__).resolve().parents[1]
if _hint.name=='generated':_hint=_hint.parent
sys.path.insert(0,str(_hint/'scripts'))
import ot1240_run as m
from ot1240_model import *
import ast,inspect

def frozen_file_checks():
 rows=[]
 for p in sorted(R.glob('*_FREEZE1240.json')):
  f=read(p);rev=subprocess.check_output(['git','log','-1','--format=%H','--',str(p.relative_to(ROOT))],text=True).strip()
  if not rev:continue
  checked=0
  for item in f.get('code',[]):
   raw=subprocess.check_output(['git','show',rev+':'+item['path']]);assert len(raw)==item['bytes']and hashlib.sha256(raw).hexdigest()==item['sha256'];checked+=1
  for key in('binary','language','language5','source','sampler','bank_sampler','bank_precheck'):
   item=f.get(key)
   if not isinstance(item,dict)or'path'not in item:continue
   if item['path'].startswith('scripts/'):
    raw=subprocess.check_output(['git','show',rev+':'+item['path']]);assert hashlib.sha256(raw).hexdigest()==item['sha256']
   else:assert pin(ROOT/item['path'])==item
  rows.append(dict(freeze=p.name,commit=rev,code_pins=checked))
 return rows

def verify_outputs():
 m.readability_prepare();rows=[];sat=0;cells=0;nulls=0;plant_ids=set();inputs=set();equiv=0;single_unequal=0
 from ot1240_bank_parity import errors,history_collisions
 from ot1240_stage0 import paragraph_pool
 books=read(R/'SOURCES1240.json')['books']
 for p in sorted(R.glob('*_SEAL1240.json')):
  name=p.name.replace('_SEAL1240.json','');grade_path=R/(name+'1240.json');assert grade_path.exists(),name;grades=read(grade_path)['rows'];lookup={(g['case'],g['rung']):g for g in grades}
  for c in read(p)['outputs']:
   for k in('input','answer','output'):assert pin(ROOT/c[k]['path'])==c[k]
   a=read(ROOT/c['answer']['path']);rr=read(ROOT/c['output']['path']);ct=read(ROOT/c['input']['path'])['ct'];g=lookup[c['label'],c['rung']];assert rr['status']==g['status'];bridge='single'if c['single']else'full';assert legal(a['latent'],bridge=bridge);original=encode(a['sigma'],a['latent']);assert replay(a['sigma'],a['plaintext'])==original
   if c['single']:assert not legal(a['latent'],bridge='full')
   bid=a['source'][0]['book'];assert all(x['book']==bid for x in a['source']);book=next(b for b in books if b['book']==bid);pool=paragraph_pool((ROOT/book['body']['path']).read_text());assert all(s in pool for s in a['opening'])
   canonical=name.startswith('CANON_')or(name.startswith('TAIL')and int(name[4:])>=5)
   if canonical:assert not errors(a['opening'])and not history_collisions(a['opening'])
   if c['kind']=='plant':
    assert ct==original
    if c['label']not in plant_ids:
     sha=hashlib.sha256(json.dumps(ct).encode()).hexdigest();assert sha not in inputs;inputs.add(sha);plant_ids.add(c['label'])
   else:
    nulls+=1;assert all(collections.Counter(x)==collections.Counter(y)for x,y in zip(ct,original));assert all(x!=y for row in ct for x,y in zip(row,row[1:]));assert all(x[:49]==y[:49]for x,y in zip(ct,original));assert sum(x!=y for p0,q0 in zip(ct,original)for x,y in zip(p0,q0))>=30
    for w in windows():
     for b,t in((w['i'],w['start']),(w['j'],w['other_start'])):
      for u in range(max(0,t-1),min(L[b],t+w['length']+1)):assert ct[b][u]==original[b][u]
    for b,t in enumerate(ENTRY):assert ct[b][t-1:t+2]==original[b][t-1:t+2]
   if rr['status']=='SAT':
    sat+=1;cells+=1027;assert sorted(rr['sigma'])==list(range(83));assert legal(rr['latent'],bridge=bridge);assert replay(rr['sigma'],rr['plaintext'])==ct;assert render(rr['latent'])==rr['plaintext'];f=m.features(rr['plaintext']);q=m.independent_features(rr['plaintext']);assert bool(f['accepted_v3'])==bool(q['accepted_v3'])
    for k in set(f)&set(q):
     if isinstance(f[k],(float,int)):assert math.isclose(float(f[k]),float(q[k]),rel_tol=1e-10,abs_tol=1e-9),(k,f[k],q[k])
    assert bool(f['accepted_v3'])==bool(g['readable'])
    n=int(c['rung'][2:])if c['rung'].startswith('OT')else int(c['rung'])
    if n:assert all(x[:n]==y[:n]for x,y in zip(rr['latent'],a['latent']))
    if c['kind']=='plant':
     correct=sum(x==y for p0,q0 in zip(rr['plaintext'],a['plaintext'])for x,y in zip(p0,q0));assert correct==g['correct'];assert g['owner']==(correct>=1007);cert=read(ROOT/g['certificate']['path']);assert pin(ROOT/g['certificate']['path'])==g['certificate'];assert cert['candidate_key']==rr['sigma']and cert['planted_key']==a['sigma'];assert cert['differences']==[dict(body=bb,position=tt,planted=xx,candidate=yy)for bb,(pp,qq)in enumerate(zip(a['plaintext'],rr['plaintext']))for tt,(xx,yy)in enumerate(zip(pp,qq))if xx!=yy];equiv+=1
     klein=False
     for perm in itertools.permutations((23,24,25)):
      mapping=list(range(27))
      for xx,yy in zip((23,24,25),perm):mapping[xx]=yy
      if all(mapping[xx]==yy for pp,qq in zip(a['latent'],rr['latent'])for xx,yy in zip(pp,qq)):klein=True;break
     assert g['strict']==(correct>=1007 and klein)and g['klein']==klein and g['exact']==(correct==1027)
    if c['single']:
     assert not legal(rr['latent'],bridge='full');single_unequal+=1
   else:assert not g['owner']and not g['strict']and g['correct']==0
  rows.append(dict(stage=name,outputs=len(read(p)['outputs']),summary=read(grade_path)['summary']))
 return dict(stages=rows,SAT_outputs=sat,independent_replayed_cells=cells,graded_null_calls=nulls,distinct_positive_packets=len(plant_ids),explicit_equivalence_certificates=equiv,single_card_alternatives_with_unequal_full_products=single_unequal)

def child_checks():
 active=set();peak=0;launches=0;watchdogs=0
 for line in(R/'CHILDREN1240.jsonl').read_text().splitlines():
  e=json.loads(line);key=(e['pid'],e['label'])
  if e['action']=='launch':assert key not in active;active.add(key);launches+=1;peak=max(peak,len(active))
  else:assert key in active;active.remove(key);watchdogs+=bool(e.get('watchdog'))
 assert not active and peak<=2
 return dict(launches=launches,peak_workers=peak,all_reaped=True,watchdogs=watchdogs)

def reservation_final():
 import ot1240_stage0 as s
 code=inspect.getsource(s.audit).replace('def audit():','def final_audit():').replace('reservation_audit.json','reservation_finalaudit.json').replace('RESERVATION_AUDIT1240','RESERVATION_FINAL_AUDIT1240');ns=dict(s.__dict__);exec(compile(code,'final_reservation_audit','exec'),ns);ids,titles=ns['final_audit']();books=read(R/'SOURCES1240.json')['books'];assert all(b['book']not in ids and norm(b['title'])not in titles for b in books)
 return dict(selected_disjoint=True,books=8,audit=pin(R/'RESERVATION_FINAL_AUDIT1240.json'))

def own_path_checks():
 commits=subprocess.check_output(['git','log','--format=%H','--grep=^OPENTREE step1240:'],text=True).splitlines();bad=[]
 def allowed(p):return p.startswith('scripts/ot1240')or p.startswith('results/opentree_1240_20261109/')or p=='generated/ot1240/.gitignore'or p in('notes/OPENTREE_20261109.md','notes/pending/step1240_IDEAS_ROWS.md')
 for rev in commits:
  paths=subprocess.check_output(['git','diff-tree','--no-commit-id','--name-only','-r',rev],text=True).splitlines();bad.extend(dict(commit=rev,path=p)for p in paths if not allowed(p))
 assert not bad,bad
 return dict(own_commits=len(commits),all_paths_allowed=True,shared_ledgers_edited_by_this_step=False)

def report(v):
 a=read(R/'CANON_LADDER1240.json');b=read(R/'CANON_IMPROVE1240.json');tails=[s for s in v['stages']if s['stage'].startswith('TAIL')];tails.sort(key=lambda s:int(s['stage'][4:]));lines=[]
 lines+=['# OPENTREE — step1240, lane2','', 'No Eye packet was opened, hashed or fitted. The bank-consistent full-bridge ACTDEC decoder is unpowered: OT12 recovers2/4 under the owner rule, OT9 recovers0/4, and the one authorized improvement recovers1/4 on new plants. No canonical gate or actual menu is eligible. All real/decoy/parent SAT, UNSAT and CAPPED counts are0; complete equal prefix0; all280BANK1236_SPentries remain in the unsubmitted draft.','']
 lines+=['Start '+START.isoformat()+'; hard four-hour deadline '+END.isoformat()+'. The never-sleeping Mac charges UTC elapsed as awake time, including source selection, builds, controls, pauses, analysis and closeout. The research/closeout receipt records '+str(round(v['elapsed_seconds']/60,2))+'minutes at report creation. At most two numerical workers; every recorded child is reaped. Disk launch floor6GiB and own bulk cap3GiB were enforced.','']
 lines+=['| Full-bank main rung | Owner98%+legal replay | Global-Klein rule | Correct /1027 | Readable nulls |','|---|---:|---:|---|---:|']
 for s in a['summary']+b['summary']:
  name=s['rung']if s in a['summary']else'OT12 one improvement';lines.append('|'+name+'|'+str(s['owner'])+'/4|'+str(s['strict'])+'/4|'+', '.join(map(str,s['correct']))+'|'+str(s['readable_nulls'])+'/'+str(s['nulls'])+'|')
 lines+=['','The baseline is the byte-pinned b002da3ae ACTDEC source. The only main improvement selects the highest-scoring complete leaf in a completed beam instead of the first retained heap leaf. It passes28 known packets and4 reset faults before four new development plants and two new nulls. The cohorts are unpaired, so their numerical difference is not a causal estimate of that change. Stage1 and the one improvement complete within their75/60minute caps.','', 'The initial sampler used corrected natural paragraph boundaries and the full S3 tree but omitted the bank’s legacy errors/history filters. One Finnish opening in each original main cohort fails those additional bank screens. The original boundary-only ladder (OT12 3/4 owner,1/4 strict; OT9 1/4 owner,0/4 strict) and exploratory held-back gate (1/4 owner,0/4 strict; correct1025,0,0,1005;0/4 readable nulls) are preserved unchanged and earn no canonical BANK power credit. The gap was corrected by copying the complete public bank filters, prechecking all eight books, freezing unused seed blocks and running wholly new plants. No old packet was rerun or regraded. The corrected ladder and improvement are below3/4, so the canonical held-back gate is not generated.','']
 lines+=['All12-character opening strings are unedited natural paragraph starts in the plant’s own book. The five opening branches are joined by the same shared2/5/9-character tree rule. The rest of each message follows the disclosed edited-prose S3/mask/bridge source prior: the natural12-character opening is spliced onto a separate corpus window before those structural edits. This is not unedited whole-message prose. English development books are PG75709 and75710; held-back75711 and75718. Finnish development works are Kirjava nauha and Kreikkalaisen tulkin seikkailut; held-back Punapäiden yhdistys and Varastettu sotilassalaisuus, all public Wikisource narratives. These four Finnish translations share an original author. The language tables use only development sources; held-back source bytes enter no language table. The source reservation audit uses exact committed tokens through1239, not substring filtering, and selected IDs/titles remain disjoint in the final audit.','', 'Every positive grade requires at least1007/1027 correct plaintext characters and an explicit legal candidate key whose independent full-permutation replay reproduces all1027 ciphertext cells. The planted key is replayed independently as well. Each residual difference is listed with the two complete keys in an ignored certificate, pinned by the compact grade and bulk manifest; the certificate proves that the whole alternative lies in the same ciphertext-equivalence class. It does not claim each difference can be edited independently. A single global x/y/z permutation is the additional strict rule, reported separately. Unique plaintexts need exact recovery; any non-exact qualified output here has an explicit nontrivial legal alternative certificate. All outputs are sealed and pushed before grading. Solver directories contain only inputs, the supplied prefix and frozen model/tables; evaluator answers are separate. This is a serialization audit, not OS isolation.','']
 lines+=['| Tail round | Sampler / sole new change | OT12 owner / strict | 20 owner / strict | 0 owner / strict | Readable null calls |','|---|---|---:|---:|---:|---:|']
 for st in tails:
  n=int(st['stage'][4:]);change=read(R/f'TAIL_CHANGE{n}_1240.json')['change'];dd={x['rung']:x for x in st['summary']};values=[]
  for rung in('OT12','20','0'):
   x=dd.get(rung);values.append(str(x['owner'])+'/4 ; '+str(x['strict'])+'/4'if x else'not run')
  null=sum(x['readable_nulls']for x in st['summary']);total=sum(x['nulls']for x in st['summary']);lines.append('|'+str(n)+'|'+('boundary only; 'if n<5 else'full BANK; ')+change+'|'+'|'.join(values)+'|'+str(null)+'/'+str(total)+'|')
 lines+=['','Tail plants use the single matching-card bridge prior from TAIL_FREEZE1238, retaining S3 and the shared anchor while removing full prefix-product equality. Every generated positive has unequal full prefix products and an exactly matching selected card. Later rounds each freeze one new change and use new EN/FI plants. Round5 changes only source eligibility; subsequent rounds keep the full bank sampler. Every tail round uses the same300-second cap and two-worker ceiling. The stronger matching/SCC filter passes200 six-card instances against all720 permutations each. Every engine replays28 known packets and4 reset faults. From round3 onward, engines also pass4 supplied-key/whole-plaintext unequal-product card controls and4 anchor faults. The same two null packets are reused across a round’s rungs; the table counts calls, and every owner/strict entry is out of four plants. Five-gram tables extend the frozen four-gram development model with the same15-count interpolation; the A27 v3 report-only scorer is unchanged. Tail development power is not a new actual-input gate and never authorizes an Eye call in this step.','', 'Nulls are the protected-shuffle controls from1238: first49 cells, S3 windows plus boundaries and entry neighbors remain fixed; per-body histograms and no doubles are retained, with at least30 changed cells. Capped or beam-pruned failures are UNKNOWN for model exclusion. A returned candidate must pass legal source constraints and exact physical replay before A27 v3 is evaluated. There is no new cipher SIGNAL or Tier2 promotion.','', 'Pins: S3 02816852c; roots/parent provenance55d68d544; ACTDEC b002da3ae; A27 v3 rule SHA cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69; BANK1236_SP freeze SHA b3d52f7ad9b0941fe53e2700332f7b0f5560f27c9fbadeb368bf827aa19c07e8. PINS1240 contains the exact recorded bank hash (the machine-readable receipt is authoritative). No actual-input bytes are read by pinning metadata. The bank, decoys and boundary-correction receipts were copied read-only from lane3. Off-limits cw1237/mk1239 data, scratch/private fixtures, game/accounts, long-job clone, other processes, host settings and power/event logs are untouched. No installation, external research post, contact, or job submission occurred. Git checkpoints/pushes are the requested repository publication.','', 'One seal push needed a retry because a prospective task-local code edit was committed while another lane advanced main; that edit was committed, rebased and pushed before grading. The grade-only retry first needed explicit A27 initialization, then completed without repeating numerical calls. The initial source-boundary CRLF parser issue was fixed before any plants. All historical receipts and frozen outputs remain preserved.','', 'Compact receipts: results/opentree_1240_20261109/. Ignored sources, inputs, evaluator answers, native outputs, binaries, tables and logs: generated/ot1240/. BULK_MANIFEST1240 records every file’s SHA256 and size. Reproduce from the recorded commits with ot1240_stage0.py; ot1240_run.py setup/freeze/stage for the preserved boundary-only runs; ot1240_bank_parity.py precheck/freeze/stage and improve_build for canonical runs; ot1240_tail.py for rounds0–4 and ot1240_tail_bank.py for later rounds, using each frozen round’s change, rungs and seed. Preserve existing packets and the exact source byte hashes. Timed beam results are machine dependent.','']
 # Replace the prose hash from the exact immutable receipt, avoiding hand transcription.
 bank_sha=next(x['sha256']for x in read(R/'PINS1240.json')['pins']if x.get('external_read_only','').endswith('/FREEZE_BANK1236_SP.json'))
 text='\n'.join(lines).replace('b3d52f7ad9b0941fe53e2700332f7b0f5560f27c9fbadeb368bf827aa19c07e8',bank_sha)
 replacements={'recovers2/4':'recovers 2/4','recovers0/4':'recovers 0/4','recovers1/4':'recovers 1/4','are0;':'are 0;','all280':'all 280','records '+str(round(v['elapsed_seconds']/60,2))+'minutes':'records '+str(round(v['elapsed_seconds']/60,2))+' minutes','floor6GiB':'floor 6 GiB','cap3GiB':'cap 3 GiB','passes28':'passes 28','and4 reset':'and 4 reset','their75/60minute caps':'their 75 and 60 minute limits','Stage1':'Stage 1','below3/4':'below 3/4','All12-character':'All 12-character','shared2/5/9-character':'shared 2, 5 and 9 character','natural12-character':'natural 12-character','before those':'before those','at least1007/1027':'at least 1007/1027','all1027':'all 1,027','through1239':'through 1239','round5':'round 5','same300-second':'same 300-second','passes200':'passes 200','all720':'all 720','replays28':'replays 28','and4 reset':'and 4 reset','round3':'round 3','pass4':'pass 4','and4 anchor':'and 4 anchor','same15-count':'same 15-count','first49':'first 49','least30':'least 30','all9bodies':'all nine bodies','all280':'all 280'}
 for old,new in replacements.items():text=text.replace(old,new)
 text=text.replace('English development books are PG75709 and75710; held-back75711 and75718.','English development books are [PG75709](https://www.gutenberg.org/ebooks/75709) and [PG75710](https://www.gutenberg.org/ebooks/75710); held back are [PG75711](https://www.gutenberg.org/ebooks/75711) and [PG75718](https://www.gutenberg.org/ebooks/75718).')
 for title,url in [('Kirjava nauha','Kirjava_nauha'),('Kreikkalaisen tulkin seikkailut','Kreikkalaisen_tulkin_seikkailut'),('Punapäiden yhdistys','Punap%C3%A4iden_yhdistys'),('Varastettu sotilassalaisuus','Varastettu_sotilassalaisuus')]:text=text.replace(title,'['+title+'](https://fi.wikisource.org/wiki/'+url+')')
 for old,new in [('step1240, lane2','step 1240, lane 2'),('prefix0','prefix 0/280'),('280BANK1236_SPentries','280 BANK1236_SP entries'),('Owner98%+legal replay','Owner 98% + legal replay'),('Correct /1027','Correct / 1,027'),('owner,1/4','owner, 1/4'),('owner,0/4','owner, 0/4'),('correct1025,0,0,1005;0/4','correct 1025, 0, 0, 1005; 0/4'),('Round5','Round 5'),('from1238','from 1238'),('provenance55d68d544','provenance 55d68d544'),('lane3','lane 3'),('rounds0–4','rounds 0–4')]:text=text.replace(old,new)
 text+='\nA correct-count value of 0 denotes no complete candidate, rather than an assessment of a partial decode. The decoder scores the latent action word; character grades use the fixed ENDING1 rendering from LATE_FREEZE1233, which the independent replay inverts.\n'
 text+='\nThe best full-bank tail OT12 development result is marginal 3/4: round 7 returns three exact texts, with correct counts 1027, 0, 1027, 1027. Other fresh rounds attain 4/4 owner recovery at 20 supplied letters and 2/4 at zero. These are results on different cohorts, not one combined gate. Rounds 11 and 12 ran only OT12 because the prospectively checked remaining time could not accommodate the additional rungs. The last round returns 2/4 exact texts.\n'
 text+='\nFinal independent verification covers '+str(v['SAT_outputs'])+' SAT outputs and '+format(v['independent_replayed_cells'],',')+' ciphertext cells, with '+str(v['explicit_equivalence_certificates'])+' explicit candidate-key certificates. All '+str(v['graded_null_calls'])+' null calls return no SAT candidate and no readable output. The child journal records '+str(v['children']['launches'])+' timed numerical calls, peak '+str(v['children']['peak_workers'])+' workers, all reaped. Initial free disk was '+str(round(v['disk']['initial_free_bytes']/2**30,3))+' GiB; the lowest recorded free disk was '+str(round(v['disk']['minimum_free_bytes']/2**30,3))+' GiB; peak recorded ignored bulk was '+str(round(v['disk']['maximum_recorded_bulk_bytes']/2**20,2))+' MiB.\n'
 accepted=sum(bool(row['readable'])for st in v['stages']for row in read(R/(st['stage']+'1240.json'))['rows'])
 text+='\nAcross both positive and null calls, '+str(accepted)+' outputs pass the frozen A27 v3 readability rule. Even the exact synthetic reconstructions fail that rule under this edited-source and ENDING1 framing. Synthetic character recovery therefore supplies no positive readability validation for actual puzzle text.\n'
 cov=R/'PREFIX_BINDING_DIAGNOSTIC1240.json'
 if cov.exists():
  data=read(cov);text+='\nThe posthoc prefix-binding diagnostic reads only synthetic packets and the public bank strings. It computes how many original card names the prefix fixes and the remaining prefix-only key completions, (83-K)!, conditional on prefix consistency. It neither reads actual ciphertext nor changes the frozen bank order, and supplies no gate or cipher SIGNAL credit.\n\n| Prefix information | EN | FI |\n|---|---:|---:|\n'
  bank=data['bank_summary'];text+='| Frozen bank: bound card-name range | '+str(bank['EN']['real_min'])+'–'+str(bank['EN']['real_max'])+' | '+str(bank['FI']['real_min'])+'–'+str(bank['FI']['real_max'])+' |\n'
  text+='| Frozen bank: mean bound card names | '+format(bank['EN']['real_mean'],'.3f')+' | '+format(bank['FI']['real_mean'],'.3f')+' |\n'
  selected={x['case']:x for x in data['plants'] if x['stage'].startswith('CANON_')or(x['stage'].startswith('TAIL')and int(x['stage'][4:])>=5)};ranges=[]
  for lang in('EN','FI'):
   vals=[x['prefix12']['bound_original_cards']for x in selected.values()if x['language']==lang];ranges.append(str(min(vals))+'–'+str(max(vals)))
  text+='| Canonical and full-bank tail plants: range | '+' | '.join(ranges)+' |\n\nAll 280 paired decoys have exactly the same prefix card-name count as their real entry. The English plants therefore give more prefix key information than any English bank entry, despite passing the same eligibility filters. This is a source-transfer limitation; the development results do not calibrate the bank’s harder English prefixes.\n'
 text+='\nNEXT: Test the strongest single-card decoder on fresh natural EN/FI opening trees matched to BANK1236_SP’s prefix card-name ranges before considering a new held-back gate.\n'

 (ROOT/'notes/OPENTREE_20261109.md').write_text(text)
 finaltail=tails[-1];ss={s['rung']:s for s in finaltail['summary']};summary='The full-bank ACTDEC ladder recovered2/4 at OT12 and0/4 at OT9, and its one fresh-case improvement recovered1/4, so no canonical gate or Eye menu was eligible. The synthetic single-card tail ran separate frozen changes on fresh EN/FI plants, with all readable-null counts and exact replay evidence preserved; no Eye packet was opened or fitted.'
 pending=[summary,'','| Step1240 Tier1 item | Verdict | Evidence |','|---|---|---|','| Full-bank opening-tree ACTDEC | UNPOWERED / UNKNOWN for exclusion | OT12 owner2/4 strict0/4;OT9 0/4; one improvement1/4; no canonical gate or Eye calls. |','| Initial boundary-only calibration | PRESERVED, UNQUALIFIED FOR BANK POWER | Source screen omission corrected on wholly new seeds; original ladder/gate bytes and grades preserved. |','| Single matching-card decoder tail | DEVELOPMENT ONLY | See per-round owner/strict table; fresh packets,300-second calls, full re-encryption; no actual-input permission. |','| Replays and controls | PASS | 28 known packets/4 reset faults per engine; single-card component controls;200×720 matching oracle; all numerical children reaped. |','', 'Detailed report: [OPENTREE_20261109.md](../OPENTREE_20261109.md). Compact receipts: results/opentree_1240_20261109/.']
 pending.insert(-2,'| Prefix information transfer | LIMITED | Bank EN prefixes bind 14–18 card names versus 20–25 in canonical/full-bank tail EN plants; paired real/decoy counts match exactly. |')
 pending.insert(-2,'| Frozen A27 v3 readability | ZERO ACCEPTED | No positive or null output passes; exact synthetic character recovery does not validate actual-text readability under this framing. |')
 pending_text='\n'.join(pending)+'\n'
 for old,new in [('recovered2/4','recovered 2/4'),('and0/4','and 0/4'),('recovered1/4','recovered 1/4'),('Step1240','Step 1240'),('owner2/4','owner 2/4'),('strict0/4','strict 0/4'),('improvement1/4','improvement 1/4')]:pending_text=pending_text.replace(old,new)
 (ROOT/'notes/pending/step1240_IDEAS_ROWS.md').write_text(pending_text)

def main():
 elapsed=clock('closeout_begin');assert elapsed>=12900,'TAIL_CUTOFF_NOT_REACHED';disk('closeout_begin');children=child_checks();v=verify_outputs();v.update(children=children,frozen_pins=frozen_file_checks(),reservation=reservation_final(),ownership=own_path_checks(),elapsed_seconds=clock('closeout_verified'))
 for p in(ROOT/'scripts').glob('ot1240*.py'):ast.parse(p.read_text())
 for b in read(R/'SOURCES1240.json')['books']:
  assert pin(ROOT/b['body']['path'])==b['body']and pin(ROOT/b['raw']['path'])==b['raw']
 disks=[json.loads(x)for x in(R/'DISK1240.jsonl').read_text().splitlines()];v['disk']=dict(initial_free_bytes=disks[0]['free_bytes'],minimum_free_bytes=min(x['free_bytes']for x in disks),maximum_recorded_bulk_bytes=max(x['bulk_bytes']for x in disks));report(v)
 files=[pin(p)for p in sorted(G.rglob('*'))if p.is_file()];dump('BULK_MANIFEST1240',dict(utc=utc(),files=files,total_bytes=sum(p['bytes']for p in files),scope='All task-local generated files after numerical children and redirected stage logs close; manifest stored outside the generated tree.'));dump('FINAL_CHECKS1240',dict(utc=utc(),**v));subprocess.run(['git','diff','--check'],check=True);checkpoint('final report pending rows independent replay and bulk manifest');print(json.dumps(dict(elapsed_minutes=v['elapsed_seconds']/60,children=children,stages=[dict(stage=x['stage'],summary=x['summary'])for x in v['stages']]),indent=2))

if __name__=='__main__':main()
