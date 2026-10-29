#!/usr/bin/env python3
"""Post-seal comparison of historical trace convention and null receipts."""
import json,collections
import runner340 as R,physical340 as P

def main():
 R.clock('post-seal trace audit');ids=json.loads((R.P/'PLAN.json').read_text())['fixed'];a=R.load(R.G/'fixed_auth/packets.jsonl',ids);b=R.load(R.G/'fixed_regen/packets.jsonl',ids);other={(x['id'],x['trial']):x for x in b};bad=[];tot=collections.Counter();msgs=0
 for q in a:
  z=other[(q['id'],q['trial'])]
  if q['control']:
   if q['null_receipt']!=z['null_receipt']:bad.append([q['id'],q['trial'],'null_receipt'])
   continue
  for i,(pt,ct) in enumerate(zip(q['pt'],q['S'])):
   s=P.verify(q['key'],pt,ct);activation=sum(t['guard_swap'] for t in s);changed=sum(t['changed_emission'] for t in s);expected=activation if q['id'] in ('LF4','K0') else changed
   if q['trace'][i]['guards']!=expected:bad.append([q['id'],q['trial'],i,'trace',q['trace'][i]['guards'],expected])
   tot[q['id']+':bank_activations']+=activation;tot[q['id']+':changed_emissions']+=changed;msgs+=1
 R.write(R.P/'TRACE_COMPARISON.json',{'status':'PASS' if not bad else 'DISCREPANCY','messages':msgs,'trace_field_mismatches':bad,'counts':dict(tot),'convention':'Gated historical trace counts changed selected emissions; LF4 and K0 historical trace counts bank guard activations. Both independently replayed.'})
 R.clock('post-seal trace audit checkpoint');print(json.dumps({'messages':msgs,'mismatches':bad,'totals':dict(tot)}))
if __name__=='__main__':main()
