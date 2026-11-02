"""Marathon58 fixed-form perspectives and disjoint public opening menu; no Eye I/O."""
from b2_eye_crib_common import *

def templates():
 # Perspectives of one executor, not independent agents. Each fixed-field
 # grammar has exactly the public nested prefix partitions, including forks.
 specs=[
 ('C1','Customs clearance clerk','cargo declaration','i declare the cargo to be','ilmoitan lastin olevan','NEW','commodity account / blank cargo, origin, destination, quantity'),
 ('C2','Customs clearance clerk','seal and counterseal','i certify the seal upon','todistan sinetin olevan','NEW','seal certificate / blank seal, witness, discrepancy'),
 ('C3','Customs clearance clerk','duplicate manifests','in duplicate i record the','kahdessa kappaleessa on','EXTENSION','paired copies / blank revision, receipt, addendum'),
 ('Q1','Harbor quarantine recorder','health pratique','i report the health of','ilmoitan terveyden tilan','NEW','health declaration / blank vessel, symptoms, clearance'),
 ('Q2','Harbor quarantine recorder','isolation release','in quarantine we have','eristyksessä olemme nyt','NEW','release record / blank duration, condition, authority'),
 ('Q3','Harbor quarantine recorder','inspection oath','i swear that none aboard','vannon ettei aluksessa','NEW','attestation / blank crew, exceptions, observations'),
 ('R1','Monastic chapter rubricator','lesson and response','in the reading for this','tässä on päivän lukukappale','NEW','rubric / blank day, lesson, response'),
 ('R2','Monastic chapter rubricator','memorial roll','in memory of those who','muistoksi niille jotka','EXTENSION','memorial formula / blank name, office, petition'),
 ('R3','Monastic chapter rubricator','exemplar correction','i copy the words of the','jäljennän nämä sanat nyt','NEW','exemplar label / blank variant, correction, colophon'),
 ('P1','Estate probate scrivener','bequest receipt','i bequeath these goods to','jätän nämä tavarat sille','NEW','bequest / blank beneficiary, goods, condition'),
 ('P2','Estate probate scrivener','inventory affidavit','i inventory the goods of','luettelen nämä tavarat','EXTENSION','inventory / blank heading, article, valuation'),
 ('P3','Estate probate scrivener','witnessed testament','in witness whereof i have','tämän todistukseksi olen','EXTENSION','witness formula / blank witness, signature, proviso'),
 ('D1','Customs clearance clerk','independent date first','on monday','maanantaina','DROP','all nine independent date/name first fields do not force root2'),
 ('D2','Harbor quarantine recorder','one universal six-character title','report of','selostus','DROP','one shared six-character heading forces all nine to share>=6, contrary to root2'),
 ('D3','Monastic chapter rubricator','same full invocation','in nomine','jumalan nimeen','DROP','same invocation through24 in all nine contradicts forks2/5/9/20'),
 ('D4','Estate probate scrivener','pair-local headers only','dear sir','hyvä herra','DROP','pair-only independent headers fail cross-pair E1/W1/E2 common24 and E4/W4/E5 common20')]
 out=[]
 for tid,persona,title,en,fi,status,fields in specs:
  row=dict(id=tid,persona=persona,title=title,status=status,fixed_and_blank_fields=fields,nearest_prior='911 natural records; 912 EW_PREFIX topology; M52 preprinted forms; 904 segmented word-window source',novelty_scope='Specific semantic form and literal OPEN_6 hypotheses only; no claim of a new cipher mechanism or independent source evidence')
  if status=='DROP':row.update(kept=False,reason=fields);out.append(row);continue
  row.update(kept=True,grammar=dict(root='fixed [0,2) all nine',familyA='fixed [2,24) bodies0,1,2; blank distinguishing record at24',familyB='fixed [2,5) bodies3..8; blank three-way discriminator at5',familyC='fixed [5,9) bodies4,6,7,8; blank discriminator at9',familyD='fixed [9,20) bodies6,7,8; blank three-way discriminator at20',tail='blank body-specific payload through the nine fixed lengths'))
  row['openings']={};row['witnesses']={}
  for A,phrase in [(27,en),(30,fi)]:
   s=normalize(phrase,A);crib=s[:6];assert len(crib)==6
   # Fixed field padding belongs to the frozen grammar, not to recovered text.
   header=(s+' record declaration witness '*4)[:24] if A==27 else (s+' tieto asia merkintä '*4)[:24]
   assert len(header)==24 and normalize(header,A).replace(' ','') # legal characters
   # Construct the remaining fixed spans and blank-field witness values.
   root=header[:2];B=root+('z' if header[2]!='z' else 'x')+'aa';C=B+'caaa';D=C+'daaaaaaaaaa';assert len(B)==5 and len(C)==9 and len(D)==20
   texts=['']*9
   for b in range(9):
    if b<3:pref=header+'abc'[b]
    elif b==3:pref=B+'a'
    elif b==5:pref=B+'b'
    elif b==4:pref=C+'c'
    else:pref=D+'abc'[b-6]
    texts[b]=(pref+' '+('payload '*30 if A==27 else 'sisältö '*30))[:L[b]]
   for i,j,f in TREE:assert texts[i][:f]==texts[j][:f] and texts[i][f]!=texts[j][f],(tid,A,i,j,f)
   row['openings'][str(A)]=crib;row['witnesses'][str(A)]=dict(header24=header,body_prefixes=[s[:25] for s in texts],all_36_tree_checks=True)
  out.append(row)
 return out

