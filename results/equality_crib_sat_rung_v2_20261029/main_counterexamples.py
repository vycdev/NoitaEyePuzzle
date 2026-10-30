"""Compact legal-key certificates for adverse already-graded C1/C2 main witnesses."""
from experiment import *

def analyze():
 rows=json.loads((G/'main_grade.json').read_text());entries=[]
 for r in rows:
  if r['kind']!='plant' or r['level']=='C0' or r['minimum_accuracy_enumerated'] is None or r['minimum_accuracy_enumerated']>=.98:continue
  p=json.loads((G/r['packet']).read_text());o=json.loads((G/r['output']).read_text());base,k,_,_=make(r['n'],r['A'],r['l'],r['seed'])
  def accuracy(w):return sum(a==b for x,y in zip(w['words'],base['words']) for a,b in zip(x,y))/(3*r['l'])
  index,w=min(enumerate(o['witnesses']),key=lambda z:accuracy(z[1]));phys=validate(p,w)
  diffs=[[b,t,a,c] for b,(x,y) in enumerate(zip(base['words'],w['words'])) for t,(a,c) in enumerate(zip(x,y)) if a!=c]
  entries.append({'seed':r['seed'],'pair':r['pair'],'mode':r['mode'],'level':r['level'],'n':r['n'],'A':r['A'],'body_length':r['l'],'accuracy':accuracy(w),'differences_body_tick_planted_alternative':diffs,'difference_count':len(diffs),'packet_hash':digest(G/r['packet']),'source_output_hash':digest(G/r['output']),'witness_index':index,'alternative_key':w['key'],'alternative_words':w['words'],'physical':phys,'complete_set':r['count_exact'],'scope':'Certifies full-set minimum is at most this accuracy, even when counting is incomplete. Does not override frozen cap/verdict rules.'})
 dump(H/'MAIN_98_COUNTEREXAMPLES.json',{'entries':entries,'source_grade':digest(G/'main_grade.json'),'no_solver_calls':True,'regenerate':'For each entry use make(n,A,body_length,seed), packet(base,planted_key,mode,level,base), then validate(packet,{key:alternative_key,words:alternative_words}). All sources are uniform synthetic symbols.'});return entries

if __name__=='__main__':print(json.dumps([{'mode':e['mode'],'level':e['level'],'seed':e['seed'],'accuracy':e['accuracy'],'differences':e['difference_count']} for e in analyze()]))
