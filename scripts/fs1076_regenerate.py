"""Regenerate sealed synthetic puzzle packets; no Eye input or solver access."""
from fs1076_common import *
import argparse

def replay():
 ap=argparse.ArgumentParser();ap.add_argument('--output',required=True);ap.add_argument('--record-receipt',action='store_true');args=ap.parse_args();dest=(ROOT/args.output).resolve();assert dest.is_relative_to(G)and not dest.exists();dest.mkdir();[(dest/x).mkdir()for x in ['books','inputs','answers','outputs','tmp','cache']]
 import fs1076_sources as src,fs1076_numeric_model as numeric,fs1076_model as primary,fs1076_nulls as null
 src.G=dest;numeric.G=dest;null.G=dest
 for name,sources in [('null947.dylib',['cl1030_null_kernel.cpp','cl1030_null_detect.cpp']),('independent.dylib',['rt1065_native.cpp'])]:subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',*[str(ROOT/'scripts'/s)for s in sources],'-o',str(dest/name)],check=True)
 entries=[]
 bases=[(R,'main'),(R/'numeric','numeric')]
 fi=R/'finnish/cohorts'
 if fi.exists():bases+=sorted((q,'finnish')for q in fi.iterdir()if q.is_dir())
 import fs1076_finnish as finnish
 finnish.G=dest
 for r,kind in bases:
  for phase in ['PILOT','GATE']:
   p=r/f'{phase}_INPUT1076.json'
   if p.exists():entries.extend((kind,phase,e)for e in read(p)['entries'])
 bybook={e['book']:e for e in read(R/'SOURCES1076.json')['rows']if e['status']=='PASS_TITLE_REVIEWED_PROSE'}
 if(R/'finnish/SOURCES1076.json').exists():bybook.update({e['book']:e for e in read(R/'finnish/SOURCES1076.json')['rows']if e['status']=='PASS_TITLE_REVIEWED_PROSE'})
 for b in sorted({e['book']for _,_,e in entries}):
  row=bybook[b];p=ROOT/row['normalized']['path'];out=dest/f'books/{"A30"if row.get("language")=="Finnish"else"A27"}_{b}.txt'
  if p.exists():assert sha(p)==row['normalized']['sha256'];shutil.copyfile(p,out)
  else:
   raw=urllib.request.urlopen(row['url'],timeout=40).read();assert hashlib.sha256(raw).hexdigest()==row['raw']['sha256'];text=raw.decode('utf-8-sig');a=re.search(r'\*\*\* START OF .*?\*\*\*',text);z=re.search(r'\*\*\* END OF .*?\*\*\*',text);assert a and z;text=text[a.end():z.start()].lower()
   if row.get('language')=='Finnish':text=unicodedata.normalize('NFC',text);normal=' '.join(''.join(c if c in 'abcdefghijklmnopqrstuvwxyzäöå 'else' 'for c in text).split())
   else:text=''.join(c for c in unicodedata.normalize('NFKD',text)if not unicodedata.combining(c));normal=' '.join(re.sub('[^a-z]+',' ',text).split())
   out.write_text(normal);assert sha(out)==row['normalized']['sha256']
 checks=[]
 for kind,phase,e in entries:
  seed=e['seed'];mod=numeric if kind=='numeric'else primary;rng=random.Random(seed+100000);K=mod.sizes(e['model'])[0];key=[rng.randrange(K),rng.randrange(K),rng.randrange(83)];naming=list(range(83));random.Random(seed+200000).shuffle(naming);pt,rank,source,facts=(numeric.makeplant if kind=='numeric'else finnish.makeplant if kind=='finnish'else src.makeplant)(e['model'],key,e['book'],seed);ct=[[naming[x]for x in row]for row in rank];answer=dict(key=key,naming=naming,plaintext=pt,source=source);child,cert=null.make_null(ct,seed+300000)
  for field,obj in [('input',dict(ciphertext=ct)),('answer',answer),('null',dict(ciphertext=child))]:
   p=dest/field/(kind+'_'+Path(e[field]['path']).name);write(p,obj);assert sha(p)==e[field]['sha256'],(kind,phase,e['model'],e['case'],field);checks.append(dict(kind=kind,phase=phase,model=e['model'],case=e['case'],field=field,sha256=sha(p)))
 receipt=dict(status='PASS',plants=len(entries),packets=len(checks),checks=checks,output=str(dest.relative_to(ROOT)),no_eye_input_or_solver_access=True)
 write(dest/'REPLAY_RECEIPT.json',receipt)
 if args.record_receipt:write(R/'SEED_REPLAY1076.json',receipt);clock('synthetic_replay_complete',plants=len(entries),packets=len(checks))
 else:print(canon(dict(status='PASS',plants=len(entries),packets=len(checks),receipt=str((dest/'REPLAY_RECEIPT.json').relative_to(ROOT)),historical_files_unchanged=True)))
if __name__=='__main__':replay()
