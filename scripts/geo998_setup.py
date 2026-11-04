from geo998_common import *
def main():
 clock('stage1_build_before')
 for original,target in [('fpm991_models.py','geo998_models.py'),('fpm991_physical.py','geo998_physical.py'),('fpm991_source.py','geo998_source.py')]:
  text=(ROOT/'scripts'/original).read_text().replace('from fpm991_common import *','from geo998_common import *')
  (ROOT/'scripts'/target).write_text(text)
 # The strict959 certifier and generator are isolated from historical paths.
 text=(ROOT/'scripts/efrt959_nulls.py').read_text();text=text[text.index('def pattern'):text.index('def run():')]
 text=text.replace("G/('null_'+family+'.dylib')","G/'null998.dylib'")
 (ROOT/'scripts/geo998_nulls.py').write_text('from geo998_common import *\nimport ctypes as C\nLENGTHS=L\ndef lcp(a,b):\n n=0\n for x,y in zip(a,b):\n  if x!=y:break\n  n+=1\n return n\n'+text)
 subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/geo998_engine.cpp'),'-o',str(G/'engine')],check=True)
 subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/m62_null_kernel.cpp'),str(ROOT/'scripts/m62_null_detect.cpp'),'-o',str(G/'null998.dylib')],check=True)
 # Formatting-only compact rewrite: scientific order list and canonical digest unchanged.
 p=R/'GEO_ORDERS998.json';x=read(p);p.write_text(canon(x)+'\n')
 pins=read(R/'PINS998.json');write(R/'PIN_FORMAT998.json',dict(original_pin_sha256=pins['geo_sha256'],compact_file_sha256=sha(p),scientific_canonical_sha256=digest(x),scientific_list_unchanged=True,reason='Keep the committed order list below the1MiB result-file limit; no order/domain change.'))
 write(R/'BUILD998.json',dict(engine_sha256=sha(G/'engine'),source_sha256=sha(ROOT/'scripts/geo998_engine.cpp'),null_sha256=sha(G/'null998.dylib'),adapter_copies='Only common-path imports replaced; adapters and separate encrypter retain original991 equations.'))
 clock('stage1_build_checkpoint')
if __name__=='__main__':main()
