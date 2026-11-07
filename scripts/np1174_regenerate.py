"""Regenerate owned public inputs and build tools; never imports Eye data.

Run with the venv Python from repository root. Scientific calls are separate.
The committed source list, not a new reservation scan, controls regeneration.
"""
from np1174_solver import *
from np1174_pilot import crib_for
import urllib.request,unicodedata

def main():
 for book in read(R/'SOURCES1174.json')['books']:
  rp=ROOT/book['raw']['path'];npth=ROOT/book['normalized']['path']
  if not rp.exists():rp.write_bytes(urllib.request.urlopen(book['url'],timeout=30).read())
  assert pin(rp)==book['raw']
  if not npth.exists():
   raw=rp.read_text(encoding='utf-8-sig');a=re.search(r'\*\*\* START OF .*?\*\*\*',raw,re.I);z=re.search(r'\*\*\* END OF .*?\*\*\*',raw,re.I);text=unicodedata.normalize('NFKD',raw[a.end():z.start()].lower()).encode('ascii','ignore').decode();text=re.sub('[^a-z]+',' ',text).strip();npth.write_text(text)
  assert pin(npth)==book['normalized']
 subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/np1174_native.cpp'),'-o',str(G/'np1174_native')],check=True)
 subprocess.run(['clang++','-O3','-std=c++17','-shared','-fPIC',str(ROOT/'scripts/np1174_detector.cpp'),'-o',str(G/'independent.dylib')],check=True)
 for name in ('POLEFIX17','TRIADIC17'):
  catalog(name)
  for i in range(2):
   dst=G/f'answers/dev_{name}_{i}.json'
   if not dst.exists():
    src=ROOT.with_name('NoitaEyePuzzle-lane3')/f'generated/m100_1169/answers/ladder_{name}_{i}.json';assert src.is_file(),'Exposed1169development file absent: regenerate from its committed source recipe under new authorization';dst.write_bytes(src.read_bytes())
   a=read(dst);write(G/f'inputs/dev_{name}_AN_{i}.json',dict(name=name,ct=a['ciphertext'],crib=a['plaintext'],seconds=600))
 print('Owned public books, tools, catalogues and exposed development inputs ready; no Eye import',flush=True)
if __name__=='__main__':main()
