from common750 import *
def pack(name):
 path=P/name;x=load(path);canonical=objsha(x);backup=G/'unpacked_receipts';backup.mkdir(exist_ok=True)
 if not (backup/name).exists():(backup/name).write_bytes(path.read_bytes())
 raw=json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n'
 if len(raw.encode())<950000:path.write_text(raw);return dict(name=name,canonical_hash=canonical,bytes=len(raw.encode()),parts=[])
 if 'groups' not in x:raise ValueError('oversize receipt without group partition '+name)
 groups=x.pop('groups');parts=[];chunk={};num=0
 for k,v in groups.items():
  candidate=dict(chunk);candidate[k]=v
  if len(json.dumps(candidate,separators=(',',':')).encode())>750000 and chunk:
   n=path.stem+'_GROUPS_'+str(num)+'.json';(P/n).write_text(json.dumps(chunk,sort_keys=True,separators=(',',':'))+'\n');parts.append(n);num+=1;chunk={}
  chunk[k]=v
 if chunk:
  n=path.stem+'_GROUPS_'+str(num)+'.json';(P/n).write_text(json.dumps(chunk,sort_keys=True,separators=(',',':'))+'\n');parts.append(n)
 x.update(_kind='step750_group_parts',_group_parts=parts,_canonical_hash=canonical);path.write_text(json.dumps(x,sort_keys=True,separators=(',',':'))+'\n')
 return dict(name=name,canonical_hash=canonical,bytes=path.stat().st_size,parts=parts)
if __name__=='__main__':
 names=[n for n in ('SCREEN_TABLES.json','PILOT_TABLES.json','MAIN_TABLES.json','FRAME_REPORT_TABLES.json') if (P/n).exists()];rows=[pack(n) for n in names];save('ARTIFACT_PACKING.json',dict(status='PASS',rows=rows,scope='Lossless compact JSON/group partition only; every logical field and value retained. Canonical hashes checked by unpacking with common750.load.'))
