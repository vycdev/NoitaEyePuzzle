#!/usr/bin/env python3
"""Classify all sealed witness support changes without modifying sealed outputs."""
import json,collections
import runner340 as R,physical340 as P

def main():
 R.clock('post-seal support audit');out={}
 for cohort in ('fixed_auth','fresh'):
  states=json.loads((R.G/cohort/'states.json').read_text());rows=[];same_input_invariant=0
  plan=json.loads((R.P/'PLAN.json').read_text());ids=plan['fixed' if cohort=='fixed_auth' else 'fresh'];packets={(q['id'],q['trial']):q for q in R.load(R.G/cohort/'packets.jsonl',ids)}
  for w in states:
   t=w['ticks'];changes=[]
   for a,b in zip(t,t[1:]):
    same=a['left_a']==a['right_a']
    if same:
     same_input_invariant+=1
     if a['support']!=b['support']:raise ValueError('common action changed support')
    elif b['support']<a['support']:changes.append({'action_tick':a['t'],'support_before':a['support'],'support_after':b['support'],'full_merge':b['support']==0})
   q=packets[w['id'],w['trial']];x=P.forward(q['key'],q['pt'][w['i']])[1][w['end']-1];y=P.forward(q['key'],q['pt'][w['j']])[1][w['end']-1]
   dx=[x['deck'][j] for j in q['key']['actions'][x['a']]];dy=[y['deck'][j] for j in q['key']['actions'][y['a']]];end_support=sum(a!=b for a,b in zip(dx,dy))
   if x['a']==y['a']:
    same_input_invariant+=1
    if t[-1]['support']!=end_support:raise ValueError('common final action changed support')
   elif end_support<t[-1]['support']:changes.append({'action_tick':w['end']-1,'support_before':t[-1]['support'],'support_after':end_support,'full_merge':end_support==0})
   on=[x for x in t if x['t']>=w['start']]
   if any(x['left_c']!=x['right_c'] for x in on):raise ValueError('run output mismatch')
   rows.append({'id':w['id'],'trial':w['trial'],'i':w['i'],'j':w['j'],'start':w['start'],'length':w['length'],'prior_reductions':changes,'onset_support':on[0]['support'],'support_values':sorted({x['support'] for x in on})})
  out[cohort]={'witnesses':rows,'same_input_transitions_checked':same_input_invariant,'witnesses_with_support_reductions':sum(bool(x['prior_reductions']) for x in rows)}
 R.write(R.P/'SUPPORT_AUDIT.json',out);R.clock('post-seal support audit checkpoint');print(json.dumps({k:{'witnesses':len(v['witnesses']),'same_input_transitions_checked':v['same_input_transitions_checked'],'witnesses_with_support_reductions':v['witnesses_with_support_reductions']} for k,v in out.items()}))
if __name__=='__main__':main()
