"""Independent literal deck replay, journal recount and source seed replay."""
from ot1096_common import *

def replay(w,m,ct,crib):
 n=m['n'];deck0=w['naming'];h=w['classmap'];pt=w['text']
 assert sorted(deck0)==list(range(n))and len(h)==m['A']
 assert len(pt)==len(ct)
 count=0
 for b,(row,out)in enumerate(zip(pt,ct)):
  assert len(row)==len(out)
  if crib is not None:assert row[:len(crib[b])]==crib[b]
  cards=deck0[:]
  for a,g in zip(row,out):
   assert 0<=a<m['A']and cards[m['bank'][a]]==g
   # Simultaneously move every actual card, with no rotating-frame formula.
   prev=cards[:];cards=[prev[x]for x in m['actions'][h[a]]];count+=1
 return count

def recount():
 clock('stage5_recount_before');journal=[json.loads(s)for s in(G/'calls.jsonl').read_text().splitlines()]
 archives={r['original']['sha256']:r['archived']for r in read(R/'REPAIR1096.json').get('pre_repair_output_archives',[])if r['byte_exact']}
 stats=collections.Counter();labels=collections.Counter();groups=collections.Counter();rows=[]
 for c in journal:
  labels[c['label']]+=1
  for k in ['input','crib']:assert sha(ROOT/c[k]['path'])==c[k]['sha256'],(c['label'],k)
  output=c['output'];p=ROOT/output['path']
  if sha(p)!=output['sha256']:p=ROOT/archives[output['sha256']]['path'];stats['archived_pre_repair_outputs']+=1
  assert sha(p)==output['sha256']
  o=read(p);aux=read(ROOT/c['crib']['path']);m=aux['recipe'];crib=aux['crib']
  vals=list(map(int,(ROOT/c['input']['path']).read_text().split()));pos=0
  def take(n):
   nonlocal pos
   r=vals[pos:pos+n];pos+=n;assert len(r)==n;return r
  n,A,K,unknown=take(4);bank=take(A);hm=take(A);actions=[take(n)for _ in range(K)];B=take(1)[0];ct=[]
  for b in range(B):ct.append(take(take(1)[0]))
  supplied_flag=take(1)[0];inverse=take(n)if supplied_flag else None;assert pos==len(vals)
  assert [n,A,bank,actions]==[m['n'],m['A'],m['bank'],m['actions']]
  assert c['status']==o['status']and c['classes']==len(o['witnesses'])
  for w in o['witnesses']:
   if not unknown:assert w['classmap']==hm
   if supplied_flag:assert [w['naming'].index(g)for g in range(n)]==inverse
   stats['reencrypted_characters']+=replay(w,m,ct,crib);stats['witnesses']+=1
  stats['calls']+=1;stats['empty']+=o['status']=='COMPLETE'and not o['witnesses'];stats['unresolved']+=o['status'].startswith('UNRESOLVED');stats['sat_calls']+=o['status']=='SAT'
  group='pilot'if c['label'].startswith('pilot')else'anatomy'if c['label'].startswith('anatomy')else'reduced'if c['label'].startswith('reduced')else'full_control'
  groups[group]+=1
  rows.append(dict(label=c['label'],status=o['status'],witnesses=len(o['witnesses']),characters=sum(len(r)for w in o['witnesses']for r in w['text']),input_sha256=c['input']['sha256'],output_sha256=output['sha256']))
 p=G/'RECOUNT_DETAILS1096.json';write(p,dict(rows=rows))
 write(R/'RECOUNT1096.json',dict(status='PASS',counts=dict(stats),by_group=dict(groups),duplicate_labels={k:v for k,v in labels.items()if v>1},duplicate_reason='Only full0positive control repeated after the one control-fixture repair. Its original output bytes were reconstructed exactly and SHA-verified into a separate immutable archive; both journal calls counted.',details=pin(p),empty_scope='Full-size EMPTY statuses recounted from sealed circuit outputs, not independently re-solved. Every emitted witness physically replayed, every crib checked.'))
 clock('stage5_recount_complete',**dict(stats))

