"""Document cache-path repair for the strictly report-only A27 card."""
from ws1093_common import *
def main():
 old=next(p for p in read(R/'EXECUTION_PINS1093.json')['wrappers'] if p['path']=='scripts/ws1093_eye.py')
 oldblob=subprocess.check_output(['git','show','e6e616af3:scripts/ws1093_eye.py']);assert hashlib.sha256(oldblob).hexdigest()==old['sha256']
 patch=subprocess.check_output(['git','diff','HEAD','--','scripts/ws1093_eye.py'],text=True)
 expected="+   if not src.exists():src=ROOT/f'generated/fs1076/books/TRAIN{bid}.txt'"
 assert expected in patch and 'census(' not in patch and 'ranked(' not in patch
 sources=[pin(ROOT/f'generated/fs1076/books/TRAIN{bid}.txt') for bid in [11,84]]
 write(R/'A27_REPORT_ADAPTER1093.json',dict(before_any_eye_access=True,reason='Original1075cache absent; identical declared public PG11/84 inputs available in1076cache. Add fallback path exactly as1091reportadapter; unchanged equations, threshold, selector, census, budget and gate. No Eye class has been opened.',old_wrapper=old,new_wrapper=pin(ROOT/'scripts/ws1093_eye.py'),source_pins=sources,patch=patch,A27_v3_report_only=True))
 checkpoint('document report-only public training cache adapter before Eye access')
def qualify():
 import numpy as np
 import urllib.request,unicodedata
 ns=dict(globals(),np=np,ALPH=ABC,_MODEL=None,urllib=urllib,unicodedata=unicodedata)
 route=read(ROOT/'results/marathon84_1073_20261105/SCORER1073.json')
 failed=G/'readability27.npy'
 initial=pin(failed) if failed.exists() else None
 if failed.exists():(G/'readability27_cached1076.npy').write_bytes(failed.read_bytes())
 defs(ROOT/'scripts/ec1075_campaign.py',{'fetch'},ns)
 sources=[]
 for bid in [11,84]:
  sources.append(ns['fetch'](bid))
 defs(ROOT/'scripts/ec1075_readability.py',{'model','features'},ns);ns['model']()
 expected=read(ROOT/'results/exact_census2_1075_20261105/A27_V3_PIN1075.json')['local_table']['sha256'];assert sha(G/'readability27.npy')==expected
 write(R/'A27_REPORT_QUALIFICATION1093.json',dict(status='PASS',report_only=True,table=pin(G/'readability27.npy'),same_pinned1075_table=True,training=[pin(G/f'books/A27_{b}.txt') for b in [11,84]],sources=sources,equations=pin(ROOT/'scripts/ec1075_readability.py'),initial_cache_precheck=initial,correction='The1076cache uses a different normalization and regenerated80e170ca, not frozen1075table2b01ef8c. The asserted precheck stopped before anyEyeaccess. PublicPG11/84 fetched and normalized by unchanged1075fetch to reproduce the exact pinnedtable. Original adapterreceipt preserved; no solver,selector,gate orEyeclass changed.'))
 clock('A27_report_table_qualified');checkpoint('qualify report-only A27 table from available public cache')
if __name__=='__main__':
 if len(sys.argv)>1:qualify()
 else:main()
