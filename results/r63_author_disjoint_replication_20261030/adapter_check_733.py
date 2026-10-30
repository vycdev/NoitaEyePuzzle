import pathlib,hashlib,json,shutil,subprocess,time,datetime,os
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';O=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/r63_held_out_card_20261030');R=O.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
pins=json.loads((O/'FREEZE_644.json').read_text())['files'];root=G/'adapter_proof';root.mkdir();old=root/'historical';new=root/'adapted';old.mkdir();shutil.copytree(G/'factory',new)
for x in pins:
 p=R/x['path']; assert sha(p)==x['sha256']; dst=old/p.relative_to(O);dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dst)
v='reused611/vendor/';rel=v+'results/fingerprint_catalogue_20261029/PROTOCOL.json'; original=json.loads((old/rel).read_text()); books=original['source']['books']
for b in books:
 src=O/'generated/public'/b['path'];assert sha(src)==b['sha256'] and src.stat().st_size==b['bytes'];
 for dest in (old,new):
  p=dest/'public'/b['path'];p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,p)
# Arrange old books in slots with the same residue mod 3 so one trial selects the same work in either factory.
slots=[books[0],books[1],books[2],books[0],books[1],books[2],books[3],books[4],books[5],books[6],books[7],books[8]]
adapt=json.loads((new/rel).read_text());adapt['source']['books']=slots;(new/rel).write_text(json.dumps(adapt,indent=2)+'\n')
jobs=[]
for oldslot,newslot in [(0,0),(1,1),(2,2),(0,0),(3,6),(4,7),(5,8),(6,9)]:
 start=733001004+36*len(jobs); t=next(i for i in range(start,start+72) if i%9==oldslot and i%12==newslot); jobs.append({'trial':t,'stage':'adapter_precheck','book':books[oldslot]['book']})
(root/'jobs.json').write_text(json.dumps(jobs,indent=2)+'\n')
for name in ('historical','adapted'):
 out=root/(name+'.jsonl');subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'adapter_probe_733.cjs'),str(root/name),str(root/'jobs.json'),str(out)],check=True,env={**os.environ,'UV_THREADPOOL_SIZE':'1'},timeout=600)
a=[json.loads(x) for x in (root/'historical.jsonl').read_text().splitlines()];b=[json.loads(x) for x in (root/'adapted.jsonl').read_text().splitlines()]; mismatches=[]
for x,y in zip(a,b):
 for k in ('source','core','packets'):
  if x[k]!=y[k]:mismatches.append({'trial':x['trial'],'field':k})
receipt={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PASS' if len(a)==len(b)==8 and not mismatches else 'FAIL','jobs':jobs,'full_source_key_core_and_both_ciphertext_packets_equal':not mismatches,'mismatches':mismatches,'details':'Original nine-book factory versus adapted 12-slot factory, old source bytes at congruent selector slots, same eight trial seeds. Namespaces and complete object outputs retained in ignored storage.'}
(D/'ADAPTER_PROOF.json').write_text(json.dumps(receipt,indent=2)+'\n');assert receipt['status']=='PASS';print('ADAPTER PASS',len(a))