def seed_replay():
 clock('stage5_seed_replay_before')
 from ot1096_source import source_join
 from ot1096_models import recipe,classes,encode
 cases=read(ROOT/'results/cribdeck_1089_20261106/REFUTATION_FREEZE1089.json')['cases'];books=read(ROOT/'results/cribdeck_1089_20261106/SOURCE_development1089.json')['books'];rows=[]
 for c in [c for c in cases if c['recipe']=='PORT10']:
  a=read(ROOT/c['plant']['path']);b=next(b for b in books if b['book']==a['book']);path=ROOT/b['normalized']['path'];assert sha(path)==b['normalized']['sha256']
  m=recipe('PORT10');h=classes(m,a['seed']);sigma=list(range(83));random.Random(a['seed']+3000).shuffle(sigma)
  pt,prov,copies=source_join(m,a['seed'],path.read_text(),h)
  assert pt==a['plaintext']and canon(prov)==canon(a['provenance'])and canon(copies)==canon(a['copies'])and sigma==a['naming']and h==a['classmap']and encode(m,pt,sigma,h)==a['ciphertext']
  replay(dict(text=pt,naming=sigma,classmap=h),m,a['ciphertext'],None)
  rows.append(dict(case=c['i'],seed=a['seed'],book=a['book'],characters=sum(map(len,pt)),source=pin(path),plaintext_key_packet_replay=True))
 write(R/'SEED_REPLAY1096.json',dict(status='PASS',rows=rows,no_fresh_gate_plants_generated=True));clock('stage5_seed_replay_complete',cases=len(rows))

def manifest():
 clock('stage5_manifest_before');paths=sorted(p for p in G.rglob('*')if p.is_file()and '.git'not in p.parts)
 idx=G/'GENERATED_INDEX1096.jsonl';rows=[pin(p)for p in paths if p!=idx]
 idx.write_text(''.join(canon(r)+'\n'for r in rows))
 import importlib.metadata
 write(R/'GENERATED_MANIFEST1096.json',dict(root=str(G.relative_to(ROOT)),files=len(rows),bytes=sum(r['bytes']for r in rows),index=pin(idx),by_top=collections.Counter(Path(r['path']).relative_to(G.relative_to(ROOT)).parts[0]for r in rows),dependencies=dict(python=sys.version,ortools=importlib.metadata.version('ortools'),library_threads=1,new_packages_installed=False),regenerate_frozen_packets='/Users/vycdev/eyeloop/venv/bin/python scripts/ot1096_regenerate.py',reproduce_tree_calls=['/Users/vycdev/eyeloop/venv/bin/python scripts/ot1096_controls.py reduced','/Users/vycdev/eyeloop/venv/bin/python scripts/ot1096_controls.py full','/Users/vycdev/eyeloop/venv/bin/python scripts/ot1096_pilot.py run 0','/Users/vycdev/eyeloop/venv/bin/python scripts/ot1096_pilot.py run 1'],original_campaign_commands=['scripts/ot1096_stage0.py','scripts/ot1096_controls.py reduced','scripts/ot1096_controls.py full','scripts/ot1096_controls.py freeze','scripts/ot1096_pilot.py prepare','scripts/ot1096_pilot.py run 0','scripts/ot1096_pilot.py run 1','scripts/ot1096_anatomy.py freeze','scripts/ot1096_anatomy.py run 0','scripts/ot1096_anatomy.py run 1','scripts/ot1096_pilot.py grade','scripts/ot1096_recount.py recount','scripts/ot1096_recount.py seed_replay','scripts/ot1096_recount.py manifest'],replay_limit='Keep frozen committed metadata; do not re-audit freshness or overwrite historical receipts to regenerate inputs. Regenerate.py rebuilds packets and exposed answers under owned paths, verifies packet bytes against frozen seals, and restores missing owned inputs. Timing-bearing output hashes are execution receipts, not deterministic promises. Tree run reuses owned state by default; remove/move only owned generated state to restart. The one-off control-fixture repair and its original byte-exact output archive are separately preserved.'))
 clock('stage5_manifest_complete',files=len(rows))

if __name__=='__main__':globals()[sys.argv[1]]()
