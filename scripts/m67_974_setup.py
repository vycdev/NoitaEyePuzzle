from m67_974_common import *
import m67_974_models as M
import urllib.request,unicodedata
SOURCE_PATHS=['results/struct_actions_970_20261103/BOOKS.json','results/free_naming_crib_972_20261103/PILOT_FREEZE.json','results/b2_eye_964_20261103/BOOK_PINS.json','results/h3_a27_963_20261103/BOOK_PINS.json','results/joint_long_964_20261103/BOOKS.json','results/joint_longrun_962_20261103/BOOKS.json','/Users/vycdev/code/NoitaEyePuzzle/results/map_tied_naming_973_20261103/PILOT_FREEZE.json','results/marathon64_20261103/SOURCES.json','results/marathon65_20261103/SOURCES.json','results/marathon66_20261103/SOURCES.json','results/m65_completion_966_20261103/SOURCES.json','results/eye_framing_redteam_959_20261103/GATE_SOURCES.json','results/alphabet_967_20261103/SOURCES.json','results/alphabet_967_20261103/SOURCE_FREEZE.json','results/alphabet2_969_20261103/SOURCES.json','results/alphabet2_969_20261103/SOURCE_FREEZE.json','results/alphabet3_971_20261103/K1A29_SOURCES.json','results/naming_nonaffine_20261103/SOURCES.json','results/deck_naming_961_20261103/SOURCES.json','results/framing_variants_20261103/SOURCES.json']
NOTES=['notes/MARATHON59_DECODE_20261102.md','notes/MARATHON60_20261102.md','notes/MARATHON61_20261102.md','notes/MARATHON62_20261102.md','notes/MARATHON63_20261103.md','notes/MARATHON64_20261103.md','notes/H3A27_MARATHON65_20261103.md','notes/MARATHON66_20261103.md']
PERSONAS=['crossword setter','ship signal officer','library cataloguer','Finnish weaving-pattern designer']
def start():
 clock('stage0_before');paths=['AGENTS.md','scripts/m66_968_models.py','scripts/m66_968_engine.cpp','scripts/m66_968_search.py','scripts/m66_968_campaign.py','scripts/alph969_source.py','scripts/efrt959_nulls.py','scripts/m66_968_null_kernel.cpp','scripts/m66_968_null_detect.cpp','results/eye_framing_redteam_959_20261103/FRAMING_RESULT.json','results/marathon66_20261103/PROPOSALS.json']+NOTES+SOURCE_PATHS
 pins={p:sha(ROOT/p)for p in paths if(ROOT/p).exists()};old=read(ROOT/'results/marathon65_20261103/PINS.json');fr=read(ROOT/'results/eye_framing_redteam_959_20261103/FRAMING_RESULT.json');assert fr['label']=='FRAMING_SOUND'
 write(R/'PINS.json',dict(start_utc=START.isoformat(),files=pins,packet_path=old['packet_path'],packet_sha256='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f',packet_not_read_or_hashed=True,framing='933 via959 FRAMING_SOUND',owned=['scripts/m67_974_*','results/marathon67_974_20261103/*','notes/MARATHON67_20261103.md','notes/pending/step974_IDEAS_ROWS.md'],discovery='Initial filenames listed under results and scripts; no private or historical-answer contents accessed. Content reads exact allowlist only.',limits=dict(awake_seconds=12600,machine_seconds=10800,workers=1,stop_new_eye_seconds=10800)))
 clock('stage0_checkpoint')
def prior():
 excluded=set();hashes=set();audit=[]
 def walk(v):
  if isinstance(v,int)and 0<v<100000:excluded.add(v)
  elif isinstance(v,str):
   if re.fullmatch('[0-9a-f]{64}',v):hashes.add(v)
   for z in re.findall(r'(?:pg|epub/)(\d+)',v):excluded.add(int(z))
  elif isinstance(v,list):
   for x in v:walk(x)
  elif isinstance(v,dict):
   for k,x in v.items():
    if k.isdigit():excluded.add(int(k))
    walk(x)
 for p in SOURCE_PATHS:
  if(ROOT/p).exists():walk(read(ROOT/p));audit.append(dict(path=p,sha256=sha(ROOT/p)))
 return excluded,hashes,audit
