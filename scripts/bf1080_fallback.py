from bf1080_campaign import *
def finnish():
 clock('stage4_finnish_prepare_before');old=OLD/'finnish/cohorts/ROTATE7/PILOT_INPUT1076.json';entries=read(old)['entries'];assert len(entries)==4
 for e in entries:
  for key in ['input','null','certificate']:assert sha(ROOT/e[key]['path'])==e[key]['sha256'],('OLD_FI_PIN',key,e['case'])
  e.update(profile='FI_ROTATE7',a=30,adopted_ungraded1076=True)
 write(R/'PILOT_INPUT1080_FI_ROTATE7.json',dict(entries=entries,old_input_seal=pin(old),regenerated=False,answers_read_for_grading=False));write(R/'FINNISH_FREEZE1080.json',dict(status='FROZEN_BEFORE_NEW_SEARCH',model='ROTATE7',a=30,alphabet='abcdefghijklmnopqrstuvwxyzäöå ',selector=pin(OLD/'finnish/SELECTOR1076.json'),search=pin(R/'IMPLEMENTATION1080.json'),budget=pin(R/'SEARCH_BUDGET1080.json'),pilot='Exactly four sealed ungraded1076inputs and nulls;no regeneration. Same1076prose/fork conditioning.',gate='Four new disjoint reserved public Finnish prose books,ifpilotpasses.',owner_rule=read(R/'MODEL1080.json')['owner_rule'],A27v3='N/A,reportonly'))
 clock('finnish_old_inputs_adopted',cases=4);checkpoint('adopt four sealed ungraded Finnish ROTATE7 inputs without regeneration')
def finnish_sources():
 clock('finnish_gate_sources_before');assert read(R/'PILOT1080_FI_ROTATE7.json')['summary']['passed'];ids=[76037,76068,76081,76099];res=read(R/'RESERVATIONS1080.json');prior=read(G/'freshness_1080_inventory.json');assert not set(ids)&set(prior['ids']);rows=[]
 for b in ids:
  assert b in res['reserved_ids'];rawp=G/f'books/PG{b}.raw.txt';raw=rawp.read_text(encoding='utf-8-sig');lang=re.search(r'^Language:\s*(.+)$',raw,re.M);title=re.search(r'^Title:\s*(.+)$',raw,re.M);assert lang and lang[1].strip()=='Finnish';start=re.search(r'\*\*\* START OF .*?\*\*\*',raw);end=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert start and end
  normal=' '.join(re.sub('[^a-zäöå]+',' ',unicodedata.normalize('NFC',raw[start.end():end.start()].lower())).split());assert len(normal)>=25000;p=G/f'books/A30_{b}.txt';p.write_text(normal);assert sha(p)not in prior['hashes'];rows.append(dict(book=b,title=title[1].strip(),role='fresh_Finnish_gate_prose',raw=pin(rawp),normalized=pin(p),characters=len(normal)))
  for e in res['books']:
   if e['book']==b:e.update(A=30,role='fresh_Finnish_ROTATE7_gate_prose')
 write(R/'RESERVATIONS1080.json',res);write(R/'FINNISH_SOURCES1080.json',dict(status='FROZEN_BEFORE_NEW_FINNISH_PLANTS',gate_ids=ids,used_ids=[],books=rows,selection='Full subtitle review before any plant: Ursula tädin onnettomuus and Ryysyläisen vaakuna are novellas; Sydämet and Meidän Herramme pettäjä are prose story collections. Two prospective plays rejected before generation; TITLE_REVIEW1080 preserves the original review. Disjoint numericIDs and normalizedhashes;retainedpublicheaderbytes.'))
 clock('finnish_sources_frozen',books=ids);checkpoint('four fresh reserved Finnish narrative sources before gate plants')
def orders():
 clock('structured_orders_freeze_before');dictionary=Path('/usr/share/dict/words');raw=dictionary.read_bytes();p=G/'public_dictionary_words.txt';p.write_bytes(raw);words=sorted({w.strip().lower()for w in raw.decode().splitlines()if re.fullmatch('[a-z]{7,12}',w.strip())});rng=random.Random(1080500000);keywords=rng.sample(words,8);orders=[];seen=set()
 for label,word,letters in [('alphabetical',None,list(range(27))),('reverse',None,list(reversed(range(27))))]+[('keyword',w,[ABC.index(c)for c in dict.fromkeys(w+ABC)])for w in keywords]:
  t=tuple(letters)
  if t in seen:continue
  seen.add(t);orders.append(dict(index=len(orders),kind=label,keyword=word,letters=letters))
 write(R/'SOURCE_ORDERS1080.json',dict(status='FROZEN_BEFORE_STRUCTURED_PLANTS',idea='new1605',orders=orders,keywords=keywords,word_list=dict(origin='/usr/share/dict/words',public_distribution='macOSpublicdictionarywordlist',local_copy=pin(p)),selection='Sorted unique lowercaseASCII7..12letterwords;random.Random1080500000.sample8;stableunique(keyword+alphabet). Alphabetical and full reverse added;duplicatesremovedbeforeplants.',model='WEAVE3',alphabet=ABC,family_cap_seconds=CAP,K=TOP,search='One serial whole-family run,shared120sbudget. Each order gets remaining time. Certified union requires all order-top5certificates;the maximum of each list is sufficient for globaltop5. One EMPTY order certifies all because legality depends only on the27symbol source set,which every orderpermutes.',order_recovery='Selected source order must equal the planted family order for pilot/gatecredit,besides the owner plaintext/equivalence rule. Equivalent fullglyphkeysallowed.',parent_check='Exact known-parenttextcontainment run over every order under same sharedcap.',selector=pin(OLD/'SELECTOR1076.json'),source_allocation=read(R/'MODEL1080.json')['source_allocation'],seeds='1080223xxxpilot/1080323xxxgate;orderdrawseed+400000',null='Unchanged1076nullkernel,all4nullsrequiredEMPTY;exact parent exclusion certified.'))
 clock('structured_orders_frozen',family_size=len(orders),keywords=keywords);checkpoint('freeze ten structured source orders and whole-family120second search before plants')
if __name__=='__main__':globals()[sys.argv[1]]()
