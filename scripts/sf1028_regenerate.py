"""Restore ignored1028puzzle assets only; never rerun a gate or Eye sweep.

Historical manifests, reservations and outputs remain historical. Run in an
empty task generated directory. Every restored dependency must match its pin.
"""
from sf1028_common import *
import urllib.request
PREV=ROOT/'results/skeleton_fields_1026_20261104';PG=PREV/'generated'
def copy_checked(src,dst,expected):
 src=Path(src);dst=Path(dst);assert sha(src)==expected,src;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst);assert sha(dst)==expected

def main():
 assert not list((G/'outputs').glob('*')),'Preserve historical outputs: use an empty task-generated directory.'
 menus=read(PREV/'MENUS1026.json');prior=read(PREV/'PINS1026.json')
 if(PG/'engine').exists():copy_checked(PG/'engine',G/'engine',menus['binary_sha256'])
 else:
  assert sha(ROOT/'scripts/sf1026_relation.cpp')==menus['source_sha256'];subprocess.run(['clang++','-O3','-std=c++17','-DPRUNE_J=1','-DPRUNE_R=0','-DLANG_L=0','-DSUFFIX_S=1',str(ROOT/'scripts/sf1026_relation.cpp'),'-o',str(G/'engine')],check=True);assert sha(G/'engine')==menus['binary_sha256'],'Compiler-dependent binary does not reproduce frozen build; no search authorized.'
 for row in prior['files']:
  if 'owned'not in row:continue
  owned=ROOT/row['owned'];src=owned if owned.exists()else Path(row['path']);src=src if src.is_absolute()else ROOT/src;name=owned.name
  if name=='pinned_S':continue
  dst=(G/'tables'/name)if owned.parent.name=='tables'else G/('null1028.dylib'if name=='null1026.dylib'else name);copy_checked(src,dst,row['sha256'])
 copy_checked(PG/'tables/reduced_A4.actions',G/'tables/reduced_A4.actions',sha(PG/'tables/reduced_A4.actions'))
 # The exact existing1026menu bytes, including label order, are dependencies.
 for m in menus['menus']:copy_checked(ROOT/m['path'],G/Path(m['path']).name,m['sha256'])
 for b in read(R/'RESERVATIONS1028.json')['fresh_books']:
  dst=ROOT/b['path'];old=PG/'books'/dst.name
  if old.exists():copy_checked(old,dst,b['normalized_sha256']);continue
  raw=urllib.request.urlopen(f'https://www.gutenberg.org/cache/epub/{b["book"]}/pg{b["book"]}.txt',timeout=40).read();assert hashlib.sha256(raw).hexdigest()==b['raw_sha256'];(G/'books'/f'pg{b["book"]}.txt').write_bytes(raw);txt=raw.decode('utf-8-sig');start=re.search(r'\*\*\* START OF .*?\*\*\*',txt);end=re.search(r'\*\*\* END OF .*?\*\*\*',txt);assert start and end;txt=unicodedata.normalize('NFC',txt[start.end():end.start()].lower());txt=''.join(c for c in re.sub(r'\s+',' ',txt)if c in ABC[b['A']]).strip();assert hashlib.sha256(txt.encode()).hexdigest()==b['normalized_sha256'];dst.write_text(txt)
 print('Restored frozen assets and unplanted reserved books; no consumer or Eye run launched.')
if __name__=='__main__':main()
