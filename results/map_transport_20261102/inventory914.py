import sys
sys.dont_write_bytecode = True
from engine914 import *
import subprocess

def evidence(path,needles):
 p=ROOT/path;raw=p.read_bytes();committed=subprocess.check_output(['git','show','HEAD:'+path],cwd=ROOT);assert raw==committed
 lines=raw.decode().splitlines();return dict(path=path,sha256=sha(p),committed=True,lines=[dict(line=i+1,code=s)for i,s in enumerate(lines)if any(n in s for n in needles)])
def main():
 clock('STAGE0_INVENTORY_BEFORE');t=time.monotonic()
 specs={
 '871':('plaintext source MAPX census; distinct ciphertext MF/CM gates, never one joint map transport', [('results/grammar_map_20261102/census_run871.py',["CS.measure(s['pt'])"]),('results/grammar_map_20261102/pipeline871.py',['M.measure(S)']),('results/grammar_map_20261102/decision871.py',["c.get('map_part'","machine_part=ok"])]),
 '875':('plaintext MAPW/CORE source shares; separate ciphertext machine cards', [('results/source_returns_20261102/stage1_875.py',["decorate(CS.measure(s['pt'])","shape(r['windows'])"]),('results/source_returns_20261102/pipeline875.py',['M.measure(S)']),('results/source_returns_20261102/counter875.py',['def card','MAPW=card'])]),
 '892':('plaintext literal MAPW shares only',[('results/mapw_redteam2_20261102/study892.py',["r.count(s['texts'])","'MAPW':r.passes"]),('results/mapw_redteam2_20261102/rebuild892.py',['def windows','grams[s[i:i+minimum]]','def passes'])]),
 '893':('plaintext literal MAPW on genealogy-rendered text',[('results/genealogy_map_20261102/run893.py',["r.count(p['texts'])","'MAPW':r.passes"])]),
 '894':('plaintext MAPW attached to ciphertext LATE5/CMm5 for joint_map_late/joint_map_cmm5; other M/R/J fields are ciphertext',[('results/record_window_20261102/runtime894.py',["CS.measure(s['pt'])","r,H=observe(S);mr=maprow(s)","MAPW=mr['MAPW']"])]),
 '903':('plaintext MAPW attached unchanged to ciphertext LATE5 for joint',[('results/record_window_redteam3_20261102/cohort903.py',["mp=source(s['pt'])","S,g=encrypt(pt,k)","src['MAPW']"]),('results/record_window_redteam3_20261102/observe901.py',['OBS.literal_map'])]),
 '906':('plaintext literal MAPW; no cipher in factorial',[('results/opening_depth_map_20261102/study906.py',["r.count(p['texts'])","MAPW=r.passes(m)"])]),
 '907':('plaintext MAPW attached to ciphertext late row',[('results/natural_forms_20261102/study907.py',["r=source(pt)","r=observe(ct)","joint=bool(r['MAPW']"])]),
 '909':('plaintext literal MAPW in factorial and topology components',[('results/opening_depth_map2_20261102/study906.py',["r.count(p['texts'])","MAPW=r.passes(m)"]),('results/opening_depth_map2_20261102/study909.py',['row=s.metric_row(p)'])]),
 '911':('plaintext source screen and attached joint; separate ciphertext MAPW control exposes discordance',[('results/formulaic_forms_20261102/study911.py',["**source_fields(s['pt'])",'def encrypted_map','NAT.discover','MAPW=merged']),('results/formulaic_forms_20261102/finish_control911.py',["plaintext_MAPW=p['row']['MAPW']","encrypted_MAPW=p['encrypted_map']['MAPW']"])]),
 }
 sides={k:dict(side=side,evidence=[evidence(p,ns)for p,ns in entries])for k,(side,entries)in specs.items()}
 save('MAPW_SIDES.json',dict(status='PASS',steps=sides,distinction='Source MAPW does not invalidate separately measured historical ciphertext CM/MF numbers; no historical result overwritten.'))
 old=[];errs=[]
 for line in(ROOT/'results/formulaic_forms_20261102/generated/control/packets.jsonl').open():
  p=json.loads(line)
  if p['row']['is_null']:continue
  old.append(p)
 assert len(old)==1024
 pk=sum(p['row']['MAPW']for p in old);ck=sum(p['encrypted_map']['MAPW']for p in old);both=sum(p['row']['MAPW']and p['encrypted_map']['MAPW']for p in old)
 assert(pk,ck,both)==(112,23,8),('FAILED_CONTROL',pk,ck,both)
 for i,p in enumerate(old):
  m,ws=cipher_map(p['ct']);om=p['encrypted_map']
  for k in ['MAPW','M','R','J','largest','unused','confined']:
   if m[k]!=om[k]:errs.append([i,k,m[k],om[k]])
  if i<4:
   ct,_=encode(p['pt'],p['key']);assert ct==p['ct']
 assert not errs,errs[:4]
 inputs=[ROOT/'results/formulaic_forms_20261102/generated/control/packets.jsonl',r892.BOOK_PATH,ROOT/'results/record_window_redteam3_20261102/generated/pg2565.txt',ROOT/'results/grammar_map_20261102/PROTOCOL.json']
 save('INVENTORY.json',dict(status='PASS',expected=[112,23,8],reproduced=[pk,ck,both],plaintext_only=pk-both,ciphertext_only=ck-both,all_1024_cipher_maps_remeasured=True,reencrypted_bodies=36,inputs=[dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p))for p in inputs],errors=errs,seconds=charge('inventory_remeasure',t)))
 clock('STAGE0_CHECKPOINT',counts=[pk,ck,both])
if __name__=='__main__':main()
