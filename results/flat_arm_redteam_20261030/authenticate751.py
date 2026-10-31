from audit751 import *
import subprocess

def filepin(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1<<20),b''):h.update(b)
 return {'path':str(p),'bytes':p.stat().st_size,'sha256':h.hexdigest()}
def main():
 clock('authentication_before_pilot');old=ROOT/'results/sticky_class_dose_20261030';pins=[]
 for name in ['source748.cjs','machine740.cjs','THEORY.md','PROTOCOL.json','FREQUENCIES.json','EYE_CARD_TARGETS.json']:
  p=old/name;v=filepin(p);blob=subprocess.check_output(['git','show','HEAD:'+str(p.relative_to(ROOT))],cwd=ROOT);v['committed_git_sha256']=hashlib.sha256(blob).hexdigest();assert v['sha256']==v['committed_git_sha256'];pins.append(v)
 expected={pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/repeat_map_delay_tension_20261030/generated/main/rows.jsonl'):'11e3409d6e6a93d1f0996c4d44eec376669b3341451430d491b11e22847ed966',pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/r63_held_out_card_20261030/generated/main/rows.jsonl'):'851419cf9a681559d960697e6df3bdc6e37f0f18437820916dcb2e1d7998f033'}
 rows=[]
 for p,sha in expected.items():v=filepin(p);assert v['sha256']==sha;v['lineage_match']=True;rows.append(v)
 save('AUTHENTICATION.json',{'status':'DONE','committed_inputs':pins,'read_only_lane1_rows':rows,'MACHINE_IDENTITY_present':(old/'MACHINE_IDENTITY.json').exists(),'raw_Eye_reads':0,'raw_Eye_hashes':0});clock('authentication_checkpoint')
if __name__=='__main__':main()
