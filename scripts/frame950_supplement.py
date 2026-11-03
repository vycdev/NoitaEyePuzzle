"""Before gates: explicit six framing fault witnesses and trace instrumentation."""
from frame950_common import *
def instrument():
 p=ROOT/'scripts/frame950_engine.cpp';s=p.read_text();s=s.replace('static int nseg950=9,total950=1027,offsetmode950=0;','static int nseg950=9,total950=1027,offsetmode950=0;\nstatic int maxdepth950[9]={};\nextern "C" void depth950_get(int*out){copy(maxdepth950,maxdepth950+9,out);}')
 s=s.replace('used|=bodyused;matched+=bestn;','maxdepth950[b]=max(maxdepth950[b],bestn);used|=bodyused;matched+=bestn;')
 s=s.replace('fill(stats932,stats932+10,0);fill(depths936,depths936+1037,0);','fill(maxdepth950,maxdepth950+9,0);fill(stats932,stats932+10,0);fill(depths936,depths936+1037,0);')
 p.write_text(s);subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(p),'-o',str(G/'engine.dylib')],check=True,env=os.environ)
 write(R/'TRACE_BUILD.json',dict(source_sha256=sha(p),binary_sha256=sha(G/'engine.dylib'),change='Only diagnostic maximum legal-prefix counters; no rejection or acceptance change. Values are observed prefix lower bounds under joint label/pruning traversal, not an exhaustive maximum over pruned keys.'))

def faults():
 from frame950_native import Independent
 ind=Independent();rng=random.Random(950098000);rows=[]
 for i,rule in enumerate(RULES):
  k=key(950098000+i*10);pt=[[rng.randrange(27)for _ in range(n)]for n in L]
  tests=[]
  v=V['CP'];ct=ind.run(pt,k,rule,v,[0])[0]
  tests.append(('continuous_reset_each_body',ind.run(ct,k,rule,V['NR']if False else dict(v,groups=[[b]for b in range(9)]),[0]*9,True)[0]!=pt))
  tests.append(('continuous_wrong_body_order',ind.run(ct,k,rule,V['CE'],[0],True)[0]!=pt))
  v=V['PR'];ct=ind.run(pt,k,rule,v,[0]*5)[0];tests.append(('pair_forget_pair_restarts',ind.run(ct,k,rule,V['CP'],[0],True)[0]!=pt))
  v=V['O1'];ct=ind.run(pt,k,rule,v,[1]*9)[0];tests.append(('common_offset_omitted',ind.run(ct,k,rule,v,[0]*9,True)[0]!=pt))
  v=V['O9'];adv=[0,1,0,1,0,1,0,1,1];ct=ind.run(pt,k,rule,v,adv)[0];bad=adv[:];bad[-1]=0;tests.append(('ninth_body_offset_ignored',ind.run(ct,k,rule,v,bad,True)[0]!=pt))
  v=V['K0'];pt0=[[rng.randrange(27)for _ in range(n)]for n in lengths(v)];ct=ind.run(pt0,k,rule,v,[0]*9)[0];drop=[b[1:]for b in ct];tests.append(('keep0_accidentally_drop_first',ind.run(drop,k,rule,V['O1'],[0]*9,True)[0]!=[b[1:]for b in pt0]))
  assert all(caught for name,caught in tests);rows+= [dict(rule=rule,fault=name,caught=caught,seed=950098000+i*10)for name,caught in tests]
 write(R/'FRAMING_FAULTS.json',dict(label='PASS',distinct_faults=6,rule_fault_pairs=len(rows),caught=sum(r['caught']for r in rows),rows=rows,scope='Deliberately misconfigured framing/offset adapters on independent physical witnesses; not a claim about36 distinct production-source mutants.'))
if __name__=='__main__':stage('stage2_supplement_'+sys.argv[1],{'instrument':instrument,'faults':faults}[sys.argv[1]])
