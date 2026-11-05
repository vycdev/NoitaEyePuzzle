"""Synthetic-only deterministic replay. Never opens or repeats an Eye packet."""
from fm1077_campaign import *
def main():
 clock('synthetic_seed_replay_start');rows=[]
 for path in sorted(R.glob('*_INPUT_SEAL1077.json')):
  seal=read(path);m=seal['machine'];mode=seal['mode'];stage=seal['cohort'];source=read(R/f'{m}_{mode}_{stage}_SOURCE1077.json');cores=None
  if m in NA and m not in ['DTRI','S3C7C41']:cores=next(r for r in read(ROOT/'results/exact_census_1070_20261105/CONTROLS1070.json')['machines']if r['machine']==m)['lawful_core_keys']
  for row in seal['cases']:
   ss=row['seed'];rng=random.Random(ss);b=next(b for b in source['books']if b['book']==row['book']);book=ROOT/b['normalized']['path'];assert sha(book)==b['normalized']['sha256'];text,windows=plaintext(ss,book.read_text());draws=None
   if m in ['DTRI','S3C7C41']:
    packet=str(len(text))+'\n'+'\n'.join(str(len(r))+' '+' '.join(map(str,r))for r in text)+'\n';p=subprocess.run([str(ROOT/'generated/ec1075/ec1075_draw'),m,str(ss+2000)],input=packet,text=True,capture_output=True,timeout=120,check=True);draw=json.loads(p.stdout);draws=draw['draws'];key=draw['key'];assert key is not None
   else:key=rng.choice(cores)+rng.randrange(83)if cores else rng.randrange(DOMAINS[m])
   if mode=='free':sig=list(range(83));random.Random(ss+3000).shuffle(sig);aff=None
   else:aff=[rng.randrange(1,83),rng.randrange(83)];sig=[(aff[0]*y+aff[1])%83 for y in range(83)]
   ct=physical(m,key,text,sig);pi=list(range(83));random.Random(ss+1000).shuffle(pi);nul=[[pi[y]for y in r]for r in ct];answer=dict(key=key,naming=sig,affine=aff,plaintext=text,book=b['book'],windows=windows,conditioning_draws=draws)
   for kind,value in [('plant',dict(ciphertext=ct)),('null',dict(ciphertext=nul)),('answer',answer)]:
    dest=G/f'regenerated/{m}/{mode}/{stage}/{kind}{row["i"]}.json';write(dest,value);assert sha(dest)==row[kind]['sha256'],(path.name,row['i'],kind)
   rows.append(dict(machine=m,mode=mode,cohort=stage,i=row['i'],seed=ss,all_three_hashes_match=True))
 write(R/'SEED_REPLAY1077.json',dict(cases=len(rows),packets=3*len(rows),rows=rows,synthetic_only=True,eye_reads=0));clock('synthetic_seed_replay_complete',cases=len(rows));checkpoint('synthetic seed replay regenerates plants nulls and sealed answers exactly')
if __name__=='__main__':main()
