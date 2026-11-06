"""Independent physical card replay and synthetic source/null seed receipts."""
from op1099_common import *

def parse_packet(path):
 vals=iter(map(int,Path(path).read_text().split()));n,A,K,unknown=[next(vals)for _ in range(4)];bank=[next(vals)for _ in range(A)];hm=[next(vals)for _ in range(A)];actions=[[next(vals)for _ in range(n)]for _ in range(K)];ct=[[next(vals)for _ in range(next(vals))]for _ in range(next(vals))];supplied=next(vals);inverse=[next(vals)for _ in range(n)]if supplied else None;assert list(vals)==[]
 return n,A,K,unknown,bank,hm,actions,ct,inverse

def physical(w,n,A,K,unknown,bank,hm,actions,ct,inverse,crib):
 initial=w['naming'];h=w['classmap'];assert sorted(initial)==list(range(n))and len(h)==A and all(0<=c<K for c in h)
 assert unknown or h==hm
 if inverse is not None:assert all(initial[inverse[g]]==g for g in range(n))
 assert len(w['text'])==len(ct);count=0
 for bi,row in enumerate(ct):
  cards=initial[:];decoded=[];encrypted=[]
  for t,g in enumerate(row):
   matches=[a for a in range(A)if cards[bank[a]]==g];assert len(matches)==1;a=matches[0]
   decoded.append(a);encrypted.append(cards[bank[a]])
   old=cards[:]
   for site in range(n):cards[site]=old[actions[h[a]][site]]
  assert decoded==w['text'][bi]and encrypted==row
  if crib is not None:assert decoded[:len(crib[bi])]==crib[bi]
  count+=len(row)
 return count

def recount():
 clock('stage5_recount_before');calls=[json.loads(s)for s in(G/'calls.jsonl').read_text().splitlines()];stats=collections.Counter();rows=[]
 for c in calls:
  for k in ['input','output','crib']:assert sha(ROOT/c[k]['path'])==c[k]['sha256']
  vals=parse_packet(ROOT/c['input']['path']);meta=read(ROOT/c['crib']['path']);o=read(ROOT/c['output']['path']);assert c['status']==o['status']and c['classes']==len(o['witnesses'])
  seen=set();nc=0
  for w in o['witnesses']:
   text=tuple(map(tuple,w['text']));assert text not in seen;seen.add(text);nc+=physical(w,*vals,meta['crib']);stats['witnesses']+=1
  stats['characters']+=nc;stats['calls']+=1;stats['EMPTY']+=o['status']=='COMPLETE'and not o['witnesses'];stats['capped']+=o['status'].startswith('UNRESOLVED');stats['legal_complete_calls']+=o['status']=='COMPLETE'and bool(o['witnesses']);stats['SAT_calls']+=o['status']=='SAT'
  final=G/f'outputs/final_{c["label"]}.json'
  if final.exists():
   f=read(final);assert f['classes']==len(o['witnesses'])
   if o['status'].startswith('UNRESOLVED'):assert f['selected']is None and f['status']=='UNRESOLVED'
  rows.append(dict(label=c['label'],status=o['status'],witnesses=len(o['witnesses']),characters=nc,input_sha256=c['input']['sha256'],output_sha256=c['output']['sha256']))
 for r in read(R/'REDUCED_CONTROLS1099.json')['rows']:
  x=read(ROOT/r['artifact']['path']);actual=set()
  for z in x['leaves']:
   o=read(ROOT/z['call']['output']['path']);assert o['status']=='COMPLETE';actual.update(tuple(map(tuple,w['text']))for w in o['witnesses'])
  assert actual=={tuple(map(tuple,p))for p in x['expected']}
 detail=G/'RECOUNT_DETAILS1099.json';write(detail,rows)
 write(R/'RECOUNT1099.json',dict(status='PASS',counts=dict(stats),reduced729_leaf_union_rechecks=2,details=pin(detail),method='Separate literal card arrays decode by bank membership and simultaneously move all cards from serialized actions; verify naming permutation, classmap, all supplied-key constraints, every crib, every emitted plaintext and exact ciphertext. Full-size EMPTY proof statuses recounted, not independently resolved.'))
 clock('stage5_recount_complete',**dict(stats))

def compact_clock():
 # Preserve all original timing bytes; keep only stage checkpoints in compact receipts.
 p=R/'CLOCK1099.jsonl';lines=p.read_text().splitlines();dest=G/f'CLOCK_ARCHIVE_{len(list(G.glob("CLOCK_ARCHIVE_*.jsonl"))):02d}.jsonl';dest.write_text(''.join(s+'\n'for s in lines));stages=[s for s in lines if json.loads(s)['stage']not in ['call_before','call_after']];p.write_text(''.join(s+'\n'for s in stages))
 archives=sorted(G.glob('CLOCK_ARCHIVE_*.jsonl'));archived_calls=sum(json.loads(line)['stage']in ['call_before','call_after']for v in archives for line in v.read_text().splitlines());later=G/'CLOCK_CALLS_AFTER_PAIR1099.jsonl'
 write(R/'CLOCK_INDEX1099.json',dict(all_clock_archives=[pin(v)for v in archives],stage_records=len(stages),archived_call_records=archived_calls,after_pair_call_clock=pin(later)if later.exists()else None,scope='All elapsed time charged on nonsleepingMac. Two numerical workers maximum, one solver/librarythread each; independent administrative/source steps may overlap.'))


