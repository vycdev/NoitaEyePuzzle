"""Fresh public-book metadata audit; never reads puzzle packet or answers."""
from m69_986_common import *
import urllib.request,unicodedata

def main():
 clock('sources_before');paths=subprocess.check_output(['git','ls-files','results/*20261103/*.json','results/*20261102/*.json'],text=True).splitlines();selected=[]
 # Filename metadata only; content allowlist is frozen below before reads.
 forbidden=['joint_long_964','jl964','cdrag985','crib_drag_985','lfnm984','leading_free_naming_menu_984']
 contexts=['marathon64_','eye_framing_redteam_959','deck_naming_961','b2_eye_964','h3_a27_963','kp_redteam_965','m65_completion_966','alphabet_967','marathon66_','alphabet2_969','struct_actions_970','alphabet3_971','free_naming_crib_972','map_tied_naming_973','marathon67_974','naming_nonaffine_','fn_redteam_976','fn_beam_977','lm_tied_one_978','marathon68_','marathon68c_982','leading_free_naming_981','framing_variants_']
 for p in paths:
  base=Path(p).name
  if any(x in p for x in forbidden):continue
  if any(x in p for x in contexts)and any(x in base for x in ['SOURCE','BOOK','FREEZE','RESOURCES']):selected.append(p)
 # The982 source inventory contains historical/slot metadata transitively, so no
 # prohibited long-job file is opened for this task's source disjointness check.
 for p in ['results/marathon68c_982_20261103/FRESHNESS982.json','results/marathon68c_982_20261103/FRESHNESS_CLOSE982.json','results/free_naming_crib_972_20261103/PILOT_FREEZE.json','results/fn_redteam_976_20261103/RUN_FREEZE.json','results/leading_free_naming_981_20261103/SOURCES.json']:
  if(ROOT/p).exists()and p not in selected:selected.append(p)
 write(R/'SOURCE_AUDIT_ALLOWLIST.json',dict(paths=sorted(selected),excluded_namespaces=forbidden,scope='Every committed958–985 source/book/freeze manifest available in this checkout; forbidden long-job source IDs/hashes inherited through982 inventories; no forbidden path opened. No committed983–985 source lists in this snapshot.',before_reads=True,candidate_order=list(range(54101,54181))))
 ids=set();hashes=set();audit=[]
 def walk(x):
  if isinstance(x,int)and 1<x<100000:ids.add(x)
  elif isinstance(x,str):
   if re.fullmatch('[a-f0-9]{64}',x):hashes.add(x)
   for n in re.findall(r'(?:pg|epub/)(\d+)',x):ids.add(int(n))
  elif isinstance(x,list):
   for v in x:walk(v)
  elif isinstance(x,dict):
   for k,v in x.items():
    if k.isdigit()and 1<int(k)<100000:ids.add(int(k))
    walk(v)
 for p in sorted(selected):walk(read(ROOT/p));audit.append(dict(path=p,sha256=sha(ROOT/p)))
 write(R/'SOURCE_FREEZE.json',dict(candidate_order=list(range(54101,54181)),selection='First4 English books with >=100000 A27-retained characters, disjoint ID and exact/collapsed normalization hashes from every allowlisted manifest. Metadata/length/freshness only; no plants before pushed gate freeze.',excluded_ids=sorted(ids),excluded_hashes=sorted(hashes),audit=audit,before_sources=True))
 rows=[];books=[]
 for bid in range(54101,54181):
  if bid in ids:continue
  url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt';p=G/'books'/f'pg{bid}.txt'
  try:
   if not p.exists():p.write_bytes(urllib.request.urlopen(url,timeout=25).read())
   raw=p.read_text(encoding='utf-8-sig');language=re.search(r'^Language:\s*(.*)',raw,re.M);a=re.search(r'\*\*\* START OF .*?\*\*\*',raw);z=re.search(r'\*\*\* END OF .*?\*\*\*',raw)
   if not(language and language[1].strip()=='English'and a and z):raise ValueError('metadata/non-English')
   body=unicodedata.normalize('NFC',raw[a.end():z.start()].lower());norm=''.join(c for c in body if c in ABC);collapsed=' '.join(norm.split());h=hashlib.sha256(norm.encode()).hexdigest();hc=hashlib.sha256(collapsed.encode()).hexdigest();assert h not in hashes and hc not in hashes,'HASH_COLLISION';assert len(norm)>=100000,'SHORT_BOOK'
   (G/'books'/f'A27_{bid}.txt').write_text(norm);books.append(bid);rows.append(dict(book=bid,title=re.search(r'^Title:\s*(.*)',raw,re.M)[1].strip(),url=url,raw_sha256=sha(p),normalized_sha256=h,collapsed_sha256=hc,characters=len(norm)))
  except Exception as e:rows.append(dict(book=bid,rejected=str(e)))
  clock('source_checkpoint',book=bid,chosen=len(books))
  if len(books)==4:break
 assert len(books)==4,'EXTERNAL_SOURCE_BLOCKER'
 write(R/'SOURCES.json',dict(label='FRESHNESS_PASS',gate_books=books,rows=rows,allowlist_sha256=sha(R/'SOURCE_AUDIT_ALLOWLIST.json'),source_freeze_sha256=sha(R/'SOURCE_FREEZE.json'),all_ids_and_hashes_disjoint=True,normalization='NFC lower; retain exactly a-z SPACE; second hash whitespace collapsed',before_gate_plants=True))
 clock('sources_checkpoint',books=books)
if __name__=='__main__':stage('sources',main)
