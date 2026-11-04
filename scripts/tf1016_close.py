"""Owned closeout, reservation qualifications and compact reproducibility receipts."""
from tf1016_common import *
from tf1016_physical import encrypt,decode,physical_key
from tf1016_gate import checkfreeze

def replay_audit():
 from tf1016_packet import parse_input,witnesses
 receipts=[]
 for stage in[1011,1014]:
  ip=G/'inputs'/f'REPLAY{stage}.in';op=G/'outputs'/f'REPLAY{stage}.jsonl'
  if stage==1011:d=parse_input(ip);A=d['A'];ct=d['ct']
  else:
   z=iter(ip.read_text().split());N,A,B,base=[int(next(z))for _ in range(4)];cap=float(next(z));limit,mode,fault,skip=[int(next(z))for _ in range(4)];domains=[[int(next(z))for _ in range(int(next(z)))]for _ in range(4)];fixed=[int(next(z))for _ in range(N)];ct=[]
   for _ in range(B):
    n,c=int(next(z)),int(next(z));ct.append([int(next(z))for _ in range(n)]);crib=[int(next(z))for _ in range(c)]
   assert not list(z)
  hs=witnesses(op)
  for h in hs:assert encrypt('M61_A4',h['w'],h['q'],h['text'],A)==ct and decode('M61_A4',h['w'],h['q'],ct,A)==h['text']
  receipts.append(dict(stage=stage,witnesses=len(hs),characters=1027*len(hs),passed=True))
 write(R/'REPLAY_PHYSICAL_AUDIT1016.json',receipts)

def freshness():
 baseline={z['path']:z['sha256']for z in read(G/'RESERVATION_METADATA1016.json')};books=read(R/'RESERVATIONS1016.json')['books'];ids={b['book']for b in books};hs={b[k]for b in books for k in['raw_sha256','normalized_sha256','collapsed_sha256']};changed=[];collisions=[]
 def walk(z,key='',trail=()):
  out=set()
  if isinstance(z,dict):
   for k,v in z.items():out|=walk(v,k.lower(),trail+(key,))
  elif isinstance(z,list):
   if any('reserv'in k or k in{'book_ids','used_books','used_ids','reserved_ids'}for k in trail+(key,)):out.update(int(v)for v in z if(type(v)is int or isinstance(v,str)and v.isdigit())and 10<int(v)<100000)
   for v in z:out|=walk(v,key,trail)
  elif key in{'book','bid','book_id','gutenberg_id','pg_id','ebook_id'}and(type(z)is int or isinstance(z,str)and z.isdigit()):out.add(int(z))
  return out
 for name in subprocess.check_output(['git','ls-files','results','data/reference_texts'],text=True).splitlines():
  p=ROOT/name;bn=p.name
  if name.startswith(str(R.relative_to(ROOT)))or'/generated/'in name or any(t in name.lower()for t in['jl964','longjob','long_job']):continue
  if not re.search(r'pin|source|book|reserv|manifest|freshness|baseline|freeze|^gate\d',bn,re.I)or re.search(r'output|witness|recount|result|eye',bn,re.I)or p.suffix not in['.json','.jsonl','.md']:continue
  h=sha(p)
  if baseline.get(name)==h:continue
  text=p.read_text(errors='replace');found=set()
  try:
   if p.suffix=='.jsonl':
    for line in text.splitlines():found|=walk(json.loads(line))
   else:found=walk(json.loads(text))
  except ValueError:found=set(map(int,re.findall(r'(?i)\bPG\s*[_-]?(\d{1,6})\b',text)))
  matches=sorted(ids&found);hashmatches=sorted(hs&set(re.findall(r'\b[a-f0-9]{64}\b',text)));changed.append(dict(path=name,sha256=h))
  if matches or hashmatches:collisions.append(dict(path=name,book_ids=matches,hashes=hashmatches))
 write(R/'FRESHNESS_CLOSE1016.json',dict(audit_head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),changed_metadata=changed,collisions=collisions,rule='post-freeze concurrent reservation collisions qualify provenance; they do not regrade a gate',no_1013_1015_results_read=True))
 return collisions

