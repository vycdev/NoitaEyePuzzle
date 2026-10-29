"""Exact IEEE754 oracle audit against the allowed original synthetic scores."""
import hashlib, json, struct
import run as R
def main():
 R.C.checkpoint('ieee_oracles_before')
 original={}
 for q in map(json.loads,(R.ROOT/'results/marathon8b_20261029/generated/b_main_scores.jsonl').open()):
  if q['id'] in ['S01','S02']:original[q['id'],q['trial']]=q
 new={(q['id'],q['trial']):q for q in map(json.loads,(R.GEN/'historical_scores.jsonl').open())}
 assert original.keys()==new.keys();names=list(R.C.SCALARS);digest=hashlib.sha256()
 def bits(q):return struct.pack('>6d',*(q[k] for k in names))
 for key in sorted(new):assert bits(new[key])==bits(original[key]);digest.update(bits(new[key]))
 oracle=R.read('ORACLES.json');assert oracle['all256_score_values_match']
 for q in oracle['preselected_eight']:
  s=original[q['id'],q['trial']]
  q['scalar_names']=names;q['scalar_ieee754_big_endian_hex']=bits(s).hex()
  q['stored_card_values']={k:v for k,v in s.items() if k not in ['source','language','source_sha','key_hash']}
 oracle['all256_scalar_ieee754_bits_match']=True;oracle['all256_scalar_vector_sha256']=digest.hexdigest();R.save('ORACLES.json',oracle)
 R.C.checkpoint('ieee_oracles_after')
if __name__=='__main__':main()
