"""Put physical bulk under ac1066 while preserving every frozen access path."""
from ac1066_common import *
def main():
 clock('stage4_storage_before');dest=G/'ac1066';assert not dest.exists()
 before=[(p,sha(p),p.stat().st_size)for p in G.rglob('*')if p.is_file()];children=sorted(G.iterdir());dest.mkdir();aliases=[]
 for p in children:
  target=dest/p.name;p.rename(target);p.symlink_to(Path('ac1066')/p.name,target_is_directory=target.is_dir());aliases.append(dict(path=str(p.relative_to(R)),target=str(target.relative_to(R)),kind='directory'if target.is_dir()else'file'))
 for p,h,size in before:assert sha(p)==h and p.stat().st_size==size
 write(R/'STORAGE1066.json',dict(status='PASS',physical_bulk_root=str(dest),preserved_frozen_access_paths=True,files_unchanged=len(before),aliases=aliases,reason='Task bulk is under the requested ac1066 prefix. Relative aliases preserve every sealed historical path and byte hash; no completed call is overwritten or rerun. Only this step owned generated files are relocated.'))
 clock('stage4_storage_complete',files=len(before))
if __name__=='__main__':main()
