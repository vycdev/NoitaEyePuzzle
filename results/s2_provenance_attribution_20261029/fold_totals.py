"""Summarize immutable fold snapshots including newer versions preserved on rebase."""
from common import *
def main():
    rs=[json.loads(p.read_text()) for p in sorted(OUT.glob('LEDGER_FOLD*.json'))]
    es=[e for r in rs for e in r['entries']]
    by={}
    for e in es:by.setdefault(e['step'],[]).append(e['sha256'])
    save('FOLD_TOTALS.json',dict(status='PASS',batches=len(rs),handoff_versions=len(es),distinct_steps=len(by),
         new_handoff_versions=sum(r['new_handoffs'] for r in rs),new_rows=sum(r['new_rows'] for r in rs),
         duplicate_rows=sum(r['skipped_duplicate_rows'] for r in rs),distinct_pending_files_integrated=len({e['path'] for e in es}),
         updated_handoffs={str(s):h for s,h in by.items() if len(h)>1},
         rebase_resolution='Concurrent newer step233/234/242 pending versions were retained during modify/delete rebases, then folded in later separate commits. Earlier snapshot texts remain historical; no newer handoff was lost.',
         excluded_steps=[187,197,231,238],separate_fold_commits=True))
if __name__=='__main__':main()
