"""Independent raw-book normalization and planted-window replay after sealing."""
from fn1004_common import *

def main():
 assert(R/'GATE_OUTPUT_SEAL1004.json').exists()
 frozen=read(R/'FREEZE1004.json');books={};rows=[];chars=0
 for b in frozen['source_books']:
  rawpath=G/'books'/f'pg{b["book"]}.txt';plantpath=G/'books'/f'A{b["A"]}_{b["book"]}.txt';assert sha(rawpath)==b['raw_sha256']and sha(plantpath)==b['plant_text_sha256'];raw=rawpath.read_text(encoding='utf-8-sig');start=re.search(r'\*\*\* START OF .*?\*\*\*',raw);end=re.search(r'\*\*\* END OF .*?\*\*\*',raw);body=unicodedata.normalize('NFC',raw[start.end():end.start()].lower());abc=ALPH[b['A']]
  if b['plant_representation']=='R1':text=''.join(c for c in re.sub(r'\s+',' ',body)if c in abc).strip(' ')
  else:text=''.join(c for c in body if c in abc and c!=' ')
  assert text==plantpath.read_text()and hashlib.sha256(text.encode()).hexdigest()==b['plant_text_sha256'];books[b['arm'],b['book']]=text
 for p in read(G/'gate_plans.json'):
  a=p['arm'];i=p['plant'];ans=read(G/'answers'/f'GATE_{a}_{i}.json');src=ans['source'];book=ans['book'];text=books[a,book];out=[[None]*n for n in L]
  for w in src['windows']:
   fragment=text[w['offset']:w['offset']+w['length']];assert len(fragment)==w['length']
   for j,c in enumerate(fragment):assert out[w['body']][w['start']+j]in[None,c];out[w['body']][w['start']+j]=c
  strings=[''.join(x)for x in out];assert strings==src['text'];A=next(b['A']for b in frozen['source_books']if b['arm']==a);assert [[ALPH[A].index(c)for c in row]for row in strings]==ans['text'];chars+=sum(map(len,strings));rows.append(dict(arm=a,plant=i,book=book,characters=sum(map(len,strings)),windows=len(src['windows']),passed=True))
 write(R/'SOURCE_AUDIT1004.json',dict(passed=True,raw_and_plant_hashes=True,independent_raw_normalization=True,literal_source_window_reconstruction=True,books=len(books),plants=len(rows),characters=chars,rows=rows))
if __name__=='__main__':main()
