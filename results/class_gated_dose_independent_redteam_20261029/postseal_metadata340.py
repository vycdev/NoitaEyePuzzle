#!/usr/bin/env python3
import collections,json
import runner340 as R

def main():
 R.clock('post-seal metadata audit');ids=json.loads((R.P/'PLAN.json').read_text())['fixed'];a=R.load(R.G/'fixed_auth/packets.jsonl',ids);b=R.load(R.G/'fixed_regen/packets.jsonl',ids);by={(r['id'],r['trial']):r for r in b};hashdiff=collections.Counter();fields=collections.defaultdict(set);trace=collections.Counter()
 for x in a:
  if x['control']:continue
  y=by[x['id'],x['trial']]
  if x['key_hash']!=y['key_hash']:hashdiff[x['id']]+=1
  for k in x['key'].keys()|y['key'].keys():
   if x['key'].get(k)!=y['key'].get(k):fields[x['id']].add(k)
  trace[x['id']]+=sum(a['guards']!=b['guards'] for a,b in zip(x['trace'],y['trace']))
 out={'status':'DISCREPANCY','discovery':'post-comparison audit; no sealed measurements changed','key_hash_mismatches':dict(hashdiff),'different_key_fields':{k:sorted(v) for k,v in fields.items()},'explanation':'Independent exporter inherited three extra derived metadata fields rank, spare and window for gated arms. The deck, readers, S, action arrays, core pairs, ciphertext, plaintext and block maps agree; the serialized full-key hashes consequently differ. Historical gated trace counts changed emissions and new exporter trace counts bank activations.','trace_rows_with_different_counter':dict(trace),'semantic_packet_and_screen_comparison':'COMPARISON.json','allowlist_chronology':'Initial BOUNDARIES.json described the requested source/base/null definitions but did not name step329 source, detector, and independent scalar/floor code; these were inspected and reused during continuation before they were explicitly pinned in FREEZE.json. The 328 scorer/physical/audit/report remained closed until RESULT_SEAL.json.'}
 R.write(R.P/'METADATA_DISCREPANCY.json',out);R.clock('post-seal metadata audit checkpoint');print(json.dumps(out))
if __name__=='__main__':main()
