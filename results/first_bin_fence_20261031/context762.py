print('762_CONTEXT_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from base762 import *
import decision762 as V

def values():
 plain=[];seen=set()
 for s in rows(OLD/'generated/main/sources.jsonl'):
  if s['w']!=2:continue
  assert s['trial'] not in seen;seen.add(s['trial']);n=0
  for i,j,f in S.TREE:
   for g in range(1,5):
    t=f+g
    if t<min(L[i],L[j]):n+=s['pt'][i][t]==s['pt'][j][t]
  plain.append(n)
 oldrows=list(rows(OLD/'generated/main/rows.jsonl'));cts={}
 for arm in ['K0_w2','R_6_3_w2']:
  v=[sum(r['lag'][:4]) for r in oldrows if r['id']==arm];cts[arm]=dict(n=len(v),median=statistics.median(v))
 path=R.LANE1/'results/eye_return_ties_20261030/generated/screen/rows.jsonl';screen={}
 if path.exists():
  vals={w:[] for w in [0,1,2]}
  for r in rows(path):
   if r.get('machine')=='K0' and r.get('w') in vals and r.get('placement')=='SITES':vals[r['w']].append(sum(r['lag'][0:4]))
  for w,v in vals.items():assert v;screen[str(w)]=dict(n=len(v),median=statistics.median(v))
 else:screen=dict(status='NOT_RUN',blocker='named saved synthetic screen rows absent; original screen is not regenerated or regraded')
 return dict(status='LATE_DESCRIPTIVE',gate_input=False,ordering='after final labels and first delivery commit; no allocation, rule or measurement changes',saved_w2_plaintext_bin1=dict(n=len(plain),median=statistics.median(plain)),saved_cipher_bin1=cts,saved_K0_screen_bin1=screen,owner_screen_claim=[5.5,10.5,14],correction='The saved SITES screen medians are5.5/10.5/13;14 is the separate759 main width2 median.',method='new direct same-clock equality loops at each committed fork; raw lag1-4 sums for ciphertext and synthetic screen rows')

def recount():
 clock('late_owner_context_recount_start');receipt=values();assert receipt['saved_w2_plaintext_bin1']['median']==23;assert [receipt['saved_cipher_bin1'][a]['median'] for a in ['K0_w2','R_6_3_w2']]==[14,3]
 if 'status' not in receipt['saved_K0_screen_bin1']:assert [receipt['saved_K0_screen_bin1'][str(w)]['median'] for w in [0,1,2]]==[5.5,10.5,13]
 save('OWNER_CONTEXT_RECOUNT.json',receipt);second=values();assert canon(receipt)==canon(second);save('generated/empty_rebuild/owner_context_recount.json',second)
 p=ROOT/'notes/FIRST_BIN_FENCE_20261031.md';text=p.read_text();marker='Unbuilt agent-only ideas, ranked by cheapness times plausibility:'
 note='A final LATE_DESCRIPTIVE recount, performed after the label was sealed, confirms saved width-2 plaintext first-bin ties = 23 and main K0/R_6_3 ciphertext medians = 14/3 (n = 1,536 each). It corrects one contextual number: the K0 SITES screen medians at widths 0/1/2 are 5.5/10.5/13 (n = 64 each). The value 14 is the separate main-cohort width-2 median. These are separate direct equality and raw-lag recounts, rebuilt identically, and they change no allocation, rule, label or score. See [OWNER_CONTEXT_RECOUNT.json](../results/first_bin_fence_20261031/OWNER_CONTEXT_RECOUNT.json).\n\n'
 assert marker in text;p.write_text(text.replace(marker,note+marker))
 repair=read(D/'REPAIRS.json')
 if not any(e.get('repair')==2 and e.get('kind')=='no_value' for e in repair['events']):repair['events'].append(dict(kind='no_value',repair=2,values_changed=False,stage='late_descriptive_owner_context',reason='A pre-output assertion assumed the owner screen width2 median14. Separate counting found13. Remove the assumed expected value, report13 with its scope, and preserve the failed log. Existing scientific rows and all recalculated statistics are unchanged; no cohort redraw or rule change.'))
 repair['no_value_repairs']=2;save('REPAIRS.json',repair);s=state();s['no_value_repairs']=2;seal(s);label=V.finalizer(read(D/'MAIN_TABLES.json'));assert label==read(D/'FINAL_LABEL.json')['label'];assert V.renderer(read(D/'MAIN_TABLES.json'),label)==(D/'MAIN_TABLES.md').read_text()
 audit=read(D/'FINAL_DELIVERY_AUDIT.json');audit.update(state=s,label=label,ledger_sha256=sha(D/'CONTROL_LEDGER.json'),late_context_values_unchanged=True);save('FINAL_DELIVERY_AUDIT.json',audit)
 pins={f.name:sha(f) for f in D.iterdir() if f.suffix in ('.py','.cpp')};save('FINAL_CODE_PINS.json',dict(files=pins,late_descriptive_only=['checkpoint762.py','late762.py','late_watch762.cpp','context762.py','context_watch762.cpp'],frozen_science_unchanged=read(D/'EMPTY_REBUILD.json')['science_pins_unchanged']))
 manifest=[]
 for f in sorted(G.rglob('*')):
  if f.is_file() and f.suffix!='.log' and not any(part in f.parts for part in ['tmp','cache','empty_rebuild']):manifest.append(dict(path=str(f.relative_to(D)),bytes=f.stat().st_size,sha256=sha(f)))
 save('GENERATED_MANIFEST.json',dict(files=manifest,total_bytes=sum(f['bytes'] for f in manifest),volatile_logs_and_duplicate_empty_rebuild_excluded=True))
 print(canon(receipt),flush=True);clock('late_owner_context_recount_complete',label_unchanged=label)
if __name__=='__main__':globals()[sys.argv[1]]()
