import os,sys,json,statistics,math,hashlib,datetime
from pathlib import Path
os.environ['OPENBLAS_NUM_THREADS']='1';sys.dont_write_bytecode=True
P=Path(__file__).resolve().parent;ROOT=P.parents[1];REF=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/two_class_deck_20261029');sys.path.insert(0,str(P));import step113_independent as I
sys.path.insert(0,str(ROOT/'scripts'));import marathon8b_card_20261029 as C
O=[24,24,24,5,9,5,20,20,20]
def rows(p):
 with open(p) as f:
  for l in f:yield json.loads(l)
def dist(x):
 x=sorted(x);n=len(x);return {'min':x[0],'median':statistics.median(x),'central95':[x[math.ceil(.025*n)-1],x[math.ceil(.975*n)-1]],'max':x[-1]}
diffs=[];maxerr=0;count=0
for stage,level,n in [('confirm',3,16),('pilot',0,8)]:
 scores={(s['trial'],s['m'],s['level']):s for s in rows(REF/'generated'/f'{stage}_scores.jsonl')}
 packets=[q for q in rows(REF/'generated'/f'{stage}_packets.jsonl') if q['m']==16 and q['level']==level][:n]
 for q in packets:
  saved=scores[q['trial'],16,level];ind=I.measure(q,O);sc,_=C.score(q)
  for k in ('flatness','b','bc','T_b','T_bc','EW_b','C6','S2','E8'):
   err=abs(ind[k]-saved[k]);maxerr=max(maxerr,err)
   if err>1e-9:diffs.append([q['trial'],k,ind[k],saved[k]])
  for k in ('passages','extras','max_offsets','closures','closure_status','noncommuting','triangle_agreements','triangle_failures','hits','joint'):
   if sc[k]!=saved[k]:diffs.append([q['trial'],k,sc[k],saved[k]])
  count+=1
fractions=[];cross=[];shuffle=[]
for q in rows(P/'generated/confirm_packets.jsonl'):
 if q['level']!=3:continue
 fav=set(q['key']['favorites']);vals=[v for i,s in enumerate(q['S']) for v in s[O[i]:]];fractions.append(sum(v in fav for v in vals)/len(vals));F=set(q['key']['regionF']);pairs=q['key']['pairs'];cross.append(sum((x in F)!=(y in F) for ps in pairs for x,y in ps)/sum(map(len,pairs)));shuffle.append(len(q['key']['shuffleCross']))
out={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'timing':'Saved score receipt comparison was completed after confirmation was sealed and aggregated; initial pre-pilot replay checked reconstructed packet/structure and b,C6 but did not compare saved S2/E8 or structure score receipts.','saved_score_packets':count,'differences':diffs,'maximum_scalar_difference':maxerr,'confirmed_key_regime':{'post_open_favourite_output_fraction':dist(fractions),'accepted_letter_cross_fraction':dist(cross),'shuffle_cross_count':dist(shuffle),'shuffle_zero':shuffle.count(0),'n':len(shuffle)}}
(P/'SAVED_SCORE_AUDIT.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2));assert not diffs and maxerr<=1e-9