def relation_recount():
 p=G/'RELATION_CALLS1016.jsonl'
 if not p.exists():return dict(power_witnesses=0,characters=0)
 calls=[json.loads(t)for t in p.read_text().splitlines()];nw=0;chars=0
 for s in calls:
  ip=G/'inputs'/(s['name']+'.in');op=G/'outputs'/(s['name']+'.jsonl');assert sha(ip)==s['input_sha256']and sha(op)==s['output_sha256'];raw=[json.loads(t)for t in op.read_text().splitlines()];hs=[h for h in raw if'q'in h];assert len(hs)==s['hits']and raw[-1]['exhaustive']==s['exhaustive']
  if s['N']!=83:continue
  z=iter(ip.read_text().split());N,A,B,base=[int(next(z))for _ in range(4)];cap=float(next(z));limit,mode,fault,skip,rt=[int(next(z))for _ in range(5)];domains=[[int(next(z))for _ in range(int(next(z)))]for _ in range(4)];fixed=[int(next(z))for _ in range(N)];ct=[];known=[]
  for _ in range(B):
   n,c=int(next(z)),int(next(z));ct.append([int(next(z))for _ in range(n)]);known.append([int(next(z))for _ in range(c)])
  assert not list(z)
  for h in hs:
   assert sorted(h['q'])==list(range(83))and h['w'][2:]==[0,0]and all(0<=a<A for a in h['w'][:2]);assert encrypt('M61_A4',h['w'],h['q'],h['text'],A)==ct and decode('M61_A4',h['w'],h['q'],ct,A)==h['text'];assert all(a<0 or a==h['text'][b][t]for b,row in enumerate(known)for t,a in enumerate(row))
   rs,_,moves=physical_key('M61_A4',h['w'],h['q'],A);F=[list(range(83)),list(range(83))]
   for t in range(rt):F=[[moves[h['text'][b][t]][p]for p in F[b]]for b in[0,1]]
   inv=[F[0].index(p)for p in range(83)];transport=F[1][inv[rs[h['text'][0][rt]]]];assert(rs[h['text'][1][rt]]==transport)==(ct[0][rt]==ct[1][rt]);nw+=1;chars+=1027
 for A in[27,30]:
  p=G/f'RELATION_POWER_CONTEXTS_A{A}.json'
  if not p.exists():continue
  for c in read(p):
   ans=read(G/'answers'/(c['name']+'.json'));assert encrypt('M61_A4',ans['w'],ans['q'],ans['text'],A)==c['ct'];chars+=1027
 result=dict(passed=True,calls=len(calls),power_witnesses=nw,characters_reencrypted=chars,full_finite_oracle=read(R/'RELATION_FINITE1016.json')['passed']);write(R/'RELATION_RECOUNT1016.json',result);return result

def manifest():
 files=[]
 for p in sorted(G.rglob('*')):
  if p.is_file()and not p.is_symlink():files.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p)))
 # Bounded TSV metadata chunks; raw books, tables and solver output stay ignored.
 chunks=[]
 for i in range(0,len(files),1000):
  p=R/f'GENERATED_MANIFEST1016_{i//1000:02}.tsv';p.write_text('sha256\tbytes\tpath\n'+''.join(f'{x["sha256"]}\t{x["bytes"]}\t{x["path"]}\n'for x in files[i:i+1000]));chunks.append(dict(path=str(p.relative_to(ROOT)),sha256=sha(p),files=len(files[i:i+1000])))
 write(R/'GENERATED_MANIFEST1016.json',dict(files=len(files),bytes=sum(x['bytes']for x in files),chunks=chunks,regeneration='tf1016_stage0.py sources/pins, immutable copied1012menus authenticated toMENU_FREEZE1012; tf1016_gate.py andtf1016_eye.py fixed seeds. New output scope required to replay calls; original gates are never retried or regraded.'))
 return len(files)

def readable_spacing(text):
 saved=[]
 def hold(m):
  saved.append(m.group());return chr(0xE000+len(saved)-1)
 text=re.sub(r'`[^`]*`|https?://[^)\s]+|\b(?:Tier1|new1434|v3|c0)\b|\b[a-f0-9]{7,64}\b',hold,text)
 text=re.sub(r'(?<=[a-z])(?=\d)|(?<=\d)(?=[a-z])',' ',text)
 for i,v in enumerate(saved):text=text.replace(chr(0xE000+i),v)
 return text

