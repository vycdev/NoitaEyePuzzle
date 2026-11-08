"""Administrative pins and exact old-builder check; no Eye packet access."""
from jf1190_common import *
import shutil

def main():
 clock('stage0_start')
 paths=['scripts/cd1186_sources.py','scripts/cd1186_profile.py','scripts/cd1186_solver.cpp','scripts/cd1186_afhost.cpp','scripts/bk1184_solver.cpp','results/colbeam_1183_20261107/COLUMNCARD1183.json',*[f'results/coldecay_1186_20261108/{x}1186.json' for x in ('PROFILE_PROTOCOL','PROFILE_BANDS','PAIR_BANDS')],'results/m1gate_1189_20261108/RESERVATIONS1189.json','results/lpfront_1188_20261108/RESERVATIONS1188.json','scripts/m74g_1014_v3.py']
 write(R/'PINS1190.json',dict(start_utc=START.isoformat(),deadline_utc=DEADLINE.isoformat(),pins=[pin(p) for p in paths],packet_sha_metadata_only=SHA,readability_rule=RULE,Eye_bytes_read=False,workers=2,library_threads=1,solver_memory_bytes=6*1024**3))
 write(R/'RESERVATIONS1190.json',dict(dev=[1190100000,1190100003],nulls=[1190150000,1190150003],fresh=[1190200000,1190200001],fresh_nulls=[1190250000,1190250001],gate=[1190400000,1190400003],gate_nulls=[1190450000,1190450003],parent_nulls=[1190300000,1190300003],random_start=1190600000,books=[dict(book=1400,language='EN'),dict(book=11940,language='FI')],scope='Same public books as1186; independently seeded segmented windows, not new books. Neighbor reservations read as metadata only.'))
 old=read(ROOT/'results/coldecay_1186_20261108/SOURCES1186.json')
 for x in old['books']:
  for label in ('raw','body'):
   src=Path('/Users/vycdev/code/NoitaEyePuzzle-lane3')/x[label]['path'];dst=G/f"books/PG{x['book']}.{'raw'if label=='raw'else'body'}.txt"
   assert src.is_file(),src
   data=src.read_bytes();assert hashlib.sha256(data).hexdigest()==x[label]['sha256'];dst.write_bytes(data);x[label]=pin(dst)
 old.update(source_freshness='Same books and builder as1186; new1190draws are held-out windows only in seed, may overlap prior windows.');write(R/'SOURCES1190.json',old)
 from jf1190_sources import source_packet
 from jf1190_profile import statistic,features,encode_profile,summarize
 bands=read(ROOT/'results/coldecay_1186_20261108/PROFILE_BANDS1186.json')['bands'];checks=[]
 for family,fi,expected in [('T0',0,200),('M1-3',2,25)]:
  vs=[];mask=0
  for i in range(200):
   seed=1186600000+10000*fi+i;pt,_=source_packet('EN',seed);ct=encode_profile(pt,family,seed+9000000);vs.append(features(statistic(ct)));mask+=([a==b for a,b in zip(ct[0][:49],ct[1][:49])]==MASK)
  got=summarize(vs);assert got==bands[family]['EN'];assert mask==expected
  checks.append(dict(family=family,packets=200,mask_pass=mask,K_band=[got[0]['q005'],got[0]['q995']],all_bands_exact=True))
 write(R/'BUILDER_CHECK1190.json',dict(status='PASS',checks=checks,Eye_bytes_read=False))
 clock('stage0_complete')
if __name__=='__main__':main()
