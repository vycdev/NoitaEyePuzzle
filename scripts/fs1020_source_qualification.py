"""Preserve and qualify the frozen source exclusion error; no replacement trial."""
from fs1020_common import *

def main():
    audit=read(R/'FRESHNESS_CLOSE1020.json');sources=read(R/'SOURCES1020.json')['books'];matches=audit['direct_matches']
    flags=sorted(set(int(m['value'])for m in matches if type(m['value'])is int))
    fields=[]
    for m in matches:
        path=m['path'];closing=next(z for z in audit['metadata']if z['path']==path)
        initial=[z for z in read(R/'FRESHNESS1020.json')['metadata']if z['path']==path]
        fields.append(dict(path=path,field=m['field'],id=m['value'],same_metadata_existed_at_freeze=any(z['sha256']==closing['sha256']for z in initial),metadata_sha256=closing['sha256']))
    affected=[dict(A=b['A'],id=b['id'],purpose=b['purpose'])for b in sources if b['id']in flags]
    write(R/'SOURCE_QUALIFICATION1020.json',dict(status='SOURCE_DISJOINTNESS_QUALIFIED',flagged_ids=flags,affected=affected,evidence=fields,cause='The prospective exclusion helper collected book/pg/gutenberg fields but omitted the explicit used_ids array. SOURCE_AUDIT1018 already contained both IDs in the exact hash-pinned metadata at freeze. The repair recognizes used_ids/reserved_ids and prevents silently rerunning an existing frozen catalogue draw.',pilot_affected=['CT_A30_p1','KEY_A30_p1'],unused_gate_book=79728,English_selected_book=79907,English_selected_book_flagged=False,interpretation='Keys and source windows were newly seeded; independent-book freshness is not claimed for the flagged Finnish source79710. Those cases earn no fresh-source gate credit. No role passed the recovery pilot, no gate plants were generated, no failed role is retried, and no Eye fit is authorized. Book79728 was reserved only and never used for a plant.',frozen_files_preserved=['FRESHNESS1020.json','SOURCES1020.json','RESERVATIONS1020.json','PILOT1020.json','SECONDARY1020.json']))
    checkpoint('source_qualification_checkpoint',flagged=flags,pilot_source_books_flagged=1,unused_gate_books_flagged=1)
if __name__=='__main__':main()
