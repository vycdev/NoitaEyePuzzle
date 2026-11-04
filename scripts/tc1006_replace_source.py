"""Replace an unused collided reservation before any owner-gate plant exists."""
import sys;sys.dont_write_bytecode=True
from tc1006_common import *
from tc1006_source import inventory
import urllib.request,unicodedata
def main():
 clock('preplant_source_replacement_before');assert not list((G/'answers').glob('GATE*'));src=read(R/'SOURCES1006.json');old=next(x for x in src['books']if x['book']==79251);assert old['A']==30
 # The first4alphabet books already supplied pilot/ladder; only final4reserved
 # sources may be replaced. No result or already-generated plant is changed.
 assert [b['book']for b in src['books']if b['A']==30].index(79251)>=4
 ids,hashes,rows=inventory();ids.update(b['book']for b in src['books']);hashes.update(b['normalized_sha256']for b in src['books']);hashes.update(b['collapsed_sha256']for b in src['books']);write(G/'source_inventory_replacement.json',rows)
 listing=(G/'books/fi_catalog.html').read_bytes();candidates=sorted(set(map(int,re.findall(rb'/ebooks/(\d+)',listing))),reverse=True);rejected=[];new=None
 for bid in candidates:
  if bid in ids:continue
  check(30);url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt';p=G/'books'/f'pg{bid}.txt'
  try:
   if not p.exists():p.write_bytes(urllib.request.urlopen(url,timeout=25).read())
   raw=p.read_text(encoding='utf-8-sig');s=re.search(r'\*\*\* START OF .*?\*\*\*',raw);e=re.search(r'\*\*\* END OF .*?\*\*\*',raw);lang=re.search(r'^Language:\s*(.*)',raw,re.M);assert s and e and lang and lang[1].strip()=='Finnish';body=unicodedata.normalize('NFC',raw[s.end():e.start()].lower());text=''.join(c for c in body if c in ABC[30]);assert len(text)>30000
   norm=hashlib.sha256(text.encode()).hexdigest();collapsed=hashlib.sha256(' '.join(re.sub('[^'+ABC[30][:-1]+']+',' ',body).split()).encode()).hexdigest();assert norm not in hashes and collapsed not in hashes
   (G/'books'/f'A30_{bid}.txt').write_text(text);new=dict(A=30,book=bid,url=url,title=re.search(r'^Title:\s*(.*)',raw,re.M)[1].strip(),raw_sha256=sha(p),normalized_sha256=norm,collapsed_sha256=collapsed,characters=len(text));break
  except Exception as ex:rejected.append(dict(book=bid,reason=str(ex)))
 assert new,'NO_DISJOINT_PUBLIC_FINNISH_SOURCE';oldsha=sha(R/'SOURCES1006.json');src['books'][src['books'].index(old)]=new;src['pre_gate_replacement']=dict(old_book=79251,new_book=new['book'],old_source_sha256=oldsha,audited_manifests=len(rows),audit_sha256=sha(G/'source_inventory_replacement.json'),reason='Concurrent1004allocation found at closing audit; reserved gate book never used; no prior result regraded');write(R/'SOURCES1006.json',src)
 write(R/'SOURCE_REPLACEMENT1006.json',dict(old=old,new=new,old_source_sha256=oldsha,new_source_sha256=sha(R/'SOURCES1006.json'),no_gate_plants=True,pilot_ladder_unchanged=True,source_manifests=len(rows),rejected=rejected,old_files_preserved=True));clock('preplant_source_replacement_checkpoint',old_book=79251,new_book=new['book'])
if __name__=='__main__':main()
