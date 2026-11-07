"""Reconstruct all 18 final source witnesses from compact public-book recipes.

This rebuilds certified witnesses, not a new search or a recovery trial.
No Eye artifact is accessed. Natural recipes contain keys/window coordinates,
not plaintext or ciphertext dumps. Free recipes are deterministic seed laws.
"""
from sd1151_sourcesat import *
from sd1151_reference import verify
import sd1151_free as free
import shutil

def freeze():
 local={x['id']:x for x in read(R/'SOURCE_REPLAYABLE_WITNESSES1151.json')['rows']};rows=[]
 for x in read(R/'SOURCESAT1151.json')['rows']:
  if x['G_FREE']['verdict']!='WITNESS':continue
  field='G_NAT' if x['G_NAT']['verdict']=='WITNESS' else 'G_FREE';a=x[field]['artifact'];z=read(ROOT/a['path']);n=x['id']
  row=dict(id=n,expected_sha256=a['sha256'],expected_bytes=a['bytes'])
  if field=='G_NAT':row.update(method='PUBLIC_VERBATIM_WINDOWS',template={k:v for k,v in z.items() if k not in ('plaintext','ciphertext')})
  elif n in local:row.update(method='NODE_TEMPERATURE',seed=local[n]['seed'],nodes=local[n]['nodes'])
  else:row.update(method='FREE_RANDOM',seed=1151061000,trials=x['G_FREE']['trials'])
  rows.append(row)
 write(R/'RECONSTRUCTION_RECIPES1151.json',dict(rows=rows,public_books=read(R/'SOURCES1151.json')['books'],qualification='Final source-witness reconstruction recipes only. Natural keys and disclosed verbatim window coordinates are compact synthetic inputs, not plaintext/ciphertext bulk. Search timings/prototype trajectories are not reconstructed. No new gate credit or Eye run.'))

def main():
 training();outdir=G/'reconstructed';rows=[]
 for r in read(R/'RECONSTRUCTION_RECIPES1151.json')['rows']:
  n=r['id'];path=outdir/f'{n}.json'
  if r['method']=='PUBLIC_VERBATIM_WINDOWS':
   z=copy.deepcopy(r['template']);pt=[[None]*v for v in L];books={}
   for w in z['windows']:
    if w['book'] not in books:books[w['book']]=[ABC.index(c) for c in (G/f"books/PG{w['book']}.txt").read_text()[:BOOK_CHARS]]
    pt[w['body']][w['start']:w['start']+w['length']]=books[w['book']][w['offset']:w['offset']+w['length']]
   assert all(a is not None for rr in pt for a in rr);z['plaintext']=pt;z['ciphertext']=encode(n,z['key'],pt);verify(z);write(path,z)
  elif r['method']=='NODE_TEMPERATURE':
   result=free.free_local(n,seconds=60,seed=r['seed'],node_cap=r['nodes'],outfile=path);assert result['verdict']=='WITNESS'
  else:
   previous=free.G
   try:
    free.G=outdir;result=free.free_random(n,seconds=60,seed=r['seed']);assert result['verdict']=='WITNESS' and result['trials']==r['trials']
    shutil.copyfile(ROOT/result['artifact']['path'],path)
   finally:free.G=previous
  q=pin(path);assert q['sha256']==r['expected_sha256'] and q['bytes']==r['expected_bytes'];rows.append(dict(id=n,method=r['method'],artifact=q,bitwise=True))
 write(R/'RECONSTRUCTION_REPLAY1151.json',dict(status='PASS',rows=rows,final_free_witnesses=18,final_natural_witnesses=10,Eye_access=False,command=PY+' scripts/sd1151_reconstruct.py'))

if __name__=='__main__':
 if '--freeze-recipes' in sys.argv:freeze()
 main()
