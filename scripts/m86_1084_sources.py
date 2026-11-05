from m86_1084_common import *
def fetch(bid):
 p=G/f'books/PG{bid}.raw.txt';url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
 if not p.exists():
  with urllib.request.urlopen(url,timeout=20)as f:p.write_bytes(f.read())
 raw=p.read_text(encoding='utf-8-sig');title=re.search(r'^Title:.*?(?=\n\n)',raw,re.M|re.S);lang=re.search(r'^Language:\s*(.+)',raw,re.M);assert lang and lang[1].strip()=='English','Not English';title=title[0]if title else'UNKNOWN'
 assert not re.search(r'\b(poems?|poetry|verse|fables|plays?|dictionary|songs|nonsense|phrasebook|index|indices|sonnets?|hymns?|dramatic|tragedy|comedy|ballads?|handbook|manual|bibliography|catalogue)\b',title,re.I),'Not prose title'
 start=re.search(r'\*\*\* START OF .*?\*\*\*',raw);end=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert start and end,'Public boundaries'
 body=unicodedata.normalize('NFKD',raw[start.end():end.start()].lower()).encode('ascii','ignore').decode();norm=re.sub('[^a-z]+',' ',body).strip();assert len(norm)>25000,'Source too short';ratio=sum(len(z)>55 for z in body.splitlines())/max(1,sum(bool(z.strip())for z in body.splitlines()));assert ratio>=.45,'Insufficient prose formatting';np_=G/f'books/A27_{bid}.txt';np_.write_text(norm)
 return dict(book=bid,title=title,language='English',url=url,raw=pin(p),normalized=pin(np_),collapsed_sha256=hashlib.sha256(norm.replace(' ','').encode()).hexdigest(),normalized_newline_sha256=hashlib.sha256((norm+'\n').encode()).hexdigest(),characters=len(norm),long_line_fraction=ratio)
def sources(m,phase):
 path=R/f'{m}_{phase}_SOURCE1084.json'
 if path.exists():return read(path)['books']
 slot=2*MODELS.index(m)+(phase=='gate')if m in MODELS else 8+2*['RANK7','FOLD11'].index(m)+(phase=='gate');res=read(R/'RESERVATIONS1084.json');pool=res['reserved_ids'][40*slot:40*slot+40];foreign=read(G/'foreign_union1084.json');old=set(foreign['hashes']);used=set(foreign['ids']);selected=[];rejected=[]
 for bid in pool:
  assert bid not in used
  try:
   row=fetch(bid);assert not {row['raw']['sha256'],row['normalized']['sha256'],row['collapsed_sha256'],row['normalized_newline_sha256']}&old,'Prior source hash collision';selected.append(row);print('SOURCE',m,phase,bid,row['title'].replace('\n',' '),flush=True)
   if len(selected)==4:break
  except Exception as e:rejected.append(dict(book=bid,error=repr(e)));print('SOURCE_SKIP',bid,str(e),flush=True)
  write(path,dict(model=m,phase=phase,before_cohort_plants=True,books=selected,used_ids=[b['book']for b in selected],rejected=rejected,slot=slot))
 write(path,dict(model=m,phase=phase,before_cohort_plants=True,books=selected,used_ids=[b['book']for b in selected],rejected=rejected,slot=slot));assert len(selected)==4,'Frozen40source candidates exhausted'
 res['used_ids']=sorted(set(res['used_ids'])|{b['book']for b in selected});write(R/'RESERVATIONS1084.json',res);checkpoint(f'{m} {phase} disjoint public prose books before plants');return selected
