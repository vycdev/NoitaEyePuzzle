"""Physical certificates for any already-sealed pilot class below98% accuracy."""
from experiment import *

def analyze():
 entries=[]
 for gp in sorted(G.glob('extend*_grade.json'))+sorted(G.glob('fourth*_grade.json')):
  for r in json.loads(gp.read_text()):
   if r['kind']!='plant' or r['minimum_accuracy_enumerated'] is None or r['minimum_accuracy_enumerated']>=.98:continue
   p=json.loads((G/r['packet']).read_text());o=json.loads((G/r['output']).read_text());base,k,_,_=make(r['n'],r['A'],r['l'],r['seed'])
   def accuracy(w):return sum(a==b for x,y in zip(w['words'],base['words']) for a,b in zip(x,y))/(3*r['l'])
   index,w=min(enumerate(o['witnesses']),key=lambda z:accuracy(z[1]));phys=validate(p,w)
   diffs=[[b,t,a,c] for b,(x,y) in enumerate(zip(base['words'],w['words'])) for t,(a,c) in enumerate(zip(x,y)) if a!=c]
   entries.append({'seed':r['seed'],'mode':r['mode'],'level':r['level'],'n':r['n'],'A':r['A'],'total_length':3*r['l'],'accuracy':accuracy(w),'difference_count':len(diffs),'differences':[{'body':b,'tick':t,'planted':a,'alternative':c} for b,t,a,c in diffs],'packet':r['packet'],'packet_hash':digest(G/r['packet']),'output_hash':digest(G/r['output']),'witness_index':index,'alternative_key':w['key'],'alternative_words':w['words'],'physical':phys,'all_class_count_known':r['count_exact'],'interpretation':'Certifies full-set minimum accuracy is at most this value, even if enumeration is incomplete. Development/pilot only; no frozen-main verdict.'})
 dump(H/'PILOT_98_COUNTEREXAMPLES.json',{'entries':entries,'no_solver_calls':True,'scope':'Already closed and production-graded throwaway pilot outputs only.'});return entries

if __name__=='__main__':print(json.dumps([{'seed':e['seed'],'mode':e['mode'],'accuracy':e['accuracy'],'difference_count':e['difference_count']} for e in analyze()]))
