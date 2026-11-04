"""Exact/leading-class replay of the unchanged 1011 checker on exposed plants."""
from fl1024_common import *
from fl1024_pilot import hard_jobs,answer_for
from fl1024_certificate import construct,certificate,passes
from fl1024_physical import encrypt,physical_key

def main():
 clock('certificate_controls_start');rows=[]
 for j in hard_jobs():
  ans=answer_for(j);A=j['A'];ct=encrypt('M61_A4',ans['w'],ans['q'],ans['text'],A);exact=certificate(ans,ans,ct,A);assert passes(exact)and exact['status']=='EXACT';rs,_,moves=physical_key('M61_A4',ans['w'],ans['q'],A);a=ans['text'][0][0];others=[b for b in range(A)if b!=a and moves[a][rs[a]]==moves[b][rs[b]]]
  equiv=[]
  if others:
   alt,proof=construct(ans,others[0],A);c=certificate(alt,ans,ct,A);assert passes(c)and c['correct']==1018;equiv.append(dict(beta=others[0],status=c['status'],correct=c['correct'],certified=c['certified']))
  rows.append(dict(book=j['id'],A=A,exact=exact['status'],leading=equiv,leading_available=len(others)))
 write(R/'CERTIFICATE_CONTROLS1024.json',dict(passed=True,rows=rows,pinned_1011_sha256=sha(ROOT/'scripts/tq1011_certificate.py'),owned_checker_sha256=sha(ROOT/'scripts/fl1024_certificate.py'),checker_changes='imports only; unchanged legal predicate, construction, thresholds, residual scope and physical replay',gate_credit=False));clock('certificate_controls_done')
if __name__=='__main__':main()