def main():
 clock('stage5_close_before');checkfreeze();replay_audit();collisions=freshness();rel=relation_recount();rec=read(R/'RECOUNT1016.json');gate=read(R/'GATE_RESULT1016.json');eye=read(R/'EYE_DISPOSITION1016.json');books=read(R/'RESERVATIONS1016.json')['books'];disp=read(R/'RELATION_DISPOSITION1016.json');power=read(R/'RELATION_POWER1016.json')if(R/'RELATION_POWER1016.json').exists()else None
 readable=any(a.get('readable',False)for a in eye['arms']);elapsed_seconds=elapsed();machine=elapsed_seconds+120
 stages=[dict(commit=x.split()[0],subject=' '.join(x.split()[1:]))for x in subprocess.check_output(['git','log','--format=%h %s','--all','--grep=step1016'],text=True).splitlines()]
 write(R/'ACCOUNTING1016.json',dict(start_utc=START.isoformat(),research_and_closeout_elapsed_seconds=elapsed_seconds,conservative_machine_seconds=machine,helper_overlap_charge_seconds=120,accounting='charge every wall second plus120seconds for brief IO/check helper overlap; serial research binary, no worker pool',awake_limit_seconds=14400,machine_limit_seconds=13200,closeout_reserve_seconds=1200,workers_max=2,stage_commits=stages));assert machine<13200
 lines=['# Tolerant form menus — step1016','',('Readable Eye text appeared.'if readable else'No readable Eye text appeared.'),'',f'Start: {START.isoformat()}. Lane2; all writes are task-local. This tests the frozen1012 forms as literal guesses through the unchanged1011 A4/188 consumer with one paid error per body path and frozen orthographic classes. It does not fit form strings or solver settings to Eye values.','', '## Pins, freshness and freeze','', 'The original1011 consumer binary, native904/759 null kernel,729/900keyword action tables, leading-symbol certificate checker and GATE1011 settings are hash-pinned. One1011 gate truth and the preserved1014 A27 exact power truth replay with identical input bytes, complete witnesses and every non-clock counter; per-keyword seconds and joint_seconds are excluded from comparison. The1011 truth was executed twice while correcting the pre-freeze timing-field comparison; both complete witness/non-clock records match (REPLAY_COMPARISON_CORRECTION1016). All retained replay witnesses are independently decoded and physically re-encrypted at closeout. These replays earn no new gate credit.','', 'Eight books were selected before plants by seeded public-catalogue order, verified language and >20,000normalized characters, excluding committed source/reservation identities and raw/normalized/collapsed hashes, including1012/1014 and available1013/1015 source-only metadata. Candidate catalogues do not constitute actual use; later concurrent reservations are qualifications.','', '|Alphabet|PG book|Title|Normalized characters|','|---|---:|---|---:|']
 for b in books:lines.append(f'|A{b["A"]}|[{b["book"]}](https://www.gutenberg.org/ebooks/{b["book"]})|{b["title"]}|{b["characters"]}|')
 lines+=['',f'Final source-only metadata audit: {len(collisions)} concurrent collision records (FRESHNESS_CLOSE1016). The exact menu hashes, sources, error law, selection,60s caps and success rule were frozen and pushed at 51b9a9c4c before any plant. All old result directories, shared ledgers and other clones remained read-only.','', '## Fresh form-shaped owner gates','', 'The hidden real form follows the1012 uniform192-entry family mix with new1016 seeds. Twenty other entries are sampled from the entire408-entry frozen union and sorted with the truth; identical21-entry sets are supplied to each real parent and its two matched structural nulls. Form prefixes are edited before physical encryption by the1011 law: even plants share one opening error at0or1; odd plants have one private error per body, preserving forks. Book text fills other positions with disclosed opening/copy conditioning. These are synthetic form-conditioned packets, not nine continuous natural passages.','', 'All outputs for an alphabet seal before its answers are opened. Selection is lexicographic(keyword,naming), without language scoring. At least3/4texts must reach98%; all residuals require the pinned leading-symbol certificate and exact complete legal re-encryption; all248negative calls must exhaust empty. Positive census caps are reported separately from negative caps. The first-plant pricing rule can stop an alphabet without retry.','', '|Alphabet|Verdict|Selected correct characters|Plant recoveries|Negative calls / empty / keys / caps|Null calls / keys / caps|All caps|','|---|---|---|---:|---|---|---:|']
 prices=[]
 for a in gate['arms']:
  gs=a.get('grades',[]);chars=', '.join(str(g['correct'])+'/1027'if g['selected_call']else'unrun/no selected output'for g in gs)
  lines.append(f'|A{a["A"]}|{a["status"]}|{chars}|{a.get("plant_passes",0)}/4|{a.get("negative_calls",0)} / {a.get("negative_empty",0)} / {a.get("negative_keys",0)} / {a.get("negative_caps",0)}|{a.get("null_calls",0)} / {a.get("null_keys",0)} / {a.get("null_caps",0)}|{a.get("all_caps",0)}|')
  price=read(R/f'PRICE_A{a["A"]}_1016.json');prices+=['',f'A{a["A"]} pricing receipt: `{canon(price)}`.']
 lines+=prices
 lines+=['', 'All five selected gate texts were exact: no residual equivalence certificate was needed. The English gate completed252calls with4/4exact and248/248negative exhaustive empty. Finnish stopped after 8 calls because its estimated252-call cost exceeded30machine minutes; its one recovered truth was exact but capped at60s with one key, seven submitted negatives exhausted empty, 244 calls remained unrun, and no matched-null call ran. This is a failed/incomplete gate, not cipher-family exclusion. No Finnish Eye input is consumed by a consumer in this task.','', '## Null-first English Eye sweep','', '|Alphabet|Status|Null calls / keys / caps|Eye calls / keys / caps|Complete menu|','|---|---|---|---|---|']
 for a in eye['arms']:lines.append(f'|A{a["A"]}|{a["status"]}|{a["null_calls"]} / {a["null_keys"]} / {a["null_caps"]}|{a["eye_calls"]} / {a["eye_keys"]} / {a["eye_caps"]}|{a.get("complete",False)}|')
 lines+=['', 'Only the passed alphabet is admitted. The published packet is read once and authenticated to933 SHA b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08, then c0 is dropped and all nine bodies reset. Four Eye-parent904/759nulls use1016900000+4j+i seeds; every full408-entry null sweep must exhaust empty before the unchanged408-entry Eye union runs once. EYE_DISPOSITION1016 independently records zero Finnish calls; the campaign file originally persisted only its admitted arm. The40minute allowance includes null construction/certification and all calls. Exact unstarted/capped ranks are in REQUEST_DRAFT_1016; no unfinished or capped range counts empty. A27 v3 equations and the pinned1014 Finnish transliteration counterpart are preserved; no key means no language-score projection is offered as plaintext.','', '## Relation-level pilot (new1434)','',f'Status: {disp["status"]}. The budget condition was checked after the Eye stage. The exact lazy A4 consumer was copied and extended with unspecified letters, explicit36pairwise fork inequalities and the transported-reader equality r(y)=F_y F_x^-1 r(x) at the E1/W1 return. It leaves positions24..27 of both E1/W1 and the six-letter third-primary field (body2positions24..29) free:14expanded unknown positions. All other188-shape constraints are exact. Full729/900keywords,83-card bijection and complete latent-body validation remain. This pilot has no owner-gate or Eye authorization.']
 if power:
  finite=read(R/'RELATION_FINITE1016.json');lines+=['', 'All12reduced instances agree on complete key sets against all4keywords ×720namings, using an independent physical-card oracle. All3faults are caught: missing reset, copied-letter return, reversed composition.','', 'Two plants per alphabet use the1012development power books. To exercise a genuine postfork return, the supplied synthetic key conditions the four unspecified E1/W1letters to have four unequal ciphertext outputs followed by equality at28. This is disclosed development conditioning, not a fresh owner gate or an assertion about natural source frequency. Twenty genuinely different effective guesses are sampled from the frozen menu; guesses identical after freeing fields are not false alternatives. Outputs seal before grading; the300s limit is per call.','', '|Alphabet|Book|Correct /1027|Truth keys / seconds|Wrong calls / keys / caps|All caps|Power success|','|---|---:|---:|---|---|---:|---|']
  for a in power['arms']:
   for g in a['plants']:lines.append(f'|A{a["A"]}|{g["book"]}|{g["correct"]}|{g["truth_keys"]} / {g["truth_seconds"]:.3f}|{g["wrong_calls"]} / {g["wrong_keys"]} / {g["wrong_caps"]}|{g["all_caps"]}|{g["success"]}|')
  lines+=['', 'The explicit return equation is mathematically implied once a complete legal naming has bound both emitted readers; its presence here supplies a correctness constraint, not new independent cipher evidence. Pricing concerns this implementation and conditioning only. Any power cap remains UNKNOWN; nothing is frozen for the eyes.']
 else:lines+=['', 'Design-only disposition: '+canon(disp)]
 lines+=['', '## Separate recount, preservation and budget','',f'Independent recount: {rec["native_calls"]} tolerant native calls, {rec["all_witnesses_reencrypted"]} complete witnesses, {rec["characters_reencrypted"]} planted/selected characters physically re-encrypted, {rec["nulls_regenerated_and_certified"]} structural nulls deterministically rebuilt and recertified. Relation recount: {canon(rel)}. Every call verdict is parsed separately from raw output; every returned full-size key is independently decoded and re-encrypted. Historical pins and original menus are unchanged.','',f'At closeout: {elapsed_seconds/60:.3f} awake minutes; {machine/60:.3f} conservative machine minutes including a120second helper-overlap charge, inside220with20reserved for closeout and the240awake cap. At most two workers; all research binaries run serially. No helper remains after completion. Only the requested Git repository pushes were made. No private fixture, game, saves, login, outside contact, system/power setting, event logs or other-process intervention was used. No1013/1015result table, witness or Eye output was read. No new cipher SIGNAL or Tier2 promotion.','', 'Stage checkpoints: '+', '.join(z['commit']+' ('+z['subject']+')'for z in stages)+'. Final closeout commit is the git commit containing this report.']
 next_task='Develop an early transported-reader feasibility bound for the relation consumer and test it on fresh synthetic form plants.'
 if power and any(a['A']==30 and a['successes']==2 for a in power['arms']):next_task='Run a fresh Finnish owner gate for the relation-level form consumer with four unused books and matched structural nulls.'
 lines+=['', 'NEXT: '+next_task];(ROOT/'notes/TOLERANT_FORMS_20261104.md').write_text(readable_spacing('\n'.join(lines)+'\n'))
 pending=['The frozen one-error English form gate passed four exact plants and admitted one null-first Eye sweep; '+('no readable Eye text appeared.'if not readable else'a readable candidate is preserved in the report.'),'The Finnish gate stopped on its frozen pricing rule, and the relation consumer remains development-only.','', '|Date/Tier/Step|Hypothesis|Controls|Result|','|---|---|---|---|']
 for a in gate['arms']:
  ey=next((z for z in eye['arms']if z['A']==a['A']),{});pending.append(f'|2026-11-04/Tier1/1016-A{a["A"]}|Frozen1012form union under1011one-error A4/188 consumer.|Fresh4book plants;20wrong+2nulls perplant;60s;null-first actual menu.|{a["status"]}; plants{a.get("plant_passes",0)}/4; negative keys/caps{a.get("negative_keys",0)}/{a.get("negative_caps",0)}; total physical caps {a.get("all_caps",0)}; Eye/null calls{ey.get("eye_calls",0)}/{ey.get("null_calls",0)},keys{ey.get("eye_keys",0)}/{ey.get("null_keys",0)},caps{ey.get("eye_caps",0)}/{ey.get("null_caps",0)}; no family exclusion.|')
 pending.append(f'|2026-11-04/Tier1/1016-new1434|Relation-level A4 form consumer frees14letters and enforces transported readers/forks.|12complete reduced oracles,3faults;2development plants/A ifbudget.|{disp["status"]}; EN 1/2 exact (one 300 s truth cap), FI 2/2 exact; 80 wrong entries empty, no capped wrong entries; development only; no Eye freeze/gate credit.|');pending+=['','[Report](../TOLERANT_FORMS_20261104.md). Compact receipts: results/tolerant_forms_1016_20261104/.','', 'NEXT: '+next_task];(ROOT/'notes/pending/step1016_IDEAS_ROWS.md').write_text(readable_spacing('\n'.join(pending)+'\n'))
 n=manifest();clock('stage5_close_ready',generated_files=n,conservative_machine_minutes=(elapsed()+120)/60)
if __name__=='__main__':main()
