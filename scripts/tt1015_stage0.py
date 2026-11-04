"""Pin frozen puzzle components and replay one certified truth and Eye call."""
from tt1015_common import *
from tt1015_search import call
from tq1011_packet import parse_input,witnesses
from tq1011_certificate import certificate,passes
import shutil
OLD=ROOT/'results/tolerant_gate98_1011_20261104'
def main():
 clock('stage0_before');f=read(OLD/'EYE_RUN1011.json');pins=[]
 paths=[OLD/x for x in ['LADDER_RULES1011.json','GATE1011.json','EYE_RUN1011.json','GATE_PUSHED1011.json','EYE_INPUT_SEAL1011.json','EYE_A30_OUTPUT_SEAL1011.json','EYE_A30_NULLS_OUTPUT_SEAL1011.json','EYE_NULL_CERTIFICATES1011_30.json','GATE_A30_OUTPUT_SEAL1011.json','REQUEST_DRAFT_1011.json']]
 paths += [ROOT/p for p in f['scripts']]
 paths += [ROOT/p for p in ['scripts/nr1010_tree.py','scripts/m72_1002_tree.py','scripts/m72_1002_extract.py','scripts/fw1009_wordstarts.py','scripts/fw1009_extract.py','scripts/efrt959_nulls.py','scripts/efrt959_null_extensions.py','scripts/tol1001_physical.py','results/natural_redteam_1010_20261104/PIPELINE_CERT1010.md','results/marathon72_1002_20261104/COUNTS1002.json','results/finnish_wordstart_1009_20261104/WORDSTART_COUNTS1009.json','results/marathon72_1002_20261104/PROPOSALS1002.json','results/finnish_natural_1004_20261104/MENU1004.json']]
 for p,h in f['scripts'].items():assert sha(ROOT/p)==h,p
 for s in read(ROOT/'results/marathon72_1002_20261104/PROPOSALS1002.json')['sources']:
  p=ROOT/s['path'];p=LANE3/s['path'] if '/generated/'in str(p) else p
  assert sha(p)==s['sha256'];paths.append(p)
 for p in paths:pins.append(dict(path=str(p),sha256=sha(p),bytes=p.stat().st_size))
 for name in ['engine','null1011.dylib']:
  shutil.copy2(OLD/'generated'/name,G/name);pins.append(dict(path=str(OLD/'generated'/name),sha256=sha(G/name)))
 assert sha(G/'engine')==f['binary_sha256']
 for t in f['tables']:
  p=OLD/f'generated/tables/{t["A"]}_M61_A4.actions';assert sha(p)==t['sha256'];shutil.copy2(p,G/'tables'/p.name);pins.append(dict(path=str(p),sha256=sha(p)))
 write(R/'PINS1015.json',dict(pins=pins,input_allowlist='Exact named historical components, source specs, normalized windows and menus in1002/1004/1009; committed source/freeze/reservation metadata only for freshness; no1013/1014runtime outputs',owned=['scripts/tt1015_*',str(R.relative_to(ROOT)),'notes/TOLERANT_WINDOWS_20261104.md','required shared ledger/README/map folds'],start_utc=START.isoformat(),workers=1))
 grade=read(OLD/'GATE_RESULT1011.json')['arms'][1]['grades'][0];name=grade['selected_call'];d=parse_input(OLD/'generated/inputs'/(name+'.in'))
 s,hs=call('S0_'+name,d['A'],d['ct'],d['crib'],e=d['e'],orth=bool(d['orth']),cap=d['cap'],fixed=d['fixed'],domains=d['domains'])
 assert witnesses(OLD/'generated/outputs'/(name+'.jsonl'))==sorted(hs,key=lambda h:(h['w'],h['q']))
 c=certificate(min(hs,key=lambda h:(h['w'],h['q'])),read(OLD/'generated/answers/GATE_A30_0.json'),d['ct'],30);assert passes(c)
 en='EYE_A30_real_m0000';d=parse_input(OLD/'generated/inputs'/(en+'.in'))
 es,eh=call('S0_'+en,d['A'],d['ct'],d['crib'],e=d['e'],orth=bool(d['orth']),cap=d['cap'],fixed=d['fixed'],domains=d['domains']);old=[json.loads(x)for x in(OLD/'generated/outputs'/(en+'.jsonl')).read_text().splitlines()][-1]
 assert es['status']==old['status']=='EMPTY' and es['exhaustive'] and not eh
 write(R/'REPLAY1015.json',dict(truth=s,certificate=c,eye=es,eye_same_verdict=True,credit='replay only'))
 clock('stage0_replay_checkpoint',pins=len(pins),truth_keys=len(hs),eye_keys=len(eh))
if __name__=='__main__':main()
