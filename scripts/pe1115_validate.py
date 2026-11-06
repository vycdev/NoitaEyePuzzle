"""Independent literal replay, seed regeneration and null-preservation audit."""
from pe1115_sources import *
from pe1115_controls import literal,literal_inverse

def validate():
 clock('stage5_before');pushed(R/'PILOT1115.json');p=read(R/'PILOT1115.json');fr=read(R/'PILOT_FREEZE1115.json');assert p['status']=='PASSEQ_WALL';assert p['Eye_reads']==0
 rows=read(R/'PILOT_OUTPUT_SEAL1115.json')['rows'];assert len(rows)==168 and len({(r['case'],r['kind'],r['member'])for r in rows})==168
 members={m['name']:m for m in read(R/'MEMBERS1115.json')};replay=[];keys=[];supplied_audit=[]
 for c in fr['cases']:
  ans=read(ROOT/c['answer']['path']);reg=plant(ans['member'],c['seed'],c['book']);assert reg==ans,'PLANT_SEED_REPLAY'
  packet=ans['ciphertext'];assert literal(ans['member'],ans['plaintext'],ans['naming'])==packet and literal_inverse(ans['member'],packet,ans['naming'])==ans['plaintext'];keys.append(dict(role='planted_answer',case=c['case'],characters=sum(L)))
  child,cert=strict_null(packet,c['null_seed']);oldchild=read(ROOT/c['null']['path'])['ciphertext'];oldcert=read(ROOT/c['null_certificate']['path']);assert child==oldchild and json.loads(json.dumps(cert))==oldcert,'NULL_SEED_REPLAY'
  hits=independent_detect(packet);actualtree=[(i,j,lcp(packet[i],packet[j]))for i in range(9)for j in range(i+1,9)]
  fixed=[set(range(max(lcp(packet[i],packet[j])for j in range(9)if i!=j)+1))for i in range(9)]
  for b in [0,1]:fixed[b].update(range(49))
  for h in hits:
   for b,t in [(h['i'],h['s']),(h['j'],h['u'])]:fixed[b].update(range(max(0,t-1),min(len(packet[b]),t+h['n']+1)))
  checks=dict(lengths=list(map(len,child))==L,histograms=all(collections.Counter(a)==collections.Counter(b)for a,b in zip(packet,child)),forks=all(lcp(child[i],child[j])==n for i,j,n in actualtree),first49=all(child[b][:49]==packet[b][:49]for b in[0,1]),no_doubles=all(a!=b for row in child for a,b in zip(row,row[1:])),all_detected_spans_and_borders=all(child[b][t]==packet[b][t]for b in range(9)for t in fixed[b]),nonrename=pattern(sum(child,[]))!=pattern(sum(packet,[])),changes_at_least30=sum(a!=b for a,b in zip(sum(child,[]),sum(packet,[])))>=30)
  assert all(checks.values());replay.append(dict(case=c['case'],plant_seed_replay=True,null_seed_replay=True,null_checks=checks,detected=len(hits),fixed_cells=sum(map(len,fixed)),changes=cert['changes']))
  # Supplied-key adjudication after all unknown-key pilot outputs are sealed.
  premise=R/f'PILOT_SUPPLIED_PREMISE_{c["case"]}_1115.json';write(premise,dict(case=c['case'],literal_inverse_unique=True,all_detected_source_copies=copies_hold(ans['plaintext'],hits),false_indices=ans['detector_audit']['false_equal_source_indices'],proof='Independent supplied-key literal inverse is unique and violates at least one imposed detector-span source equality. Therefore the supplied-key strengthened model must be EMPTY. Unrestricted member remains legal via this planted witness.',proved_before_call=True))
  out=solve(ans['member'],packet,hits,cap=20,supplied=ans['naming']);assert out['count_exact']and out['key_count']==0;supplied_audit.append(dict(case=c['case'],conditional_EMPTY=True,premise=pin(premise),seconds=out['seconds']))
  for kind in ['plant','null']:
   these=[r for r in rows if r['case']==c['case']and r['kind']==kind];assert {r['member']for r in these}==set(c['members'])and len(these)==21
   ct=packet if kind=='plant'else child
   for r in these:
    assert sha(ROOT/r['output']['path'])==r['output']['sha256'];out=read(ROOT/r['output']['path']);assert len(out['witnesses'])==r['key_count']and out['count_exact']==r['count_exact']
    for w in out['witnesses']:
     assert literal(members[r['member']],w['text'],w['naming'])==ct and literal_inverse(members[r['member']],ct,w['naming'])==w['text'];keys.append(dict(role='solver',case=c['case'],kind=kind,member=r['member'],characters=sum(L)))
 # Reconstruct every control seed draw without rerunning any solver.
 rng=random.Random(1115010000)
 for i in range(12):
  pt=[[rng.randrange(2)for _ in range(4)]for _ in range(2)];sig=list(range(7));rng.shuffle(sig)
 for i,m in enumerate(read(R/'MEMBERS1115.json')[::100][:4]):
  pt=[[rng.randrange(27)for _ in range(length)]for length in L];pt[1][55:85]=pt[0][40:70];pt[3][60:88]=pt[2][65:93];sig=list(range(83));rng.shuffle(sig);orig=read(G/f'controls/full{i}.json');assert orig['plaintext']==pt and orig['naming']==sig and literal(m,pt,sig)==orig['ciphertext'] and literal_inverse(m,orig['ciphertext'],sig)==pt;keys.append(dict(role='control',case=i,characters=sum(L)))
 stats=dict(calls=len(rows),statuses=dict(collections.Counter(r['status']for r in rows)),exact_empty=sum(r['count_exact']and r['key_count']==0 for r in rows),capped=sum(not r['count_exact']for r in rows),witnesses=sum(r['key_count']for r in rows),branches=sum(r['branches']for r in rows),conflicts=sum(r['conflicts']for r in rows),presolve_only=sum(r['branches']==0 for r in rows),mean_seconds=sum(r['seconds']for r in rows)/len(rows),max_seconds=max(r['seconds']for r in rows))
 assert stats['statuses']==p['status_counts'];write(R/'RECOUNT1115.json',stats)
 anatomy=read(R/'PREMISE_ANATOMY1115.json');errors=[h for row in anatomy['cases']for h in row['errors']]
 write(R/'ANATOMY_RECOUNT1115.json',dict(detected=sum(row['detected']for row in anatomy['cases']),genuine=sum(row['genuine']for row in anatomy['cases']),false_full_spans=len(errors),false_spans_with_exact_copy_core_at_least24=sum(h['longest_exact_copy_core']>=24 for h in errors),false_spans_with_one_source_difference=sum(len(h['different_source_positions'])==1 for h in errors),qualification='Post-seal source audit only; these truth-known cores were never passed to any pilot solver. A new detector-only boundary hypothesis needs fresh controls and plants.'))
 write(R/'VALIDATION1115.json',dict(status='PASS',plant_null_seed_replay=replay,supplied_premise_audit=supplied_audit,literal_reencryption=keys,literal_characters=sum(k['characters']for k in keys),reduced_exhaustive_controls=pin(R/'CONTROLS1115.json'),generated_answer_hashes_match=True,Eye_packet_opened_or_hashed=False,Stage3='NOT_RUN; freeze prerequisite failed',Stage4='NOT_RUN; no census subset or passed fresh gate',all_helpers_joined=True))
 clock('stage5_validation_complete',calls=stats['calls'],literal_characters=sum(k['characters']for k in keys));return stats

def manifest():
 rows=[]
 for f in sorted(G.rglob('*')):
  if f.is_file()and not any(p in ['tmp','cache']for p in f.relative_to(G).parts):rows.append(pin(f))
 write(R/'GENERATED_MANIFEST1115.json',dict(files=rows,total_bytes=sum(r['bytes']for r in rows),regeneration=['python -B scripts/pe1115_stage0.py','python -B scripts/pe1115_controls.py','python -B scripts/pe1115_sources.py','python -B scripts/pe1115_readability.py','python -B scripts/pe1115_pilot.py seal','python -B scripts/pe1115_pilot.py run','python -B scripts/pe1115_validate.py'],qualification='Replay in owned repository paths only. A fresh campaign needs a new start/time budget and fresh source reservation audit. Source and solver packet content are ignored; compact pins, source seeds and exact generator code are committed. Operational tmp/cache are excluded; no Eye content or private input is present.',seeds=read(R/'RESERVATIONS1115.json')['seeds'],environment=dict(python=sys.version,ortools=__import__('ortools').__version__,numpy=np.__version__,max_worker_threads=2,actual_solver_workers=1),Eye_reads=0))
if __name__=='__main__':validate();manifest()