def local_recount():
 clock('stage5_local_recount_before');rows=[json.loads(s)for s in(G/'local_checks.jsonl').read_text().splitlines()];counts=collections.Counter();proofs=0
 for z in rows:
  counts[z['status']]+=1;counts[z['mechanism']]+=1
  match=re.match(r'local([01])_(plant|null)_r[59]_',z['label'])
  if match:x=read(G/f'inputs/pilot{match[1]}_{match[2]}.json')
  else:
   match=re.match(r'local_(?:control|full_witness)([78])_',z['label']);assert match,z['label'];x=read(G/f'local_controls/oracle{match[1]}.json')
  m=x['recipe'];ct=x['ciphertext'];entries={};expected_crib=[z['values'][:min(lim,len(z['values']))]for lim in z['shape']]
  if z['call']is not None:
   c=z['call'];o=read(ROOT/c['output']['path']);aux=read(ROOT/c['crib']['path']);vals=parse_packet(ROOT/c['input']['path']);n,A,K,unknown,bank,hm,actions,packet,inverse=vals
   assert [n,A,bank,actions]==[m['n'],m['A'],m['bank'],m['actions']]
   assert packet==[row[:z['window']]for row in ct]and aux['crib']==expected_crib and inverse is None
   expected='EMPTY'if o['status']=='COMPLETE'and not o['witnesses']else'LOCAL_SAT'if o['witnesses']else'UNRESOLVED';assert z['status']==expected
   if expected=='UNRESOLVED':assert o['status'].startswith('UNRESOLVED')
   continue

  for b,lim in enumerate(z['shape']):
   origin=list(range(m['n']))
   for t,a in enumerate(z['values'][:lim]):
    entries[(b,t)]=dict(body=b,offset=t,letter=a,site=origin[m['bank'][a]],glyph=ct[b][t]);origin=[origin[j]for j in m['actions'][a%2]]
  proof=z['proof'];u=proof['first'];v=proof['second'];assert entries[(u['body'],u['offset'])]==u and entries[(v['body'],v['offset'])]==v
  if proof['kind']=='one_site_two_glyphs':assert u['site']==v['site']and u['glyph']!=v['glyph']
  else:assert proof['kind']=='one_glyph_two_sites'and u['glyph']==v['glyph']and u['site']!=v['site']
  assert z['status']=='EMPTY';proofs+=1
 write(R/'LOCAL_RECOUNT1099.json',dict(status='PASS',checks=len(rows),counts=dict(counts),independent_prefix_collision_proofs=proofs,method='Verify every local call uses the frozen parent window, intended crib, public actions and correct SAT/EMPTY/cap mapping. Recompute origin sites independently from literal public actions, verify both recorded coordinates and the injective-naming contradiction. Circuit SATwitnesses independently reencrypted by RECOUNT1099; CP EMPTY statuses are recounted from seals.'))
 clock('stage5_local_recount_complete',checks=len(rows),proofs=proofs)

def manifest():
 clock('stage5_manifest_before');idx=G/'GENERATED_INDEX1099.jsonl';rows=[pin(p)for p in sorted(G.rglob('*'))if p.is_file()and p!=idx]
 idx.write_text(''.join(canon(r)+'\n'for r in rows))
 import importlib.metadata
 write(R/'GENERATED_MANIFEST1099.json',dict(root=str(G.relative_to(ROOT)),files=len(rows),bytes=sum(r['bytes']for r in rows),index=pin(idx),dependencies=dict(python=sys.version,ortools=importlib.metadata.version('ortools'),numpy=importlib.metadata.version('numpy'),threads_per_worker=1,workers_max=2,installed_packages=False),regenerate_inputs='/Users/vycdev/eyeloop/venv/bin/python scripts/op1099_regenerate.py --offline; verifies exact four frozen synthetic input hashes, fetches only pinned public books if missing, generates no gate plants, never reads Eye.',commands=['op1099_stage0.py','op1099_leaf.py','op1099_controls.py reduced','op1099_controls.py full','op1099_selectcheck.py','op1099_measure.py prepare','op1099_measure.py measure','op1099_pilot.py freeze','op1099_pilot.py run 0','op1099_pilot.py run 1','op1099_pilot.py grade','op1099_local_controls.py','op1099_local_pilot.py freeze','op1099_local_pilot.py run 0','op1099_local_pilot.py run 1','op1099_local_pilot.py grade','op1099_regenerate.py','op1099_recount.py local_recount','op1099_recount.py recount'],replay_limits='Do not rerun freshness or source reservations when reproducing prior plants. Exact ciphertext/source/null bytes replay; timing-bearing solver output hashes are execution seals, not deterministic timing predictions. All task writes and caches remain under this repository.'))
 clock('stage5_manifest_complete',files=len(rows))
if __name__=='__main__':globals()[sys.argv[1]]()
