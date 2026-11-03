"""Preserve a completed stage's ledger and carry its exact sum forward once."""
from lfnm984_common import *
def main():
 assert(R/'GATE984_RESULT.json').exists(),'completed gate stage required'
 assert not(R/'ACCOUNTING_CHECKPOINT984.json').exists(),'one checkpoint only'
 # Run only after the gate controller exits and before starting Eye work.
 # The frozen engine, wrapper, inputs, caps and every raw call stay untouched.
 p=G/'machine.jsonl';before=p.read_bytes();rows=[json.loads(s)for s in before.decode().splitlines()];total=sum(r['seconds']for r in rows)
 archive=G/'machine_through_gate_archive.jsonl';assert not archive.exists();archive.write_bytes(before)
 replacement=canon(dict(name='preserved_through_gate_total',seconds=total,total_seconds=total,archive_sha256=sha(archive),archive_rows=len(rows)))+'\n'
 temporary=G/'tmp'/'machine_checkpoint.jsonl';temporary.write_text(replacement);temporary.replace(p)
 assert used()==total
 write(R/'ACCOUNTING_CHECKPOINT984.json',dict(reason='Avoid repeatedly reparsing thousands of completed accounting rows; numerical search and every call budget unchanged.',at_completed_stage='gate',archive_sha256=sha(archive),archive_rows=len(rows),before_seconds=total,after_seconds=used(),equal=True,original_rows_preserved=True))
 clock('post_gate_accounting_checkpoint',archived_rows=len(rows),exact_total_preserved=True)
if __name__=='__main__':main()
