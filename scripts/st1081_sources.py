from st1081_common import *
SLOTS={(m,'free',cohort):2*i+j for i,m in enumerate(['NOMOQR','LENSGRAY','STARFIVE','MATRIXCARRY','NOMOXOR','LENSRAY','TERNARY','ROWSHEAR','LENSREV','H27','C82','P','MEM2'])for j,cohort in enumerate(['pilot','gate'])}
def fetch(bid):
 p=G/f'books/pg{bid}.txt';url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
 if not p.exists():
  with urllib.request.urlopen(url,timeout=25)as f:p.write_bytes(f.read())
 raw=p.read_bytes();s=raw.decode('utf-8-sig');title=re.search(r'^Title:\s*(.+)',s,re.M);language=re.search(r'^Language:\s*(.+)',s,re.M);start=re.search(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK[^\n]*\n',s);end=re.search(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK',s);assert start and end,'MissingPGboundaries'
 body=unicodedata.normalize('NFKD',s[start.end():end.start()].lower()).encode('ascii','ignore').decode();norm=re.sub('[^a-z]+',' ',body).strip();assert len(norm)>25000,'Source too short';np=G/f'books/A27_{bid}.txt';np.write_text(norm);ratio=sum(len(z)>55 for z in body.splitlines())/max(1,sum(bool(z.strip())for z in body.splitlines()))
 return dict(book=bid,title=title[1].strip()if title else None,language=language[1].strip()if language else None,url=url,raw=pin(p),normalized=pin(np),collapsed_sha256=hashlib.sha256(norm.replace(' ','').encode()).hexdigest(),normalized_newline_sha256=hashlib.sha256((norm+'\n').encode()).hexdigest(),characters=len(norm),long_line_fraction=ratio)
def sources(m,mode,cohort):
 path=R/f'{m}_{mode}_{cohort}_SOURCE1081.json'
 if path.exists():return read(path)['books']
 slot=SLOTS[m,mode,cohort];reserved=read(R/'RESERVATIONS1081.json')['reserved_ids'];candidates=reserved[20*slot:20*slot+20];foreign=read(G/'foreign_union1081.json');old=set(foreign['hashes']);used=set(foreign['ids']);selected=[];rejected=[]
 for bid in candidates:
  assert bid not in used
  try:
   row=fetch(bid);assert row['language']=='English','Not English';assert row['long_line_fraction']>=.45,'Insufficient prose formatting';hs={row['raw']['sha256'],row['normalized']['sha256'],row['collapsed_sha256'],row['normalized_newline_sha256']};assert not hs&old,'Prior source hash collision';selected.append(row);print('SOURCE',m,mode,cohort,bid,row['title'],flush=True)
   if len(selected)==4:break
  except Exception as e:rejected.append(dict(book=bid,error=repr(e)));print('SOURCE_SKIP',bid,str(e),flush=True)
 write(path,dict(machine=m,mode=mode,cohort=cohort,before_any_cohort_plant=True,books=selected,used_ids=[r['book']for r in selected],rejected=rejected,slot=slot,required=4));assert len(selected)==4,'Frozen20candidate source pool exhausted';return selected
if __name__=='__main__':
 for m in ['CYL7','MATRIX9']:sources(m,'free','pilot')
