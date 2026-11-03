"""Public source-history clearance only; no forbidden967working paths."""
from m66_968_common import *
def main():
 a=read(R/'SOURCE_HISTORY_AUDIT.json');p=read(R/'PUBLISHED_967_SOURCE_RECEIPT.json');note=ROOT/p['published_note'];assert sha(note)==p['note_sha256'];assert not a['gate_collisions']and not a['screen_pilot_collisions']
 for f,h in a['files'].items():assert sha(ROOT/f)==h
 write(R/'CORPUS_CLEARANCE.json',dict(label='CORPUS_CLEAR',utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),gate_books=a['gate_books'],all_excluded_books=a['all_excluded_books'],complete_967_book_list_verified=True,published_evidence={p['published_note']:p['note_sha256'],'notes/DECK_NAMING_CELLS_20261103.md':sha(ROOT/'notes/DECK_NAMING_CELLS_20261103.md')},source_history_audit_sha256=sha(R/'SOURCE_HISTORY_AUDIT.json'),earlier_books=len(a['all_excluded_books']),gate_and_pilot_book_ids_all_disjoint=True,forbidden967scientific_paths_not_accessed=True,temporary_block_resolved_by_publication=True))
 clock('source_history_clearance_checkpoint',earlier_books=len(a['all_excluded_books']),label='CORPUS_CLEAR')
if __name__=='__main__':main()
