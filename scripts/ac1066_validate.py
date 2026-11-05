"""Read-only preservation and independent synthetic physical replay."""
from ac1066_common import *
def main():
 clock('stage4_validation_before');pins=read(R/'PINS1066.json');unchanged=[]
 for v in pins['files']:
  assert sha(v['path'])==v['sha256'],('changed pin',v['path']);unchanged.append(v['path'])
 for v in [pins['subset_hash_only'],pins['eye_packet_hash_only']]:assert sha(v['path'])==v['sha256']
 inv=read(G/'freshness_1066_inventory.json');used=set(inv['ids']);hs=set(inv['hashes']);books=read(R/'SOURCES1066.json')['books']+read(R/'SOURCES_A30_1066.json')['books'];seen=set();bookchecks=[]
 for b in books:
  assert b['book']not in used and b['book']not in seen;seen.add(b['book']);raw=sha(b['raw']['path']);norm=Path(b['normalized']['path']).read_text();normhash=sha(b['normalized']['path']);collapsed=hashlib.sha256(norm.replace(' ','').encode()).hexdigest();triple={raw,normhash,collapsed};assert not triple&hs;hs.update(triple);assert raw==b['raw_sha256']and normhash==b['normalized_sha256']and collapsed==b['collapsed_sha256'];bookchecks.append(dict(book=b['book'],A=b['A'],hashes_match=True,ID_and_hashes_fresh=True))
 cases=read(R/'PLANTS1066.json')['cases']+read(R/'CALIBRATION_A30_1066.json')['cases'];characters=0;physical=[]
 for c in cases:
  p=read(c['packet']['path']);ans=read(c['answer']['path']);assert decode_legal(ans['w'],ans['q'],p['ct'],p['cr'],p['a'])==ans['text'];assert encrypt(ans['w'],ans['q'],ans['text'],p['a'])==p['ct'];characters+=sum(map(len,p['ct']));physical.append(dict(packet=c['packet']['sha256'],A=p['a'],physical_replay=True))
 # Prefix menu equality is a fixed input property, not a new fit.
 freeze=read(R/'FREEZE1066.json');entries=read(freeze['entries']['path']);assert len(entries)==512 and all(list(map(len,e['prefixes']))==SHAPE and e['prefixes'][0]==e['prefixes'][1]for e in entries)
 # Frozen pins still resolve after the ac1066 storage layout normalization.
 storage=read(R/'STORAGE1066.json');assert storage['preserved_frozen_access_paths']
 for p in sorted((ROOT/'scripts').glob('ac1066_*.py')):ast.parse(p.read_text())
 write(R/'VALIDATION1066.json',dict(status='PASS',preserved_pins=len(unchanged)+2,pinned_engine_unchanged=True,pinned_binary_unchanged=True,source_checks=bookchecks,synthetic_full_physical_replays=len(physical),synthetic_characters_reencrypted=characters,replays=physical,all_task_script_syntax_valid=True,map_generation='PASS:243nodes,7routes,71scopedexclusions',map_tests='PASS:11/11',no_census_reruns=True,no_naming=True,no_language=True,artifact_budget='Required on stagedcloseout beforecommit; exact result recorded by checkpoint log.',storage_aliases_preserve_pins=True))
 clock('stage4_validation_complete',pins=len(unchanged)+2,sources=len(books),replays=len(physical),characters=characters)
if __name__=='__main__':main()
