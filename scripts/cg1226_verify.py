"""Owned preservation/resource audit and deterministic synthetic seed replay."""
from cg1226_common import *
def replay():
 from cg1226_controls import source_packet,draw,encode,OLD
 from cg1226_matched import matched
 rows=[]
 for f in sorted(R.glob('GATE_FREEZE1226_*.json')):
  freeze=read(f);d=freeze['host'];seed_base=freeze['seed_base']
  if d.get('strict_nonidentity'):
   from cg1226_strict_transport import encode as enc
  else:enc=encode
  for j,lang in enumerate(freeze['plant_languages']):
   seed=seed_base+j;book=[x['book']for x in read(R/'SOURCES1226.json')['books']if x['language']==lang][j//2];pt,prov=source_packet(lang,seed,book=book);key,sigma=draw(seed+900000,d);ct=enc(d,key,sigma,pt);tag='gate_'+d['name']+'_'+str(j);answer=read(G/'answers'/(tag+'.json'));assert pt==answer['plaintext']and prov==answer['provenance']and key==answer['key']and sigma==answer['sigma']and ct==answer['ciphertext'];null=matched(ct,seed+50000)['ciphertext'];ip=G/'inputs'/(tag+'_null.json')
   if ip.exists():assert null==read(ip)['ct']
   else:
    seal=read(R/('GATE_INPUT_SEAL1226_'+d['name']+'.json'));expected=next(x['sha256']for x in seal['inputs']if x['tag']==tag+'_null');assert hashlib.sha256(json.dumps(dict(host=d,ct=null),sort_keys=True).encode()).hexdigest()==expected
   rows.append(dict(tag=tag,plant_replayed=True,null_replayed=True))
 dump('REGENERATION1226',dict(utc=utc(),status='PASS',plant_count=len(rows),rows=rows,Eye_read=False))
def verify():
 clock('final_audit');p=read(R/'PINS1226.json')
 for x in p['pins']:assert pin(ROOT/x['path'])==x
 old_copy=read(ROOT/'results/s2chost_1223_20261109/PINS1223.json')['copyspan']
 for row in old_copy:
  actual=pin(G/'pins'/Path(row['path']).name);assert actual['sha256']==row['sha256']and actual['bytes']==row['bytes']
 for f in R.glob('*FREEZE*.json'):
  x=read(f)
  for key in ['solver','model','root','full_solver','independent','null','readability']:
   y=x.get(key)
   if isinstance(y,dict)and set(['path','sha256','bytes'])<=set(y):assert pin(ROOT/y['path'])==y,(f.name,key)
 events=[json.loads(line)for line in (G/'logs/runtime_CHILDREN1226.jsonl').read_text().splitlines()];active=set();maximum=0
 for e in events:
  if e['action']=='launch':assert e['pid']not in active;active.add(e['pid']);maximum=max(maximum,len(active))
  elif e['action']=='reaped':assert e['pid']in active;active.remove(e['pid'])
 assert not active;assert maximum<=2
 disks=[json.loads(line)for line in (G/'logs/runtime_DISK1226.jsonl').read_text().splitlines()];assert all(x['free_bytes']>=5*1024**3 for x in disks if x['stage'].startswith(('before:','solver_key:')))
 # Compare protected worktree files against the current origin snapshot; this
 # task never stages or edits them, so concurrent lane1 updates remain legal.
 protected=['notes/IDEAS.md','README.md','AGENTS.md','data/research-map.json','research-map.html']
 status=subprocess.check_output(['git','status','--porcelain','--',*protected],text=True);assert not status,status
 dump('FINAL_INTEGRITY1226',dict(utc=utc(),status='PASS',old_pins_preserved=len(p['pins']),frozen_numerical_sources_preserved=True,launches=sum(e['action']=='launch'for e in events),reaped=sum(e['action']=='reaped'for e in events),live_owned_children=0,max_own_children=maximum,num_search_workers=1,thread_environment={k:os.environ[k]for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']},minimum_disk_bytes=min(x['free_bytes']for x in disks),elapsed_seconds=clock('final_complete'),protected_shared_files_untouched=True))
if __name__=='__main__':replay()if len(sys.argv)>1 and sys.argv[1]=='replay'else verify()
