from rsync997_common import *
import urllib.request,unicodedata

def fetch(alpha,bid,min_chars=50000):
 p=G/'books'/f'pg{bid}.txt';url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
 if not p.exists():
  request=urllib.request.Request(url,headers={'User-Agent':'NoitaEyePuzzle-local-hobby-research/1.0'})
  with urllib.request.urlopen(request,timeout=30)as response:p.write_bytes(response.read())
 raw=p.read_text(encoding='utf-8-sig');a=re.search(r'\*\*\* START OF .*?\*\*\*',raw);z=re.search(r'\*\*\* END OF .*?\*\*\*',raw)
 lang=re.search(r'^Language:\s*(.*)',raw,re.M);title=re.search(r'^Title:\s*(.*)',raw,re.M)
 assert a and z and lang and lang[1].strip()==('English'if alpha=='A27'else'Finnish'),'LANGUAGE_OR_FRAMING'
 text=''.join(c for c in unicodedata.normalize('NFC',raw[a.end():z.start()]).lower()if c in ALPH[alpha]);assert len(text)>=min_chars,'SOURCE_SHORT'
 (G/'books'/f'{alpha}_{bid}.txt').write_text(text)
 return dict(book=bid,alphabet=alpha,title=title[1].strip()if title else'',url=url,raw_sha256=sha(p),normalized_sha256=hashlib.sha256(text.encode()).hexdigest(),collapsed_sha256=hashlib.sha256(' '.join(text.split()).encode()).hexdigest(),characters=len(text))
def main():
 inv=read(R/'SOURCE_INVENTORY997.json');ids=set(inv['excluded_ids']);hashes=set(inv['excluded_hashes']);ids.update([4980,2917,11940,13593])
 candidates={'A27':list(range(71101,71251)),'A30':list(range(79401,79601))}
 write(R/'GATE_SOURCE_PLAN997.json',dict(candidates=candidates,selection='First4 metadata-valid>=50000-character books for each needed alphabet; IDs and raw/exact/collapsed hashes disjoint from506 committed public-source manifests including994. No ciphertext/score supplied during source selection.',inventory_sha256=sha(R/'SOURCE_INVENTORY997.json'),before_gate_plants=True))
 needed=sorted({'A'+str(__import__('rsync997_extended').AA[r['index']])for r in read(R/'SCREEN997.json')['rows']if r['label']=='MECH_COMPATIBLE'})
 chosen={};rows=[]
 for alpha in needed:
  chosen[alpha]=[]
  for bid in candidates[alpha]:
   if bid in ids:continue
   try:
    row=fetch(alpha,bid);assert not hashes.intersection({row[k]for k in['raw_sha256','normalized_sha256','collapsed_sha256']}),'SOURCE_HASH_COLLISION'
    chosen[alpha].append(bid);rows.append(row);hashes.update(row[k]for k in['raw_sha256','normalized_sha256','collapsed_sha256'])
   except Exception as e:rows.append(dict(book=bid,alphabet=alpha,rejected=str(e)))
   clock('fresh_source_checkpoint',alphabet=alpha,book=bid,chosen=len(chosen[alpha]))
   write(R/'GATE_SOURCES997.json',dict(chosen=chosen,rows=rows,complete=False))
   if len(chosen[alpha])==4:break
  assert len(chosen[alpha])==4,('PUBLIC_SOURCE_SELECTION_EXHAUSTED',alpha)
 write(R/'GATE_SOURCES997.json',dict(chosen=chosen,rows=rows,complete=True,inventory_sha256=sha(R/'SOURCE_INVENTORY997.json'),plan_sha256=sha(R/'GATE_SOURCE_PLAN997.json'),metadata_only_selection=True))
if __name__=='__main__':stage('stage3_fresh_sources',main)
