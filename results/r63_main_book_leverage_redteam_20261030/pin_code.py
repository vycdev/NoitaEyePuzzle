import census as c, subprocess, hashlib, json
c.stamp('code_pin_before');p=json.load(open(c.D/'BOOK_PROVENANCE.json'));entries=[]
for f in (c.ROOT/'worker621.cjs',c.ROOT/'reused611/vendor/results/marathon31_delayed_commit_20261030/source.cjs',c.ROOT/'reused611/vendor/scripts/repetition_structure_20261029.cjs'):
 rel=f.relative_to(c.ROOT.parent.parent);z=subprocess.check_output(['git','show','HEAD:'+str(rel)],cwd=c.D.parents[1]);raw=f.read_bytes();assert z==raw;entries.append({'path':str(rel),'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw),'compared_to':'lane11 HEAD tracked content'})
p['source_code_committed_identity']=entries;c.put(c.D/'BOOK_PROVENANCE.json',p);c.stamp('code_pin_checkpoint');print('source code HEAD identity PASS')
