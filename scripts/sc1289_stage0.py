"""Rebuild validation and the requested H2 Finnish practice marker."""
from sc1289_common import *
from concurrent.futures import ThreadPoolExecutor

def main():
 clock('stage0_begin',True)
 original=read(ROOT/'results/tcstall_1285_20261110/INPUTS.json')['cases']
 rows=[]
 for c,old in zip(read(R/'INPUTS.json')['cases'],original):
  assert c['input']['sha256']==old['input']['sha256']
  rows.append(dict(language=c['language'],sha256=c['input']['sha256'],matches1285=True))
 dump('INPUT_HASH_CHECK',dict(rows=rows))
 with ThreadPoolExecutor(max_workers=2) as pool:
  futures=[pool.submit(launch,'roundtrips',dict(cap=120),'roundtrips'),pool.submit(launch,'prepare_FI83',dict(read(G/'inputs/FI83.json'),cap=600),'baseline')]
  results=[f.result() for f in futures]
 assert results[0][0]['status']=='PASS'
 checkpoint('STAGE0_CONTROLS',roundtrips=3)
 p=dict(read(G/'inputs/FI83.json'),cap=240,toggle='fine_layers',saved_soft=str(G/'outputs/prepare_FI83.json'))
 o,row=launch('marker_H2_FI83',p,'diagnostic')
 passed=o.get('layers',{}).get('completed_depth',0)>=16
 dump('STAGE0',dict(status='PASS' if passed else 'FAIL',known_key_roundtrips=3,input_hashes_match=True,H2_one_layer_tolerance_depths=[16,18,20],marker=o,call=row))
 checkpoint('STAGE0',passed=passed)
 assert passed,'H2_MARKER_FAILED'
 print('STAGE0 PASS',flush=True)
if __name__=='__main__':main()