def fetch(bid,language):
 p=G/'books'/f'pg{bid}.txt';url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
 if not p.exists():p.write_bytes(urllib.request.urlopen(url,timeout=35).read())
 raw=p.read_text(encoding='utf-8-sig');a=re.search(r'\*\*\* START OF .*?\*\*\*',raw);z=re.search(r'\*\*\* END OF .*?\*\*\*',raw);la=re.search(r'^Language:\s*(.*)',raw,re.M)
 assert a and z and la and la[1].strip()==language,(bid,'language',la[1]if la else None)
 body=unicodedata.normalize('NFC',raw[a.end():z.start()].lower());text=''.join(c for c in body if c in ABC);assert len(text)>30000
 (G/'books'/f'A27_{bid}.txt').write_text(text)
 return dict(book=bid,url=url,language=language,title=re.search(r'^Title:\s*(.*)',raw,re.M)[1].strip(),raw_sha256=sha(p),normalized_sha256=sha(G/'books'/f'A27_{bid}.txt'),characters=len(text)),body

def proposal():
 clock('stage1_before');exc,hashes,audit=prior();chosen=[];rows=[];bodies={}
 # Frozen candidate order, metadata/length/freshness selection only; no cipher output.
 pools=[('English',list(range(25001,25031))),('Finnish',[79219,79218,79217,79216,79347,79346,79345,79344,79343,79342,79341,79340,79338,79337,79336,79335,79334,79333,79332,79331,79330,79329,79328,79327,79326,79325,79324,79323,79322,79321,79320,79319,79318,79317,79316,79315,79314])]
 for lang,pool in pools:
  need=7 if lang=='English'else 1;count=0
  for bid in pool:
   if bid in exc:continue
   try:r,b=fetch(bid,lang)
   except Exception as e:rows.append(dict(book=bid,rejected=str(e)));continue
   if r['normalized_sha256']in hashes:rows.append(dict(book=bid,rejected='historical normalized hash'));continue
   rows.append(r);chosen.append(bid);bodies[bid]=b;count+=1;clock('source_checkpoint',book=bid,language=lang)
   if count==need:break
  assert count==need,('SOURCE_EXTERNAL_BLOCKER',lang,count)
 pilot=chosen[:2];gate=chosen[2:6];wordbooks=[chosen[6],chosen[7]];wl=[]
 for bid in wordbooks:
  ww=set(w for w in re.findall('[a-zäöå]+',bodies[bid])if 4<=len(w)<=12);assert len(ww)>=500,(bid,len(ww))
  wl+=sorted(ww,key=lambda w:hashlib.sha256(('974000001:'+w).encode()).digest())[:2048]
 wl=sorted(set(wl));(R/'WORDLIST.txt').write_text('\n'.join(wl)+'\n');W=len(wl);bits=math.log2(W*27**4)
 write(R/'SOURCES.json',dict(books=rows,pilot=pilot,gate=gate,word_list_books=wordbooks,word_count=W,wordlist_sha256=sha(R/'WORDLIST.txt'),candidate_order=pools,selection='First7fresh English prose metadata/length-valid and first fresh Finnish; EN first2 pilot,next4gate,last1wordlist; Finnishwordlist only. No plants from wordlist books.',normalization='NFC lower; A27 exact retain for plants, word regex a-zäöå length4..12 for naming. Up to2048smallest SHA974000001:word per language, then union sorted.',historical_sources=audit,excluded_ids=sorted(exc),all_new_normalized_hashes=True))
 texts={p:(ROOT/p).read_text()for p in NOTES};nov=[]
 for persona in PERSONAS:assert not any(persona.casefold()in s.casefold()for s in texts.values()),persona
 focus={}
 for p in ['notes/IDEAS.md','data/research-map.json']:
  lines=(ROOT/p).read_text().splitlines();matches=[dict(line=i+1,text=s[:1000])for i,s in enumerate(lines)if any(t in s.casefold()for t in ['new1326','keyword','columnar','m66','naming'])];focus[p]=dict(sha256=sha(ROOT/p),matches=matches)
 # Prefix/new methods are exact conjunctions; common historical primitives get explicit credit.
 for j,m in enumerate(M.IDS):
  novelty='EXTENSION'if m in ['KF','CT','RF']else'NEW'
  nov.append(dict(machine=m,id='new1326'if j==0 else f'M67-{m}',persona=PERSONAS[j//2],description=M.DESCRIPTIONS[j],novelty=novelty,nearest='951keyword/columnar naming and968CL blocked naming'if m in ['KF','CT']else'968CL; historical Josephus/Fisher-Yates/riffle and deck-naming primitives',scope='Exact global naming function paired with unchanged CL actions; scoped project novelty, not invention of the primitive.',key_count=W*27**4,key_bits=bits,key_fields=['one naming word from frozen public bilingual list','four independent A27 action keyword symbols'],free_parameters=0,model='Reset deck perbody; emit D[3a], then Dnew[i]=D[T_a((i+1)%83)]; T preserves BANK and complement; CL rankperm and w[a%4] exactly from968. All83names fixed globally by naming(word).',no_doubles='T maps reader sites toreader sites; reader+1 outside BANK, so inverse motion sends every reader outside BANK. Previous emitted face cannot be read next.',copies='Every common plaintext string acts by same permutation sequence; differing start decks induce one fixed label bijection for the entire common substring.',reachability='Stage2 certifies reader orbit closure for all27values of actionword[0] using just letters a=0mod4. Naming is bijective.',engine='Prefix trie over the frozen list. Common inverse naming entries cached perprefix; a nonuniform requested label branches one prefix character, with exact subtree word counts. First names prune/bind a prefix, possibly to a complete word; no free glyph naming. Actionword coordinates bind only at first dependency.'))
 write(R/'NOVELTY.json',dict(personas=PERSONAS,persona_note='Four reasoning roles of one executor, no subagents',reviewed_notes={p:sha(ROOT/p)for p in NOTES},focused_ledger_map=focus,scoped_new=5,extensions=3,prior_credit='951 already tried keyword/columnar namings with short rules;961keyword decks;968three-block naming with CL. No global keyword primitive itself claimed new. New credit for five exact CL/naming conjunctions absent in focused review.'))
 write(R/'PROPOSALS.json',dict(proposals=nov,proposal_count=8,new_count=5,word_count=W,key_count=W*27**4,key_bits=bits,wordlist_sha256=sha(R/'WORDLIST.txt'),source_sha256=sha(R/'SOURCES.json'),model_source_sha256=sha(ROOT/'scripts/m67_974_models.py'),pilot=dict(plants=2,nulls=2,seconds=90,loose='>64inequivalent plant texts or any null key',forecast_limit_seconds=1200,forecast='2xslowest complete census plus slowest setup; incomplete90second census requires priced draft',selection='lexicographically smallest paid key'),gate=dict(plants=4,nulls=4,seconds=240,rule='>=3of4>=98%correct with all residuals exact ciphertext-equivalent under legalkey; unique text exact; allnulls exhaustive0legal; seal all8beforegrade'),eye=dict(seconds=240,forecast_parent_plus4nulls_limit_seconds=1500,stop_new_eye_after_seconds=10800,controls='974900000+4j+i',reports='974910000+100j+i,i0..19',reports_only=True),seeds='9740xxxxx source/screen;9741xxxxx controls;9742xxxxx pilot;9743xxxxx gate; fixed Eye seeds above',before_compilation_controls_or_plants=True,engine_source_draft_exists=True))
 clock('stage1_checkpoint',proposals=8,scoped_new=5,words=W,key_bits=bits)
if __name__=='__main__':stage(sys.argv[1],globals()[sys.argv[1]])
