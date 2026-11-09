"""Ciphertext-free equality audit of the requested necessary root operators."""
from cf1232_root import *
def main():
    setup();clock('root_operator_alias_audit');groups=collections.defaultdict(list);rows=[]
    for d in selected():
        hs=[]
        for k in d['keys']:
            disk('root_alias_tables');m=allmaps(d['atlas_index'],d['kind'],k);hs.append(sha(C.string_at(C.addressof(m),C.sizeof(m))))
        signature=sha(json.dumps(hs).encode());groups[signature].append(d['name']);rows.append(dict(name=d['name'],per_key_table_sha256=hs,signature=signature))
    dump('ROOT_OPERATOR_ALIASES1232',dict(utc=utc(),rows=rows,groups=list(groups.values()),model_names=len(rows),distinct_literal_root_operators=len(groups),scope='Complete1027x83support maps at all16fixed orientation labels, same126source ties, same native matching/rank kernel. No Eye or parent payload read or new root call. Equality of these tables proves equality of the necessary predicate on every framed ciphertext, including any common window addback.',full_model_caveat='The terminal Fletcher checksum is omitted by the necessary root, but retained by its full declared model. Header/Fletcher filter equality does not make their complete source-constrained models identical. Duplicate named root calls are execution counts only, not independent coverage.',Eye_parent_payload_reads=0))
    print('ROOT_OPERATOR_GROUPS',list(groups.values()),flush=True)
    checkpoint('ciphertext-free root alias audit; disclose repeated filter coverage')
if __name__=='__main__':main()
