"""Exact old-seed reproduction, source reservations, and resource pins."""
from fd1194_common import *
from fd1194_sources import source_packet,Corpus
from fd1194_profile import statistic,features,encode_profile,summarize
import numpy as np,urllib.request

TARGET=[50,3,8,12,16,9,2,28,22,4,29,17]
def main():
 clock('stage0_start')
 paths=['scripts/jf1190_stage0.py','scripts/jf1190_stage1.py','scripts/jf1190_profile.py','scripts/jf1190_sources.py','scripts/kc1106_model.py','scripts/kb1185_engine.cpp','scripts/kb1185_cp.py','results/jointfit_1190_20261108/JOINTFIT_PROTOCOL1190.json','results/jointfit_1190_20261108/JOINTFIT1190.json','results/jointfit_1190_20261108/BUILDER_CHECK1190.json','scripts/m74g_1014_v3.py']
 write(R/'PINS1194.json',dict(start_utc=START.isoformat(),deadline_utc=DEADLINE.isoformat(),pins=[pin(p)for p in paths],workers=2,library_threads=1,memory_cap=6*1024**3,Eye_bytes_read=False))
 write(R/'RESERVATIONS1194.json',dict(dev=[1194100000,1194100099],nulls=[1194150000,1194150099],fresh=[1194200000,1194200099],fresh_nulls=[1194250000,1194250099],gate=[1194400000,1194400003],gate_nulls=[1194450000,1194450003],parent_nulls=[1194300000,1194300003],random=[1194600000,1194699999],books=[76205,45046],scope='Held out from1190 books1400/11940; reused elsewhere in project, not globally fresh. No protected concurrent paths inspected.'))
 old=read(ROOT/'results/jointfit_1190_20261108/SOURCES1190.json')
 write(R/'SOURCES1194.json',old)
 bands=read(ROOT/'results/coldecay_1186_20261108/PROFILE_BANDS1186.json')['bands'];checks=[]
 for fam,fi,expected in [('T0',0,200),('M1-3',2,25)]:
  vs=[];mask=0
  for i in range(200):
   seed=1186600000+10000*fi+i;pt,_=source_packet('EN',seed);ct=encode_profile(pt,fam,seed+9000000);vs.append(features(statistic(ct)));mask+=([a==b for a,b in zip(ct[0][:49],ct[1][:49])]==MASK)
  got=summarize(vs);assert got==bands[fam]['EN'];assert mask==expected
  checks.append(dict(family=fam,packets=200,mask_pass=mask,K_band=[got[0]['q005'],got[0]['q995']],all_bands_exact=True))
 original=read(ROOT/'results/jointfit_1190_20261108/BUILDER_CHECK1190.json');assert checks==original['checks']
 recounted=[]
 for row in read(ROOT/'results/jointfit_1190_20261108/JOINTFIT1190.json')['rows']:
  for lang,z in row['languages'].items():
   x=read(ROOT/f'generated/jf1190/outputs/main_{row["name"]}_{lang}.json');a=np.asarray(x['features']);lo=np.quantile(a,.025,axis=0,method='inverted_cdf');hi=np.quantile(a,.975,axis=0,method='inverted_cdf');compatible=bool(np.all((lo<=TARGET)&(TARGET<=hi)));inside=np.all((a>=lo)&(a<=hi),axis=1);joint=int((inside&np.array(x['mask'])).sum())if compatible else 0
   assert [list(p)for p in zip(lo.tolist(),hi.tolist())]==z['bands'];assert joint==z['joint_pass'];assert sum(x['mask'])==z['mask_pass'];assert compatible==z['target_compatible']
   recounted.append(dict(name=row['name'],language=lang,joint=joint,mask=sum(x['mask'])))
 write(R/'BUILDER_CHECK1194.json',dict(status='PASS',original_seed_checks=checks,original_joint_decisions=recounted,original_packets=3200,Eye_bytes_read=False))
 books=[]
 for bid,lang in [(76205,'EN'),(45046,'FI')]:
  dst=G/f'books/PG{bid}.raw.txt';url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
  if bid==76205:
   src=ROOT/'generated/kb1185/books/PG76205.raw.txt';dst.write_bytes(src.read_bytes())
  else:dst.write_bytes(urllib.request.urlopen(url,timeout=45).read())
  raw=dst.read_text(encoding='utf-8-sig');a=re.search(r'\*\*\* START OF .*?\*\*\*',raw);z=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert a and z
  header=raw[:a.start()];language=re.search(r'^Language:\s*(.+)',header,re.M);assert language and ('English'if lang=='EN'else'Finnish')in language[1]
  bp=G/f'books/PG{bid}.body.txt';bp.write_text(raw[a.end():z.start()]);books.append(dict(book=bid,language=lang,raw=pin(dst),body=pin(bp),url=url))
 write(R/'SOURCES1194.json',dict(books=books,source_law='Unchanged1190 segmented word-boundary tree/mask/copy source.',freshness='Books held out from1190; both reused in earlier research. New1194 seeds; windows may overlap historical draws.'))
 Corpus.cache_clear();clock('stage0_complete')
if __name__=='__main__':main()
