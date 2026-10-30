import anatomy672 as a,hashlib,json

def run():
 a.stamp('manifest_start');rows=[]
 for p in sorted(a.G.rglob('*')):
  if not p.is_file():continue
  h=hashlib.sha256()
  with p.open('rb') as f:
   for b in iter(lambda:f.read(1048576),b''):h.update(b)
  rows.append({'path':str(p.relative_to(a.D)),'bytes':p.stat().st_size,'sha256':h.hexdigest()})
 a.save(a.D/'GENERATED_MANIFEST.json',{'files':rows,'total_files':len(rows),'total_bytes':sum(x['bytes'] for x in rows),'scope':'Task-owned ignored bulk, copied factory and public inputs; no Eye data.'});a.stamp('manifest_end',files=len(rows));print('manifest',len(rows),'files')
if __name__=='__main__':run()
