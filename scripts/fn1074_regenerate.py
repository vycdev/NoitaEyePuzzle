"""Regenerate frozen synthetic plants only; never run an Eye solver."""
from fn1074_common import *
import argparse

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--output',required=True);args=ap.parse_args();dest=(ROOT/args.output).resolve();assert dest.is_relative_to(G)and not dest.exists();dest.mkdir();[(dest/x).mkdir()for x in ['books','inputs','answers','outputs','tmp','cache']]
 import fn1074_sources as src,fn1074_model as primary,fn1074_nulls as null,fn1074_deferred_model as deferred
 src.G=dest;null.G=dest;deferred.G=dest
 for name,sources in [('null947.dylib',['cl1030_null_kernel.cpp','cl1030_null_detect.cpp']),('independent.dylib',['rt1065_native.cpp'])]:
  subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',*[str(ROOT/'scripts'/s)for s in sources],'-o',str(dest/name)],check=True)
 rows=read(R/'SOURCES1074.json')['rows']+read(R/'DEFERRED_SOURCES1074.json')['rows'];bybook={r['book']:r for r in rows if r['status']=='PASS'}
 entries=[]
 for tag in ['FREE_PILOT','AFFINE_PILOT','AFFINE_GATE','AFFINE_WEAVEGATE','DEFERRED_PILOT','DEFERRED_GATE']:
  p=R/f'{tag}_INPUT1074.json'
  if p.exists():entries.extend((tag,e)for e in read(p)['entries'])
 for book in sorted({e['book']for _,e in entries}):
  row=bybook[book];p=ROOT/row['normalized']['path'];out=dest/f'books/A27_{book}.txt'
  if p.exists():assert sha(p)==row['normalized']['sha256'];shutil.copyfile(p,out)
  else:
   raw=urllib.request.urlopen(row['url'],timeout=40).read();assert hashlib.sha256(raw).hexdigest()==row['raw']['sha256'];text=raw.decode('utf-8-sig');a=re.search(r'\*\*\* START OF .*?\*\*\*',text);b=re.search(r'\*\*\* END OF .*?\*\*\*',text);assert a and b;text=''.join(c for c in unicodedata.normalize('NFKD',text[a.end():b.start()].lower())if not unicodedata.combining(c));out.write_text(' '.join(re.sub('[^a-z]+',' ',text).split()));assert sha(out)==row['normalized']['sha256']
 checks=[]
 for tag,e in entries:
  clock('synthetic_replay_before',phase=tag,model=e['model'],case=e['case']);seed=e['seed'];rng=random.Random(seed+100000);mod=deferred if tag.startswith('DEFERRED')else primary;K=mod.sizes(e['model'])[0];key=[rng.randrange(K),rng.randrange(K),rng.randrange(83)]
  if tag.startswith('DEFERRED'):
   pt,ct,source,facts=deferred.makeplant(e['model'],key,e['book'],seed);answer=dict(key=key,plaintext=pt,source=source);nullseed=seed+200000
  else:
   nr=random.Random(seed+200000)
   if tag.startswith('FREE'):naming=list(range(83));nr.shuffle(naming);affine=None
   else:
    aa=nr.randrange(1,83);bb=nr.randrange(83);naming=[(aa*j+bb)%83 for j in range(83)];affine=[aa,bb]
   pt,rank,source,facts=src.makeplant(e['model'],key,e['book'],seed);ct=[[naming[x]for x in row]for row in rank];answer=dict(key=key,naming=naming,affine=affine,plaintext=pt,source=source);nullseed=seed+300000
  child,cert=null.make_null(ct,nullseed)
  for field,obj in [('input',dict(ciphertext=ct)),('answer',answer),('null',dict(ciphertext=child))]:
   p=dest/field/(Path(e[field]['path']).name);write(p,obj);assert sha(p)==e[field]['sha256'],(tag,e['model'],e['case'],field);checks.append(dict(phase=tag,model=e['model'],case=e['case'],kind=field,sha256=sha(p)))
 write(R/'SEED_REPLAY1074.json',dict(status='PASS',plants=len(entries),files=len(checks),checks=checks,output=str(dest.relative_to(ROOT)),no_eye_solver_run=True));clock('synthetic_replay_complete',files=len(checks));checkpoint('all fresh synthetic packets replay from frozen seeds')
if __name__=='__main__':main()
