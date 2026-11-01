print('788_PINS_SUPPLEMENT_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from adapter788 import *
def run():
 checkpoint('additional_pins_before');old=read(PAST/'ADDITIONAL_CODE_PINS.json')['files'];out={}
 for p,v in old.items():
  pp=Path(p);pp=pp if pp.is_absolute()else ROOT/pp;assert filehash(pp)==v['sha256'],str(pp);out[str(pp)]=dict(sha256=filehash(pp),bytes=pp.stat().st_size)
 native={}
 for p in sorted(G.glob('*.dylib')):native[p.name]=dict(path=str(p),resolved=str(p.resolve()),sha256=filehash(p),bytes=p.stat().st_size)
 public={};protocol=read(ROOT/'results/marathon37_20261030/generated/closure/vendor/results/fingerprint_catalogue_20261029/PROTOCOL.json')
 for b in protocol['source']['books']:
  p=ROOT/b['path'];assert filehash(p)==b['sha256'];public[str(p.relative_to(ROOT))]=dict(sha256=filehash(p),bytes=p.stat().st_size)
 transitive={}
 for m in list(sys.modules.values()):
  p=getattr(m,'__file__',None)
  if p and str(p).startswith(str(ROOT/'results'))and Path(p).is_file():transitive[str(p)]=dict(sha256=filehash(p),bytes=Path(p).stat().st_size)
 write(D/'ADDITIONAL_PINS.json',dict(status='BOOKKEEPING_SLIP',prior787_pins_match=out,native=native,public_source_files=public,transitive_code=transitive,rows_unchanged=True,qualification='Initial pin list named759/770/775/781/782/784/787 and the4 receipts. Transitive public-book/native locators are explicit here; all bytes agree with787 prior pins and public corpus protocol. No pull or scientific-source edits occurred during the study; all final source/packet/detector replays certify existing measurements.'))
 m=read(D/'MOVED_SET.json');m['owner_hypothesis_scope']='Moved-set size is preserved under identical committed right actions. Equal current input letters can still commit differing queued letters for3 clocks in FIFO3, so that statement needs a settling/committed-action qualification. Differing actions can enlarge or shrink the set; monotone growth is not a theorem. The reduced means test overlap, not complete tied-return sufficiency.';p=G/'moved/corrected_summary_full.json';write(p,m);small=copy.deepcopy(m);small['groups']={a:{l:v for l,v in g.items()if l in ['all','en','fi']}for a,g in m['groups'].items()};small['book_strata']={a:{l:v['draws']for l,v in g.items()if l.startswith('book')}for a,g in m['groups'].items()};small['full_book_tables']=dict(path=str(p.relative_to(ROOT)),sha256=filehash(p),bytes=p.stat().st_size);write(D/'MOVED_SET.json',small)
 checkpoint('additional_pins_complete')
if __name__=='__main__':run()
