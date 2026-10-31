print('773_BANK_PROOF_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys;from pathlib import Path;sys.path.insert(0,str(Path(__file__).resolve().parent))
from common773 import *
from independent773 import replay
checks=[]
for r in read('RANDOM_ROW_REPLAY.json')['full']:
 k=r['key'];pk=packet(r['tag']);F=set(k['F']);R=set(k['read']);closed=all({u[x] for x in F}==F for u in k['actions']);onehole=len(F)==len(R)+1;labels=set(flatten(pk['ciphertext']));nodoubles=all(all(x!=y for x,y in zip(row,row[1:])) for row in pk['ciphertext']);assert closed and onehole and labels==F and nodoubles and replay(k,r['text'])==pk['ciphertext'];checks.append(dict(tag=r['tag'],draw_index=r['index'],closed_bank=closed,one_hole=onehole,observed_labels_equal_bank=True,no_doubles=True,physical=True,source=r['source']))
save('BANK_PROOF_CHECK.json',checks);clock('stage0_bank_proof_checkpoint')
