import hashlib,json
import measure690 as m,pilot690 as p
p.clock('repeat_compare_before');v={}
for s in ('644','661'):
 for stem,ext in (('rows','jsonl'),('sample','json')):
  a=m.G/(stem+'_'+s+'.'+ext);b=m.G/(stem+'_pre_rehearsal_fix_'+s+'.'+ext)
  def hashfile(path):
   h=hashlib.sha256()
   with path.open('rb') as f:
    for z in iter(lambda:f.read(1024*1024),b''):h.update(z)
   return h.hexdigest()
  x,y=hashfile(a),hashfile(b);assert x==y;v[s+'/'+stem]={'sha256':x,'bytes':a.stat().st_size,'matches_prior':True}
(m.D/'REPEAT_COMPARISON.json').write_text(json.dumps(v,indent=2,sort_keys=True)+'\n');p.clock('repeat_compare_checkpoint')
