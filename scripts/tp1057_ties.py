"""Pinned detector, all-hit six-letter trimming, frozen geometry qualification."""
from tp1057_common import *
class Hit(C.Structure):
 _fields_=[(x,C.c_int)for x in ['i','j','s','t','u','v','d','n','rich','literal']]+[('f',C.c_int*83)]
definitions(ROOT/'scripts/mt1053_ties.py',{'discover','ties'},globals())
def measure(ct,text):
 z=ties(ct);flat=sum(text,[]);true=sum(flat[a]==flat[b]for a,b in z['pairs']);bad=len(z['pairs'])-true
 found=[]
 for ix,h in enumerate(read(R/'GEOMETRY1057.json')['passages']):
  matches=[k for k,v in enumerate(z['passages'])if (v['i'],v['j'],v['d'])==(h['i'],h['j'],h['offset'])and v['s']<=h['start']and v['t']>=h['end']]
  if matches:found.append(dict(window=ix,hits=matches))
 ref=read(R/'PROTOCOL1057.json')['reference']['trimmed_positions'];purity=true/len(z['pairs'])if z['pairs']else 0
 return z,dict(detector_hits=len(z['passages']),found_windows=len(found),window_matches=found,trimmed_positions=z['positions'],true_pairs=true,false_pairs=bad,purity=purity,eye_faithful=len(found)>=16 and z['positions']>=ref and purity>=.98)
def main():
 clock('stage1_detector_before');subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/mtn973_detect.cpp'),'-o',str(G/'detect.dylib')],check=True)
 ns=dict(globals(),LENGTHS=L);definitions(ROOT/'scripts/mtn973_independent.py',{'pattern','equivalent','independent_blocks'},ns);rows=[]
 for c in read(R/'DEV_SEAL1057.json')['cases']:
  if c['construction']!='BUILT':rows.append(dict(c,eye_faithful=False));continue
  p=read(c['input']['path']);answer=read(c['answer']['path']);z,m=measure(p['ct'],answer['text']);assert z['passages']==ns['independent_blocks'](p['ct']);dest=G/f'inputs/dev_m{c["margin"]}_{c["case"]}_ties.json';write(dest,z);rows.append(dict(m,margin=c['margin'],case=c['case'],ties=pin(dest),detector_independent_agreement=True))
 good=[m for m in [0,6,12]if len([r for r in rows if r['margin']==m and r['eye_faithful']])==2];chosen=min(good)if good else None
 write(R/'VISIBILITY1057.json',dict(status='EYE_FAITHFUL'if good else'VISIBILITY_GAP',chosen_margin=chosen,reference=read(R/'PROTOCOL1057.json')['reference'],rows=rows,detector=pin(ROOT/'scripts/mtn973_detect.cpp'),binary=pin(G/'detect.dylib'),stage2_admitted=bool(good)))
 clock('stage1_checkpoint',status='EYE_FAITHFUL'if good else'VISIBILITY_GAP',chosen_margin=chosen,rows=rows)
if __name__=='__main__':main()
