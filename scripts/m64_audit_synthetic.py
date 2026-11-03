"""Exact inherited hard-fact consumer and deliberate instrument faults."""
from m64_pin_common import *
import ast

def main():
 clock('synthetic_audit_before');t=time.monotonic();source=(ROOT/'scripts/m63r955_hardfacts.py').read_text();tree=ast.parse(source);node=next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=='facts');env=dict(TREE=TREE,L=L,pattern=pattern);exec(compile(ast.Module(body=[node],type_ignores=[]),'pinned953facts','exec'),env);facts=env['facts'];rows=[];faults=[]
 rename=dict(no_adjacent_doubles='no_adjacent_doubles',symbol_range='symbol_range',nine_exact_lengths='exact_lengths',known_opening_forks='opening_forks',shifted_isomorphs='shifted_copied_pairs')
 for model in read(R/'HARD_FACTS.json')['rows']:
  for case in model['cases']:
   m=model['model'];i=case['case'];ct=read(G/'inputs'/f'HARD_{m}_{i}.json')['ciphertext'];pairs=read(G/'answers'/f'HARD_{m}_{i}.json')['source']['pairs'];f=facts(ct,pairs)
   for a,b in rename.items():assert f[a]==case['facts'][b],(m,i,a,f[a],case['facts'][b])
   rows.append(dict(model=m,case=i,all_facts_agree=True,labels_seen=len(set(flatten(ct)))))
   if model['label']!='HARD_FACTS_PASS':continue
   checks={}
   bad=[r[:]for r in ct];bad[0][1]=bad[0][0];checks['no_adjacent_doubles']=not facts(bad,pairs)['no_adjacent_doubles']
   bad=[r[:]for r in ct];bad[0][0]=83;checks['symbol_range']=not facts(bad,pairs)['symbol_range']
   bad=[r[:]for r in ct];bad[0].pop();checks['nine_exact_lengths']=not facts(bad,pairs)['nine_exact_lengths']
   bad=[r[:]for r in ct];bad[1][0]=(bad[1][0]+1)%83;checks['known_opening_forks']=not facts(bad,pairs)['known_opening_forks']
   b,s,c,u,n=pairs[0];w=ct[c][u:u+n];bad=[r[:]for r in ct];j=next((j for j,x in enumerate(w)if w.count(x)>1),0);bad[c][u+j]=next(x for x in range(83)if x not in w);checks['shifted_isomorphs']=not facts(bad,pairs)['shifted_isomorphs']
   if not checks['shifted_isomorphs']:bad[c][u]=bad[c][u+1];checks['shifted_isomorphs']=not facts(bad,pairs)['shifted_isomorphs']
   assert all(checks.values());faults.append(dict(model=m,case=i,checks=checks))
 write(R/'HARD_FACT_REPLAY.json',dict(label='PASS',pinned_fact_source_sha256=sha(ROOT/'scripts/m63r955_hardfacts.py'),all64_packets=rows,deliberate_fault_controls=faults,faults_rejected=sum(len(r['checks'])for r in faults),eye_access=False));charge('synthetic_fact_consumer_audit',time.monotonic()-t);clock('synthetic_audit_checkpoint')
if __name__=='__main__':main()
