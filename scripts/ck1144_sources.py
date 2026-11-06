"""Public prose qualification and the frozen unchanged reset-source contract."""
from ck1144_models import *
SOURCE_NS=dict(globals(),DESIGNS=M96['DESIGNS'],bank=M96['bank'],glyph=M96['glyph'],encode=M96['encode'],pattern=pattern)
defs(ROOT/'scripts/m96_1141_source.py',{'source'},SOURCE_NS)
source_reset=SOURCE_NS['source']

def fetch(required=8):
 clock('stage2_books_before');res=read(R/'RESERVATIONS1144.json');prior=set(read(G/'reservation_inventory.json')['hashes']);books=[];attempts=[]
 for bid in res['reserved_ids']:
  if len(books)==required:break
  url=f'https://www.gutenberg.org/ebooks/{bid}.txt.utf-8'
  try:
   raw=urllib.request.urlopen(url,timeout=20).read();text=raw.decode('utf-8-sig');meta=text.split('*** START')[0]
   title=next((s[6:].strip() for s in meta.splitlines() if s.startswith('Title:')),'')
   if not re.search(r'Language:\s*English',meta,re.I):attempts.append(dict(book=bid,status='NON_ENGLISH'));continue
   if re.search(r'poem|poetry|sonnet|verse|dictionary|catalogue|index|dramatic|comedy|tragedy|play in',title,re.I):attempts.append(dict(book=bid,status='NON_PROSE_TITLE'));continue
   body=re.split(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK.*?\*\*\*',text,flags=re.S|re.I)[-1];body=re.split(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK',body,flags=re.I)[0]
   lines=[s for s in body.splitlines() if s.strip()];fraction=sum(len(s)>55 for s in lines)/max(1,len(lines));normal=re.sub('[^a-z]+',' ',unicodedata.normalize('NFKD',body).encode('ascii','ignore').decode().lower()).strip()
   if len(normal)<30000 or fraction<.45:attempts.append(dict(book=bid,status='SHORT_OR_LOW_PROSE_FRACTION',characters=len(normal),fraction=fraction));continue
   rp=G/f'books/PG{bid}.txt';np=G/f'books/A27_{bid}.txt';rp.write_bytes(raw);np.write_text(normal);assert sha(rp) not in prior and sha(np) not in prior
   books.append(dict(book=bid,title=title,url=url,characters=len(normal),longline_fraction=fraction,raw=pin(rp),normalized=pin(np)));print('BOOK',bid,title,flush=True)
  except Exception as e:attempts.append(dict(book=bid,status='FETCH_FAILED',error=str(e)))
 assert len(books)==required,('PUBLIC_BOOKS_UNAVAILABLE',attempts)
 res['used_ids']=[b['book'] for b in books];write(R/'RESERVATIONS1144.json',res);write(R/'SOURCES1144.json',dict(status='PASS',books=books,attempts=attempts,prior_metadata_hashes=len(prior),raw_normal_hashes_disjoint=True,allocation='First4pilot; last4freshowner gate. Paired cases across selected variants, no independence claim.',qualification='First8accessible reserved English prose titles with>=30000normalizedcharacters and>.45long-line fraction. Explicit used-ID and metadata hash audit; missing/protected namespaces remain unassured.'))
 clock('stage2_books_complete',books=len(books))

def development():
 from ck1144_solver import solve
 clock('stage2_development_before')
 for b in [11,84]:
  src=ROOT.with_name('NoitaEyePuzzle')/f'generated/fs1076/books/TRAIN{b}.txt';dst=G/f'books/TRAIN{b}.txt';dst.write_bytes(src.read_bytes())
 write(R/'SOURCE_CONTRACT1144.json',dict(status='FROZEN_BEFORE_ADMISSION_PACKETS',source='Pinned m96_1141_source.py source(): draw one key and one book, build verbatim windows from frozen union of all opening/copy positions and49mask, accept source inequalities and reset-host no-double only. Then encrypt identical source with each carry rule. No carry-specific redraw, no recovery/flatness eligibility. Chaining may reject this fixed source contract at1054; that is not an opening impossibility or general cipher exclusion.',training=[pin(G/f'books/TRAIN{b}.txt') for b in [11,84]],development_seeds=[1144010000,1144010001],fresh_keys='Uniform83^49dials with exact key_draw(), no key redraw.',fresh_books='SOURCES1144 first4pilot,last4gate.',fresh_seeds=read(R/'RESERVATIONS1144.json')['seeds'],selection='Among ordered fully admitted compatible pairs select atmost6 in catalogue order. No outcome refill.',null='Frozen1084strict block shuffle with complete opening/mask/copy spans locked,>=30changedcells and changed global equality; four seeds. Require at least one changed cell in selected Hstar.',power_rule='FULL_POWERED>=3/4plants at>=98percent plus both literalreencryptions certify every residual, exact if unique; all4strictnullsEMPTY. EXCLUSION_POWEREDif4/4plantsSAT and4/4strictnullsUNSAT at settledHstar. OtherwiseWALL. Outputs seal/push before grading.',reset_arm='For each same-host fresh source/key, encrypt RESET as paired arm. Apply chain and reset solvers to both packets without answers. Report full2x2membership, requiring both correct rulesSAT and both wrong rulesUNSAT for separation.',solver='Fast exact domain intersections for public/ciphertextcuts; one-worker exact CP for plaintextcuts; no scores or source dictionary in solver.',caps=dict(solver_seconds=10,Eye_seconds=1200),keycount='49log2(83)paidmechanicalbits, zero namingbits. No per-body parameters; deterministic carries add zero paidbits.',code=[pin(ROOT/'scripts/m96_1141_source.py'),pin(ROOT/'scripts/ck1144_models.py'),pin(ROOT/'scripts/ck1144_solver.py')],Eye_reads=0))
 checkpoint('stage2 freeze source contract admission order and fresh power rule')
 for i,b in enumerate([11,84]):
  seed=1144010000+i;key=key_draw(HOSTS[0],seed);pt,prov=source_reset(M96['DESIGNS'][0],key,(G/f'books/TRAIN{b}.txt').read_text()[:25000],seed);assert pt is not None,prov;write(G/f'answers/development{i}.json',dict(seed=seed,key=key,plaintext=pt,provenance=prov))
 clock('stage2_development_complete')
if __name__=='__main__':globals()[sys.argv[1]]()
