"""Finite implementation checks on public image laws; no planted/actual input."""
from sh1223_transport import *
def main():
 clock('transport_public_precheck');rows=[]
 for d in designs():
  if d['index']not in [2,6,10,12,13,15]:continue
  tested=0
  try:
   for k in range(16):
    for b in range(9):
     tables,receipts=body_atlases(d['index'],k,b,1);assert len(tables)==L[b];assert all(sorted(p)==list(range(83))for p in tables);tested+=1
   rows.append(dict(name=d['name'],status='ALL_PUBLIC_TABLES_DEFINED',keys=16,bodies=9,tables=sum(L)*16,guard_all_state_transitions_verified=True))
  except ValueError as error:rows.append(dict(name=d['name'],status='NO_PERFECT_TRANSPORT',tested=tested,reason=str(error)))
 dump('TRANSPORT_PUBLIC_PRECHECK1223',dict(utc=utc(),rows=rows,no_ciphertext_or_plaintext_inputs=True,not_admission=True,no_new_recovery_credit=True));print(rows,flush=True)
if __name__=='__main__':main()
