"""Check packet completeness, identity, source/key coupling and semantic hashes."""
import hashlib,json,sys

def sha(x):return hashlib.sha256(json.dumps(x,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
def validate(source,packets,ids):
 sources={}; keys={};seen=set()
 for line in open(source):
  p=json.loads(line);k=(p['trial'],p['cell']);assert k not in sources;assert sha(p['pt'])==p['source_hash'];assert sha(p['base_key'])==p['base_key_hash'];sources[k]=p
 assert len(sources)==len(ids)*9
 for line in open(packets):
  p=json.loads(line);key=(p['trial'],p['cell'],p['id']);assert key not in seen,'duplicate packet';seen.add(key);source=sources[(p['trial'],p['cell'])]
  assert p['id'] in ('TB3','FA16','SR12','LF4') and p['trial'] in ids
  assert p['pt']==source['pt'] and p['language']==source['language'] and p['book']==source['book']
  assert p['source_hash']==sha(p['pt'])==source['source_hash'] and p['base_key_hash']==source['base_key_hash'] and p['key_hash']==sha(p['key'])
  a=(p['trial'],p['id']);keyhash=p['key_hash'];assert keys.setdefault(a,keyhash)==keyhash
 assert len(seen)==len(ids)*9*4,'missing packet'
 return len(seen)
if __name__=='__main__':print(validate(sys.argv[1],sys.argv[2],json.load(open(sys.argv[3]))))
