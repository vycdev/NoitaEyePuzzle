from kb1185_common import *
def main():
 clock('stage0_before')
 paths=['scripts/kc1106_model.py','scripts/kc1106_solver.py','scripts/kc1106_common.py','scripts/pd1086_source.py','scripts/rt1065_controls.py','results/kclass_1106_20261106/KCLASS_THEORY1106.md','results/kclass_1106_20261106/POWER_FREEZE_K3_1106.json','scripts/ud1100_screen.py','scripts/c1k1_eye_frame933.py','scripts/efrt959_frame.py','scripts/kb1185_limit.py']
 write(R/'PINS1185.json',dict(start_utc=START.isoformat(),hard_awake_seconds=12600,files=[pin(p) for p in paths],packet_sha256_metadata_only=PACKET_SHA,Eye_read_or_hashed=False,workers=2,library_threads=1,child_memory_bytes=6*1024**3,protected=['scratch/finnish_language_fixture_private.json','bk1184 / binact_1184 outputs','cb1183 / colbeam_1183 outputs'],owned=['scripts/kb1185_*','results/kbeam_1185_20261107/','generated/kb1185/','notes/KBEAM_20261107.md','notes/pending/step1185_IDEAS_ROWS.md']))
 # Exact reservation basenames only; protected contemporaneous outputs excluded.
 meta=['results/kclass_1106_20261106/RESERVATIONS1106.json','results/emdec_1170_20261107/RESERVATIONS1170.json','results/emsa_1173_20261107/RESERVATIONS1173.json','results/letterphase_1180_20261107/RESERVATIONS1180.json','results/flexsolve_1182_20261107/RESERVATIONS1182.json']
 ints=set()
 def visit(x):
  if isinstance(x,int):ints.add(x)
  elif isinstance(x,list):
   for v in x:visit(v)
  elif isinstance(x,dict):
   for v in x.values():visit(v)
 for p in meta:visit(read(ROOT/p))
 ids=[x for x in range(76200,76400) if x not in ints][:80]
 write(R/'RESERVATIONS1185.json',dict(before_plants=True,dev=list(range(1185100000,1185100004)),nulls=list(range(1185150000,1185150004)),gate=list(range(1185400000,1185400004)),gate_nulls=list(range(1185450000,1185450004)),parent_nulls=list(range(1185300000,1185300004)),random_base=1185600000,public_book_candidates=ids,source_roles='First two eligible English prose books LM; next two plants. Training and message books disjoint. Candidate order fixed before fetching.',reservation_basenames_only=[pin(p) for p in meta],freshness_scope='These explicit descriptors only; no universal cross-lane source freshness claim.'))
 # Exact unary necessary screen for history-dependent actions: exhibit one
 # common site with independently realizable per-body histories. Uniform h=0
 # suffices to pass if possible; otherwise enumerate one-letter maps/history.
 rows=[]
 for name in ('TOPDECK','BANK1','BANK2'):
  m=recipe(name,3);w=None
  layers=[]
  for t in range(5):
   sites={}
   for hist in itertools.product(range(3),repeat=t):
    D=list(range(83))
    for a in hist:D=[D[x] for x in m['actions'][a]]
    for a,x in enumerate(m['bank']):sites.setdefault(D[x],dict(history=list(hist),output_letter=a))
   layers.append(sites)
   if t and set(layers[t-1])&set(sites):
    x=min(set(layers[t-1])&set(sites));w=dict(clocks=[t-1,t],first=layers[t-1][x],second=sites[x],h_representatives=[0,1,2],shared_site=x);break
  rows.append(dict(host=name,K=3,admits_F=bool(w),witness=w,scope='Exact existential positive witness for UNARY_SCREEN1100 motif, not a universal history enumeration. Independently evaluate both emissions under identity naming.'))
 assert all(x['admits_F'] for x in rows[:2]);write(R/'UNARY_SCREEN1185.json',dict(rows=rows,hosts=['TOPDECK','BANK1'],replacement_needed=False))
 bits=27*math.log2(3)+math.lgamma(84)/math.log(2)
 write(R/'COUNTING1185.json',dict(h_bits=27*math.log2(3),naming_bits=math.lgamma(84)/math.log(2),paid_bits=bits,hosts=2,aliases=dict(H27='TOPDECK',ordered_action_slots='No K! division',source_ranks='No 27! division'),random_survivors_log2={str(c):bits+c*math.log2(27/83) for c in (49,1027)},formula='3^27 * 83! * (27/83)^cells; first-moment iid-cell heuristic only. Shared prefixes and unused key aliases violate independent-cell assumptions. No model exclusion from this count.'))
 books=[];rejected=[]
 for bid in ids:
  if len(books)==4:break
  try:
   p=G/f'books/PG{bid}.raw.txt';url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
   if not p.exists():
    with urllib.request.urlopen(url,timeout=15) as r:p.write_bytes(r.read())
   raw=p.read_text(encoding='utf-8-sig');assert re.search(r'Language:\s*English',raw[:8000],re.I),'Not English metadata'
   st=re.search(r'\*\*\* START OF .*?\*\*\*',raw,re.S);en=re.search(r'\*\*\* END OF .*?\*\*\*',raw,re.S);assert st and en
   text=unicodedata.normalize('NFKD',raw[st.end():en.start()]).encode('ascii','ignore').decode().lower();text=' '.join(re.sub('[^a-z]+',' ',text).split());assert len(text)>30000
   q=G/f'books/PG{bid}.txt';q.write_text(text);books.append(dict(book=bid,role='LM' if len(books)<2 else 'plant',url=url,raw=pin(p),normalized=pin(q),characters=len(text)))
  except Exception as e:rejected.append(dict(book=bid,reason=str(e)))
  write(R/'SOURCES1185.json',dict(before_plants=True,books=books,rejected=rejected))
 assert len(books)==4,'Public candidate list exhausted'
 clock('stage0_complete',books=len(books));checkpoint('stage0 pins reservations unary admission and counting')
if __name__=='__main__':main()
