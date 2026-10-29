"""Safe complete regeneration into one new ignored destination."""
import common as C
from common import *
import decisions as D
import run as R
def replay(tag):
 assert tag and tag.replace('_','').replace('-','').isalnum();dest=GEN/tag;assert not dest.exists();dest.mkdir();(dest/'tmp').mkdir();(dest/'cache').mkdir()
 C.GEN=dest;R.GEN=dest;D.GEN=dest;D.S.GEN=dest;R.checkpins();clock('Safe replay before '+tag)
 dev=read('DEVELOPMENT.json');scr=read('SCREEN.json');stages=[('development',balanced(283010000,8),ARMS,'development',['TB8','SP0'])]
 if dev['selected']:stages.append(('screen',balanced(283100000,16),dev['selected'],'screen',[]))
 if scr.get('advanced'):stages.append(('calibration',balanced(283150000,32),scr['advanced'],'pilot',[]))
 if (OUT/'PILOT_CLOSED_SEAL.json').exists():stages.append(('pilot',balanced(283200000,32),scr['advanced'],'pilot',[]))
 checks=[]
 for name,trials,arms,kind,extra in stages:
  qs=C.node([dict(id=a,trial=t,stage=name,control=False) for t in trials for a in ['TB3',*arms,*extra]],name,1800);seal=read(name.upper()+'_CLOSED_SEAL.json');packet=pin(dest/(name+'_packets.jsonl'));assert packet['sha256']==seal['files'][0]['sha256']
  ss=D.scores([q for q in qs if q['id'] not in ['TB8','SP0']]);score=dest/(name+'_scores.jsonl')
  with score.open('x') as f:
   for s in ss:f.write(json.dumps(clean(s),separators=(',',':'))+'\n')
  assert pin(score)['sha256']==seal['files'][1]['sha256'];assert clean(D.finalize(ss,kind,arms))==read(name.upper()+'.json');checks.append(dict(stage=name,packets=len(qs),packet_sha256=packet['sha256'],score_sha256=pin(score)['sha256'],summary_exact=True))
 subprocess.run(['clang++','-O2','-std=c++17',str(OUT/'theory.cpp'),'-o',str(dest/'theory')],check=True,env=C.env())
 with (dest/'toy_raw.json').open('x') as f:subprocess.run([str(dest/'theory')],stdout=f,check=True,timeout=1800,env=C.env())
 assert pin(dest/'toy_raw.json')['sha256']==read('THEORY.json')['raw']['sha256'];R.checkpins()
 p=OUT/(tag.upper()+'_REPLAY_RECEIPT.json');assert not p.exists();save(p.name,dict(status='PASS',destination=str(dest),checks=checks,theory_exact=True,original_outputs_unchanged=True));clock('Safe replay checkpoint '+tag)
if __name__=='__main__':replay(sys.argv[1])