FORMULAS={27:[
 'once upon a time','in the beginning','dear sir','dear madam','to whom it may concern','our father who art in heaven','hail mary full of grace','i believe in god','hear o israel','thus saith the lord','it came to pass','and it came to pass','o lord our god','in the name of the father','let us pray','my dear friend','my dearest','dear brother','dear sister','i write to you','i have the honour','i am writing','this is to certify','be it known','know all men','here lies','here rests','sacred to the memory','remember that','memento mori','all that is','as above so below','true without falsehood','take of the','take one part','let it be','on this day','in witness whereof','i hereby declare','we the undersigned','i solemnly swear','listen to my','sing o goddess','tell me muse','arm and the man','in days of old','long long ago','there was once','there lived a','it was a','now it happened','at that time','the word of','the lord is my shepherd','blessed are the','i saw the','i heard a','i know the','i tell you','my father','my mother','in a hole','call me ishmael','all happy families','it is a truth','whether i shall','it was the best'],
30:[
 'olipa kerran','oli kerran','alussa oli','alussa loi jumala','isä meidän joka olet taivaissa','terve maria','minä uskon jumalaan','kuule israel','näin sanoo herra','ja tapahtui niinä päivinä','rukoilkaamme','herran nimeen','jumalan nimeen','pyhän hengen nimeen','rakas ystävä','rakas veli','rakas sisar','hyvä herra','hyvä rouva','hyvät ystävät','kirjoitan sinulle','minä kirjoitan','minä ilmoitan','täten todistan','tiedoksi kaikille','tässä lepää','tässä makaa','hänen muistolleen','muista että','ota yksi osa','otetaan yksi','sekoita nämä','tänä päivänä','tämän todistukseksi','minä vannon','me allekirjoittaneet','kuule minun','laula minulle','mieleni minun tekevi','aivoni ajattelevi','vaka vanha väinämöinen','siitä vanha väinämöinen','silloin vanha väinämöinen','ennen vanhaan','kauan sitten','oli muinoin','elettiinpä ennen','niin oli ennen','sillä ajalla','siihen aikaan','tämä on','tässä on','minä olen','sinä olet','hän oli','herra on minun paimeneni','autuaita ovat','minä näin','minä kuulin','minä tiedän','sanon teille','minun isäni','minun äitini','rakkaat veljet','veljet ja sisaret','kiitos sinulle']}

def extract(raw,A,book):
 s=re.search(r'\*\*\* START OF .*?\*\*\*',raw);e=re.search(r'\*\*\* END OF .*?\*\*\*',raw)
 if s and e:raw=raw[s.end():e.start()]
 locations=collections.defaultdict(set)
 for m in re.finditer(r'(?:\A|[.!?][\s\"”’\']+)([A-Za-zÄÖÅäöå])',raw):locations[m.start(1)].add('sentence')
 for m in re.finditer(r'(?:\A|\n\s*\n)[\s\"”’\']*([A-Za-zÄÖÅäöå])',raw):locations[m.start(1)].add('paragraph')
 for m in re.finditer(r'(?im)^\s*(?:chapter|book|part|luku|runo|ensimmäinen|toinen|kolmas|[ivxlcdm]{1,8})(?:\s+[^\n]*)?\n+\s*([A-Za-zÄÖÅäöå])',raw):locations[m.start(1)].add('chapter')
 for m in re.finditer(r'(?im)^\s*((?:my dear|dear |rakas |hyvä |rakkaat )[A-Za-zÄÖÅäöå])',raw):locations[m.start(1)].add('letter')
 ans=[]
 for pos,kinds in sorted(locations.items()):
  txt=normalize(raw[pos:pos+160],A)
  if len(txt)>=6:ans.append((txt[:6],dict(book=book,raw_offset=pos,kinds=sorted(kinds))))
 return ans

