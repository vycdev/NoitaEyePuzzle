"""Permitted, source-only inventory audit. Never opens978/979 or long-job paths."""
from m68_980_common import *

def main():
 boundary('3 source-inventory precondition begin')
 p=ROOT/'results/fn_beam_977_20261103/SOURCE_FREEZE.json';registry=load(p)
 # This published receipt already inventories958-976, including excluded IDs
 # and both exact/whitespace-collapsed normalized hashes. Do not follow its
 # references to a forbidden long-job path or actual-input output.
 allowed=[p,ROOT/'results/alphabet2_969_20261103/SOURCES.json',ROOT/'results/alphabet_967_20261103/SOURCES.json',ROOT/'results/free_naming_crib_972_20261103/PILOT_FREEZE.json',ROOT/'results/fn_redteam_976_20261103/LADDER_FREEZE976.json']
 row={'label':'BLOCKED_SOURCE_FRESHNESS_978_979','allowed_inventory_pins':{str(x.relative_to(ROOT)):sha(x)for x in allowed},'inherited_receipt':str(p.relative_to(ROOT)),'known_excluded_book_ids':registry['excluded_ids'],'known_excluded_normalized_hashes_count':len(registry['excluded_hashes']),'inherited_scope':registry['selection'],'normalization':registry['normalization'],'missing_scope':[978,979],'exact_blocker':'Stage3 requires ID and normalized-hash disjointness against958-979. The current prompt expressly forbids reading978/979 outputs and their named task paths. The permitted977 receipt covers958-976, not the later978/979 source inventories. Those inventories cannot be reconstructed from public books. No fully fresh source set can be certified under the simultaneous instructions.','forbidden_paths_opened':False,'gate_plants_generated':0,'owner_gate_credit':0,'eye_access':False,'unblock':'An allowed metadata-only receipt listing978/979 book IDs and normalized hashes, or a new owner direction resolving that source-inventory condition. Do not disclose their research ideas or results.'}
 save(OUT/'FRESHNESS980.json',row);boundary('3 source-inventory precondition blocked checkpoint')
 print(json.dumps({k:v for k,v in row.items()if k not in ['known_excluded_book_ids']},indent=2))
if __name__=='__main__':main()
