"""A first-letter geometry certificate for the frozen151-letter guess menus.

No Eye array or key fit: only literal plaintext-menu metadata is inspected.
"""
from fs1020_common import *

def main():
    meta=read(LANE3/'results/language_naming_1013_20261104/EYE_RUN_FREEZE1013.json');rows=[]
    for m in meta['menus']:
        A=m['A'];p=Path(m['path']);assert sha(p)==m['sha256'];doc=read(p);entries=[dict(r,menu_kind='real')for r in doc['real']if r['eligible']]+[dict(r,menu_kind='D1')for r in doc['D1']]
        records=[]
        for rank,e in enumerate(entries,1):
            first=[s[0]for s in e['prefixes']];assert len(first)==9
            ct_infeasible=max(collections.Counter(first).values())>2
            key_infeasible=any(len({C0[b]%A for b in range(9)if first[b]==letter})>2 for letter in set(first))
            records.append(dict(rank=rank,id=e['id'],kind=e['menu_kind'],CT_first_letter_infeasible=ct_infeasible,KEY_first_letter_infeasible=key_infeasible))
        path=G/f'menu_first_letter_A{A}.json';write(path,records)
        rows.append(dict(A=A,menu_path=str(p),menu_sha256=sha(p),entries=len(entries),CT_infeasible=sum(r['CT_first_letter_infeasible']for r in records),KEY_infeasible=sum(r['KEY_first_letter_infeasible']for r in records),CT_not_refuted_ranks=[r['rank']for r in records if not r['CT_first_letter_infeasible']],KEY_not_refuted_ranks=[r['rank']for r in records if not r['KEY_first_letter_infeasible']],rank_inventory_sha256=sha(path)))
    write(R/'MENU_GEOMETRY1020.json',dict(status='EXACT_NECESSARY_CONDITION',rows=rows,proof='For a fixed initial card p and desired first retained letter u, at most2 distinct preceding A4 actions can send p to reader(u): nonexceptional complement rotations have distinct shifts3b+x modulo83-A since gcd(3,56)=gcd(3,53)=1; the exceptional pure advance adds at most1. Bank p cannot enter the reader bank after the action. CT distinctc0 requires9 distinct leading letters/actions, so any3 equal first retained plaintext letters refute that guess. KEY requires distinct actions c0 mod A; any3 different such actions assigned the same retained first letter refute that guess. This is a source-menu closure, not a closure of the open roles on unrestricted plaintext.',qualification='Post-pilot exact argument, no recovery or owner-gate credit; the pilot uses role-dependent synthetic openings, so it does not establish that these unchanged natural opening menus contain the right guess. No Eye ciphertext has been parsed or fitted.'))
    checkpoint('menu_first_letter_geometry_checkpoint',rows=[{k:r[k]for k in ['A','entries','CT_infeasible','KEY_infeasible']}for r in rows])
if __name__=='__main__':main()
