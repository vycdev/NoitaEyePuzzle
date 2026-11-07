"""Rehydrate pinned public books and reproduce only owned synthetic packets.

No Eye packet, Eye key, historical Eye answer or protected fixture is opened.
The destination must be a new directory inside generated/zs1167.
"""
from zs1167_inputs import *
import argparse,urllib.request,unicodedata

def main():
 p=argparse.ArgumentParser();p.add_argument('--output',required=True);args=p.parse_args();out=(ROOT/args.output).resolve();assert out.is_relative_to(G) and out!=G and not out.exists();out.mkdir(parents=True)
 books=read(R/'SOURCES1167.json')['books'];byid={b['book']:b for b in books}
 for b in books:
  rp=ROOT/b['raw']['path'];np=ROOT/b['normalized']['path']
  if not rp.exists():rp.parent.mkdir(parents=True,exist_ok=True);rp.write_bytes(urllib.request.urlopen(b['url'],timeout=25).read())
  assert pin(rp)['sha256']==b['raw']['sha256']
  if not np.exists():
   text=rp.read_text(encoding='utf-8-sig');a=re.search(r'\*\*\* START OF .*?\*\*\*',text,re.I);z=re.search(r'\*\*\* END OF .*?\*\*\*',text,re.I);assert a and z;norm=unicodedata.normalize('NFKD',text[a.end():z.start()].lower()).encode('ascii','ignore').decode();np.write_text(re.sub('[^a-z]+',' ',norm).strip())
  assert pin(np)['sha256']==b['normalized']['sha256']
 rows=[]
 for stage in ('ladder','gate'):
  seal=R/f'{stage.upper()}_INPUT_SEAL1167.json'
  if not seal.exists():continue
  for row in read(seal)['rows']:
   seed=row['seed'];book=byid[row['book']];corpus=(ROOT/book['normalized']['path']).read_text();pt,windows=plaintext(seed,corpus);key=draw(seed,row['model']);ct=emit(key,pt);verify(key,pt,ct);null=parent_null(ct,row['null_seed'])
   objects=dict(input=dict(ciphertext=ct),answer=dict(seed=seed,book=book['book'],key=key,plaintext=pt,windows=windows),null=null)
   for kind,obj in objects.items():
    old=row[kind];dst=out/kind/Path(old['path']).name;write(dst,obj);new=pin(dst);assert new['sha256']==old['sha256'] and new['bytes']==old['bytes'];rows.append(dict(kind=kind,seed=seed,model=row['model'],file=new,byte_identical=True))
 write(out/'REPRODUCTION1167.json',dict(status='PASS',files=rows,synthetic_files=len(rows),Eye_content_reads=0));write(R/'REPRODUCTION1167.json',dict(status='PASS',synthetic_files=len(rows),receipt=pin(out/'REPRODUCTION1167.json'),Eye_content_reads=0));print('PASS',len(rows),'byte-identical synthetic files; no Eye input read.',flush=True)
if __name__=='__main__':main()