def run():
 checkpoint('stage1_before');t=time.monotonic();assert not (R/'EYE_FREEZE.json').exists();M=read(R/'COST.json')['M_per_alphabet'];ts=templates();kept=[x for x in ts if x['kept']];rows={};stats={}
 for A in [27,30]:
  entries={}
  def add(c,kind,ref):
   # A normalized full-text sixgram may end in a meaningful separator.
   # Do not strip it by normalizing the already sliced sixgram again.
   c=c if len(c)==6 and all(x in alphabet(A) for x in c) else normalize(c,A)[:6]
   if len(c)<6:return
   if c not in entries:entries[c]=dict(crib=c,provenance=[])
   p=dict(kind=kind,**ref)
   if p not in entries[c]['provenance']:entries[c]['provenance'].append(p)
  for x in kept:add(x['openings'][str(A)],'template',dict(template=x['id']))
  for i,s in enumerate(FORMULAS[A]):add(s,'well_known_formula',dict(index=i,phrase=s,source='Predeclared conventional wording; a hypothesis, not a quotation-based provenance claim'))
  counter=collections.Counter();refs=collections.defaultdict(list);kindcounts=collections.Counter()
  srcs=[(row['book'],(G/f'pg{row["book"]}.txt').read_text(encoding='utf-8-sig')) for row in read(R/'SOURCES.json') if row['A']==A]
  kp=ROOT/('data/reference_texts/kalevala_english_pg5186.txt' if A==27 else 'data/reference_texts/kalevala_finnish_pg7000.txt')
  srcs.append((5186 if A==27 else 7000,kp.read_text(encoding='utf-8-sig')))
  for bid,raw in srcs:
   for c,ref in extract(raw,A,bid):
    counter[c]+=1;kindcounts.update(ref['kinds'])
    if len(refs[c])<3:refs[c].append(ref)
  assert len(counter)>=M,(A,len(counter),M)
  for c,n in sorted(counter.items(),key=lambda x:(-x[1],x[0])):
   if len(entries)>=M:break
   for ref in refs[c]:add(c,'public_opening',dict(frequency=n,**ref))
  assert len(entries)==M
  menu=list(entries.values());random.Random(921020000+A).shuffle(menu)
  for i,e in enumerate(menu):e['index']=i;e['symbols']=sequence(e['crib'],A).tolist()
  rows[str(A)]=menu;stats[str(A)]=dict(M=M,charge_bits=math.log2(M),order_seed=921020000+A,public_distinct_sixgrams=len(counter),boundary_occurrences=dict(kindcounts),template_cribs=len({x['openings'][str(A)] for x in kept}),source_books=[b for b,_ in srcs])
 obj=dict(step=921,alphabets=rows,statistics=stats,templates=ts,personas=sorted({x['persona'] for x in ts}),proposed=len(ts),kept=len(kept),new_kept=sum(x['status']=='NEW' for x in kept),dropped=len(ts)-len(kept))
 write(R/'MENU.json',obj)
 lines=['# Marathon58 B2 opening menu — step921','',f'{M} distinct six-character guesses per alphabet; charge {math.log2(M):.0f} bits per language. OPEN_6 and derived OPEN_SHARED_6 only; no offsets. Four reasoning perspectives of one executor, no subagents.','', 'Novelty is narrowly the concrete form plus literal crib. Generic records, paired headings, ritual formulas and templated prose are already covered by 911/912/M52/904; no new cipher-mechanism claim. Targeted IDEAS and map checks found no prior customs-clearance, harbor-quarantine-recorder, monastic-chapter-rubricator or probate-scrivener persona.','', '|ID|Persona/form|Fixed fields and blank fields|Status|E1 A27 / A30 six-character crib|','|---|---|---|---|---|']
 for x in ts:lines.append('|'+ '|'.join([x['id'],x['persona']+' / '+x['title'],x['fixed_and_blank_fields'],x['status'],repr(x.get('openings',{}).get('27',''))+' / '+repr(x.get('openings',{}).get('30',''))])+'|')
 lines+=['','Kept templates use fixed root[0,2), familyA[2,24) for0/1/2, familyB[2,5) for3..8, familyC[5,9) for4/6/7/8, familyD[9,20) for6/7/8; distinct blank-field initials at each exact fork. MENU.json supplies a concrete legal witness and checks all36 prefix/fork relationships per template/alphabet. These fixed-width grammatical witnesses establish tree compatibility, not natural-language likelihood or a proposed complete plaintext. Pair resemblance is constrained to the exposed tree: W2/E2, W3/E3 cannot be forced to share beyond2/5 respectively.','', 'Fill: deduplicated conventional formulas, then globally most frequent normalized sixgrams at sentence, paragraph, chapter and letter starts in Gutenberg1400/1342/5186 (EN),11940/13920/7000(FI), sorted by frequency then lexical tie. Source URLs/hashes in SOURCES.json and EYE_FREEZE.json. All are book-ID-disjoint from902 T/C/H/P and919. Boundary heuristics and up to three source offsets per entry are serialized. The two private-in-the-experiment positive plants are generated only after freeze from1400/1342 and11940/13920; menu corpora may overlap those books, as authorized.','', 'Every retained crib is randomized by seed921020000+A; menu order is not chosen with solver outcomes. No Noita in-game text or historical-answer artifact is used.','']
 (R/'MENU.md').write_text('\n'.join(lines))
 protocol=dict(modes=['OPEN_6','OPEN_SHARED_6'],search='Unchanged919 exhaustive OPEN_6; OPEN_SHARED_6 exact filtering of its complete full-key/full-text superset, as919. All saved hits retained; no readability selection.',per_entry_cap_seconds=120,M_per_alphabet=M,controls=dict(nulls_per_alphabet=4,entries_per_null=256,plants_per_alphabet=2,entries_per_plant=256,faults_per_plant=1,subsample_seed_base=921030000,plant_seed_base=921040000),positive_books={'27':[1400,1342],'30':[11940,13920]},readability='917 SHA cc686780... A27 report; FI word-hit report only, never selection',eye_file='data/derived/messages.json',machine_cap_seconds=4200,awake_cap_seconds=12600,planning_cap_seconds=3300,labels=['EYE_MENU_EMPTY','EYE_CANDIDATE','B2_UNFIT','FAILED_CONTROL','BUILD_BLOCKED','INCOMPLETE'],depth='Exact initial4-emission route/affine survival; surviving labels classified full-key stage. No B2_UNFIT from uncalibrated depth difference.',independent='checker898 physical re-encryption/recount;64 random zero-entry independent warmcheck919 and stable-order coverage counts per alphabet',null_admission='Requires literal Eye-matched histogram/isomorph/fixed-opening nulls from framing-only inputs before Eye ciphertext access; synthetic919 nulls remain diagnostic unless this requirement is certified.',single_eye_run=True,no_menu_change_after_freeze=True)
 files=[R/'MENU.md',R/'MENU.json',R/'PINS.json',R/'COST.json',R/'SOURCES.json',R/'NULL_INPUTS.json']+list((ROOT/'scripts').glob('b2_eye_crib*.py'))
 write(R/'EYE_FREEZE.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),raw_eye_files_opened=0,protocol=protocol,files={str(p.relative_to(ROOT)):sha(p) for p in files},nulls=read(R/'NULL_INPUTS.json'),reference_texts={str(kp.relative_to(ROOT)):sha(kp) for kp in [ROOT/'data/reference_texts/kalevala_english_pg5186.txt',ROOT/'data/reference_texts/kalevala_finnish_pg7000.txt']},menu_sha256=sha(R/'MENU.json'),menu_md_sha256=sha(R/'MENU.md')))
 charge('stage1_menu_freeze',time.monotonic()-t);checkpoint('stage1_complete',M=M,proposed=len(ts),kept=len(kept),new=sum(x['status']=='NEW' for x in kept),menu_sha256=sha(R/'MENU.json'))
if __name__=='__main__':run()
