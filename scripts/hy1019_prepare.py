import sys;sys.dont_write_bytecode=True
from hy1019_common import *
def main():
 pins=[]
 for old,new in [('lg1013_sourceplant.py','sourceplant.py'),('lg1013_nulls.py','nulls.py'),('lg1013_eye_nulls.py','eye_nulls.py'),('lg1013_v3.py','v3.py')]:
  p=ROOT/'scripts'/old;s=p.read_text().replace('lg1013_common','hy1019_common').replace('lg1013_sourceplant','hy1019_sourceplant');s=s.replace("G/'null1013.dylib'","PG/'null1013.dylib'").replace("G/('null_'+family+'.dylib')","PG/('null_'+family+'.dylib')")
  if new=='v3.py':s=s.replace("G/'lm27.npy'","PG/'lm27.npy'").replace("texts=[(G/'books'","texts=[(PG/'books'").replace('        if path.exists():','        assert path.exists(), "Pinned read-only model asset missing"\n        if path.exists():')
  target=ROOT/'scripts'/('hy1019_'+new);target.write_text(s);pins.append(dict(source=str(p),source_sha256=sha(p),owned=str(target),owned_sha256=sha(target)))
 s=(ROOT/'scripts/tq1011_certificate.py').read_text().replace('from tq1011_common import *','from hy1019_common import *').replace('from tol1001_physical import physical_key,encrypt,decode','from hy1019_physical import physical_key,encrypt,decode');(ROOT/'scripts/hy1019_certificate.py').write_text(s)
 (ROOT/'scripts/hy1019_physical.py').write_bytes((ROOT/'scripts/tol1001_physical.py').read_bytes())
 pins.extend(dict(source=str(ROOT/'scripts'/f),source_sha256=sha(ROOT/'scripts'/f))for f in ['tq1011_certificate.py','tol1001_physical.py'])
 write(R/'HELPERS1019.json',dict(pins=pins,rule='Copied helper IO redirects only;1011leading-symbol certificate conditions unchanged.'))
if __name__=='__main__':main()
