#!/usr/bin/env python3
import driver as D,census as C,physical_new as P,shape_tables
import copy,hashlib,json,datetime

def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def main():
 D.clock('semantic validation before');baseline=D.loadclosed(D.GEN/'records.jsonl');expected=D.expected();anchor={(x['identity']['stage'],x['identity']['id'],x['identity']['trial']):digest(x) for x in baseline}
 def guard(rows):
  C.audit_identity(rows,expected)
  for r in rows:assert digest(r)==anchor[(r['identity']['stage'],r['identity']['id'],r['identity']['trial'])],'sealed reference mismatch'
 def route1(rows):guard(rows);return C.summarize_groups(rows,expected)
 def route2(rows):guard(rows);return shape_tables.table(rows)
 tests=[]
 for route in (route1,route2):
  for kind in ('duplicate','missing','incorrect_identity','counter','d24','dropped','scalar','floor','paired_mask'):
   data=copy.deepcopy(baseline)
   if kind=='duplicate':data[0]=copy.deepcopy(data[1])
   elif kind=='missing':data.pop()
   elif kind=='incorrect_identity':data[0]['identity']['trial']+=1
   elif kind=='counter':data[0]['lag_counts'][0]+=1
   elif kind=='d24':data[0]['d24']['S2']+=1
   elif kind=='dropped':data[0]['dropped']['N4']+=1
   elif kind=='scalar':data[0]['b']+=1
   elif kind=='floor':data[0]['floor']['joint']=not data[0]['floor']['joint']
   elif kind=='paired_mask':data[0]['pairs'][0]['bits'][1]=1-data[0]['pairs'][0]['bits'][1]
   path=D.GEN/'altered_carrier.jsonl';D.dump(path,data);reloaded=D.loadclosed(path);carrierhash=D.hashfile(path)['sha256']
   try:route(reloaded)
   except (AssertionError,KeyError,ValueError):tests.append({'route':route.__name__,'alteration':kind,'new_carrier_sha256':carrierhash,'rejected':True})
   else:raise AssertionError('accepted '+route.__name__+' '+kind)
 # Recompute all records from the authenticated packet source and separately sealed canonical H.
 detector=D.read(D.GEN/'detector_and_embedded_recomputed.jsonl');h={(z['identity']['stage'],z['identity']['id'],z['identity']['trial']):z['H'] for z in detector};checked=0
 for q in D.all_originals():
  ident=(q['stage'],q['id'],q['trial']);z=C.score(q,h[ident]);z['physical_characters']=sum(map(len,q['pt']));assert digest(z)==anchor[ident];checked+=1
 # Valid updated source hash does not bypass independent physical history check.
 q=next(x for x in C.load('confound') if not x['control']);q=copy.deepcopy(q);q['pt'][0][0]=(q['pt'][0][0]+1)%len(q['key']['read']);q['source_hash']=C.sha(q['pt']);q=json.loads(json.dumps(q));C.verify(q)
 try:P.verify(q)
 except (AssertionError,ValueError):pass
 else:raise AssertionError('rehash plaintext semantic corruption accepted')
 D.write(D.O/'SEMANTIC_VALIDATION.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'all_originals_recomputed':checked,'record_reference':'independently recomputed from authenticated ciphertext plus separately sealed detector H','altered_table_carriers':tests,'rehashed_plaintext_physical_rejected':True,'limitations':'The original pilot had only exercised one altered counter through one table route; this expanded validation is post-comparison.'});D.clock('semantic validation checkpoint')
if __name__=='__main__':main()
