import json,hashlib,collections,datetime
from consumer696 import validate_pairs
p='/Users/vycdev/code/NoitaEyePuzzle/results/r63_held_out_card_20261030/generated/main/packets.jsonl'
books=[1400,1342,5186,11940,13691,13920,36190,7000,45046]
seen=set();pair=[];inventory=collections.Counter();total=0
for line in open(p):
 x=json.loads(line)
 if x['id'] not in ('R_6_3','K0') or x['control']:continue
 trial=x['trial'];key=(trial,x['id'])
 assert key not in seen;seen.add(key)
 assert x['book']['id']==books[trial%9] and x['language']==('en' if trial%9<3 else 'fi') and x['book']['language']==x['language']
 assert hashlib.sha256(json.dumps(x['pt'],separators=(',',':')).encode()).hexdigest()==x['source_hash']
 if pair and pair[0]['trial']!=trial:
  validate_pairs(pair);assert len(pair)==2;pair=[]
 pair.append(x);inventory[(x['id'],x['language'],x['book']['id'])]+=1;total+=1
validate_pairs(pair);assert len(pair)==2
assert total==8192 and len({t for t,a in seen})==4096
out={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PASS','originals':total,'paired_trials':len(seen)//2,'pair_checks':['actual plaintext','source hash recomputed','initial deck','book metadata and language','trial modulo nine'],'core_pairing_limit':'Common initial deck verified; arm-specific legal action structures not independently regenerated.','inventory':[{'arm':a,'language':l,'book':b,'n':n} for (a,l,b),n in sorted(inventory.items())]}
open('results/r63_english_outlier_leverage_redteam_20261030/PAIRING.json','w').write(json.dumps(out,indent=2)+'\n')
print('PASS',total)
