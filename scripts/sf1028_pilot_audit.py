"""Post-seal keyword-progress accounting; no new puzzle search or selection."""
from sf1028_common import *
from sf1028_menu import parse,accepts
from sf1028_physical import encrypt,decode

def main():
 clock('stage2_accounting_audit_start');assert any(r['stage']=='stage2_done'for r in records(R/'CLOCK1028.jsonl'));pilot=read(R/'PILOT1028.json');rows=records(G/'CALLS1028.jsonl');checks=[]
 for arm in pilot['arms']:
  for grade in arm['grades']:
   if not grade['run']:continue
   A=arm['A'];i=grade['plant'];name=f'P_A{A}_{arm["rung"]}_p{i}';r=next(r for r in rows if r['name']==name);p=parse(ROOT/r['input']);ans=read(G/'answers'/f'P_A{A}_{i}.json');assert p['domains']==[list(range(A)),list(range(A)),[0],[0]];assert accepts(ans['text'],p)and encrypt('M61_A4',ans['w'],ans['q'],ans['text'],A)==p['ct'];assert decode('M61_A4',ans['w'],ans['q'],p['ct'],A)==ans['text'];hs=[h for h in records(ROOT/r['output'])if 'q'in h];ordinal=A*ans['w'][0]+ans['w'][1]+1;passed_keyword=ordinal<r['words']or r['exhaustive'];has_key=any(h['w']==ans['w']for h in hs)
   # Numeric lexicographic full-domain enumeration cannot finish the planted
   # keyword without emitting at least its legal naming completion.
   assert not passed_keyword or has_key,('completed planted keyword without a witness',name,ordinal,r['words'])
   checks.append(dict(name=name,A=A,planted_keyword_ordinal=ordinal,keywords_visited=r['words'],total_keywords=A*A,planted_keyword_not_visited=ordinal>r['words'],planted_keyword_unfinished=ordinal==r['words']and not r['exhaustive'],planted_keyword_completed=passed_keyword,planted_keyword_witness=has_key,keys=len(hs),cap=not r['exhaustive'],characters=1027))
 write(R/'PILOT_AUDIT1028.json',dict(passed=True,rows=checks,no_new_search=True,no_selection_change=True,interpretation='Visited word count follows the frozen numeric full keyword domains. Earlier completed planted keywords must have a legal emitted naming;last-entered keyword may be unfinished. A no-witness cap is not an empty answer set.'));clock('stage2_accounting_audit_done',calls=len(checks))
if __name__=='__main__':main()
