"""Exclusive one-read c1 descriptive spectrum, after committed reference/validation seal."""
from common735 import *
import subprocess,itertools

def independent_opening(S):
 # Alternate representation: complete prefix tuples; no trie traversal or production node IDs.
 paths=[[tuple(s[:i+1]) for i in range(len(s))] for s in S];mult=collections.Counter(n for p in paths for n in p);removed=[];dedup=[];ro=[];do=[];within=[]
 for g in GAPS:
  pairs={};R=0;RO=0;W=0
  for s,pp in zip(S,paths):
   for end in range(g,len(s)):
    hit=s[end-g]==s[end];shared=mult[pp[end]]>=2
    if shared:W+=hit
    else:R+=hit;RO+=1
    pairs[pp[end-g],pp[end]]=hit
  removed.append(R);ro.append(RO);within.append(W);dedup.append(sum(pairs.values()));do.append(len(pairs))
 return {'removed':removed,'removed_opp':ro,'within_opening':within,'dedup':dedup,'dedup_opp':do}

def run():
 seal=load(P/'PRE_EYE_SEAL.json')
 for x in seal['files']:assert sha(x['path'])==x['sha256'],x['path']
 assert load(P/'CONTROL_CHECKLIST.json')['status']=='PASS' and load(P/'VALIDATION.json')['status']=='PASS' and load(P/'INDEPENDENT_REBUILD.json')['status']=='PASS'
 assert subprocess.run(['git','diff','--quiet','HEAD','--',str(P.relative_to(ROOT))],cwd=ROOT).returncode==0,'uncommitted reference science'
 clock('stage5_before')
 # Persist exclusivity before the sole raw input open; never hash the target.
 with (P/'EYE_STARTED.json').open('x') as f:f.write(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'raw_path':'data/derived/messages.json','maximum_raw_reads':1,'raw_hashes':0,'unexamined':'Exact within-shared-opening equality pairs, adjusted gaps4/9, extended gaps13..64 and their exposed reference placements. Not a fresh prediction: gaps2..12 and parity pattern already exposed.','prior':'Committed Eye raw2..12, opening arity and aggregate graph/repeat summaries used in task; no fitted keys or plaintext work.'})+'\n')
 with (ROOT/'data/derived/messages.json').open() as f:raw=json.load(f)
 names=['east1','west1','east2','west2','east3','west3','east4','west4','east5'];S=[raw['messages'][n]['values'][1:] for n in names];del raw
 assert list(map(len,S))==[98,102,117,101,136,123,118,119,113]
 counts=literal(S);assert counts==positions(S);op=opening(S);assert op==independent_opening(S)
 rec={'raw_reads':1,'raw_hashes':0,'fit':False,'body_names':names,'lengths':list(map(len,S)),'gaps':list(GAPS),'raw':counts,**op,'shared_opening_distinct_equal_pairs':[a-b for a,b in zip(op['dedup'],op['removed'])],'shared_opening_distinct_opportunities':[a-b for a,b in zip(op['dedup_opp'],op['removed_opp'])],'committed_2_12_match':counts[:11]==EYE,'primary_raw':ov(counts[:11]),'extended_raw':ov(counts,GAPS)}
 save('EYE_RECEIPT.json',rec)
 if counts[:11]!=EYE:
  save('EYE_FAULT.json',{'status':'FAILED_CONTROL','priority':'REPORT FIRST','expected':EYE,'observed':counts[:11]});raise ValueError('committed count mismatch')
 refs=[r for r in stream(G/'census_rows.jsonl') if len(r['raw'])==63]
 for r in stream(G/'main/rows.jsonl'):
  refs.append({'cohort':'735_fresh','role':r['id'],'trial':r['trial'],'language':r['language'],'corner':r['C5'],'raw':r['raw'],**r['opening']})
 groups=collections.defaultdict(list)
 for r in refs:
  for lang in ('all',r['language']):
   groups[(r['cohort'],r['role'],lang,'all')].append(r)
   if r['corner']:groups[(r['cohort'],r['role'],lang,'own_C5')].append(r)
 tables={}
 for key,rr in sorted(groups.items()):
  z={}
  for mode in ('raw','removed','dedup'):
   v=counts if mode=='raw' else op[mode];targetshort=ov(v[:11]);targetlong=ov(v,GAPS)
   z[mode]={'gaps4_9':{str(g):{'Eye':v[g-2],**scalar_rank([r[mode][g-2] for r in rr],v[g-2])} for g in (4,9)},'Omega_2_12':{'Eye':targetshort,**band([(ov(r[mode][:11])['O'],ov(r[mode][:11])['V']) for r in rr],(targetshort['O'],targetshort['V']))},'Omega_2_64':{'Eye':targetlong,**band([(ov(r[mode],GAPS)['O'],ov(r[mode],GAPS)['V']) for r in rr],(targetlong['O'],targetlong['V']))},'max_2_64':{'Eye':max(v),'all_winning_gaps':[g for g,x in zip(GAPS,v) if x==max(v)],**scalar_rank([max(r[mode]) for r in rr],max(v))},'max_2_12':{'Eye':max(v[:11]),**scalar_rank([max(r[mode][:11]) for r in rr],max(v[:11]))}}
  tables['/'.join(key)]=z
 save('EYE_PLACEMENTS.json',tables);clock('stage5_checkpoint')
if __name__=='__main__':run()
