"""Preserve BANKFIRST's complete full-text program; add a native latent fork."""
from lb1095_common import *
def main():
 clock('stage1_build_before')
 src=(ROOT/'scripts/lb1095_full.cpp').read_text();a=src.index('struct Solver{');b=src.index('\nint main(',a)
 lat=src[a:b].replace('struct Solver{','struct LatentSolver{')
 # Capacities remain 83/27; runtime dimensions enable exact five-card controls.
 lat=re.sub(r'\b83\b','ns',lat);lat=re.sub(r'\b27\b','na',lat)
 lat=lat.replace('array<Mask,na>','array<Mask,27>').replace('array<int,na>','array<int,27>').replace('array<int,ns>','array<int,83>').replace('array<array<int,ns>,na>','array<array<int,83>,27>').replace('array<array<int,83>,na>','array<array<int,83>,27>')
 lat=lat.replace('array<vector<int>,na>','array<vector<int>,27>').replace('array<Mask,ns>','array<Mask,83>')
 lat=lat.replace('Mask xp=ALL,yp=ALL','Mask xp=ALL,yp=ALL')
 lat=lat.replace('down(', 'Down(').replace('up(', 'Up(')
 lat=lat.replace('else if(id<MO+na*ns)', 'else if(id<MO+na*ns)')
 lat=lat.replace('   }else enqueue(bankTask);','   }else if(id>=CO){for(int task:classWatch[id-CO])enqueue(task);}\n   else enqueue(bankTask);')
 lat=lat.replace('if(id<V){for(int e:adj[id])enqueue(e);','if(id<V){for(int e:adj[id])enqueue(e);for(int task:nodeWatch[id])enqueue(task);')
 lat=lat.replace('bool bank(){','bool bank(){\n   if(ns==5)return smallbank();')
 lat=lat.replace('pairs=3','pairs=3') # requested pair counts generalized below
 lat=lat.replace('feasible(full,3)','feasible(full,pairs)').replace('visit(full,3)','visit(full,pairs)')
 lat=lat.replace('countside(a,ALL,12)','countside(a,full,4*pairs)').replace('pop(xp)==14&&pop(yp)==13','pop(xp)==xcount&&pop(yp)==ycount')
 lat=lat.replace('completeaction(a,xp,3','completeaction(a,xp,pairs').replace('completeaction(a,yp,3','completeaction(a,yp,pairs')
 lat=lat.replace('for(int a=1;a<ns;a++)','for(int a=1;a<ns;a++)')
 lat=lat.replace('pop(xp)>14','pop(xp)>xcount').replace('pop(yp)>13','pop(yp)>ycount').replace('(r?13:14)','(r?ycount:xcount)')
 lat=lat.replace('if(task<(int)edges.size())ok=edge(task);','if(task<(int)edges.size())ok=edges[task].a< -1?latentedge(task):edge(task);')
 lat=lat.replace('else if(task==bankTask)ok=bank();else ok=labelmatching();','else if(task==bankTask)ok=bank();else if(task==matchTask)ok=labelmatching();\n     else if(task<guardTask)ok=observation(task-obsTask);else if(task<neqTask)ok=guard(task-guardTask);else ok=inequality(task-neqTask);')
 # The ordinary edge routine must use runtime circular shifts as well.
 lat=lat.replace('bool witness(){\n   leaves++;','bool witness(){\n   leaves++;')
 lat=lat.replace('   // Fresh physical permutation replay, not domain feasibility alone.','''   answerPlain=pt;
   for(int b=0;b<(int)pt.size();b++)for(int t=0;t<(int)pt[b].size();t++){
     if(pop(dom[CO+cls[b][t]])!=1)return false;answerPlain[b][t]=first(dom[CO+cls[b][t]]);}
   for(auto [c,d]:unequal)if(dom[CO+c]==dom[CO+d])return false;
   // Fresh physical permutation replay, not domain feasibility alone.''')
 wa=lat.index('   // Fresh physical permutation replay');wb=lat.index(' bool dfs(',wa)
 part=lat[wa:wb].replace('pt[b]','answerPlain[b]')
 part=part.replace('   }return true;','''   }
   vector<int> flat;for(auto row:answerPlain)flat.insert(flat.end(),row.begin(),row.end());
   solutions.insert(flat);return !enumerateAll;''')
 lat=lat[:wa]+part+lat[wb:]
 # Include guarded and already-forced latent action positions in the same heuristic.
 lat=lat.replace('for(auto e:edges)if(e.a>=0){','for(auto e:edges){\n     if(e.a< -1&&pop(dom[CO-2-e.a])==1)e.a=first(dom[CO-2-e.a]);if(e.a<0)continue;')
 lat=lat.replace('   // Unobserved labels need no arbitrary guesses:','''   if(choice<0){best=1000000;for(int c=0;c<(int)classInitial.size();c++){
     int count=pop(dom[CO+c]);if(count>1&&count<best){best=count;choice=CO+c;}}
     if(choice>=0)latentBranches++;
   }
   // Unobserved labels need no arbitrary guesses:''')
 lat=lat.replace('   int choice=-1,best=1000000;','''   int openLatent=0;for(int c=0;c<(int)classInitial.size();c++)openLatent+=pop(dom[CO+c])>1;
   if(depth==0)rootOpenLatent=openLatent;if(depth>=maxDepth)deepestOpenLatent=openLatent;minOpenLatent=min(minOpenLatent,openLatent);
   int choice=-1,best=1000000;''')
 # Replace only latent build; the original Solver remains copied without edits.
 ba=lat.index(' void build(){');bb=lat.index(' void run(){',ba)
 lat=lat[:ba]+(ROOT/'scripts/lb1095_native.inc').read_text()+lat[bb:]
 lat=lat.replace('build();cubeDeadline','buildlatent();cubeDeadline').replace('dom.assign(AY+1,ALL)','dom.assign(CO+classInitial.size(),full)')
 lat=lat.replace('   bool ok=true;\n   for(int j=0;j<na;j++)if(fixedB', '''   bool ok=initialValid;
   for(int c=0;c<(int)classInitial.size();c++)ok=ok&&narrow(CO+c,classInitial[c]);
   for(int j=0;j<na;j++)if(fixedB''')
 lat=lat.replace('if(p<=56)for(int r=0;r<=56;r++)','if(p<=(ns==83?56:ns-1))for(int r=0;r<=(ns==83?56:ns-1);r++)')
 lat=lat.replace('   if(ok&&dfs())solved=true;','   for(int task=obsTask;task<(int)queued.size();task++)enqueue(task);\n   if(ok&&dfs())solved=true;')
 lat=lat.replace('   int never=0;', '''   f<<",\\\"root_open_latent_classes\\\":"<<rootOpenLatent<<",\\\"deepest_open_latent_classes\\\":"<<deepestOpenLatent
    <<",\\\"minimum_open_latent_classes\\\":"<<minOpenLatent<<",\\\"latent_branches\\\":"<<latentBranches
    <<",\\\"latent_edge_calls\\\":"<<latentEdgeCalls<<",\\\"observation_calls\\\":"<<observationCalls<<",\\\"guard_calls\\\":"<<guardCalls<<",\\\"guard_activations\\\":"<<guardActive;
   if(solved){f<<",\\\"plaintext\\\":[";for(int b=0;b<(int)answerPlain.size();b++){f<<(b?",[":"[");for(int t=0;t<(int)answerPlain[b].size();t++)f<<(t?",":"")<<answerPlain[b][t];f<<"]";}f<<"]";}
   if(enumerateAll){f<<",\\\"class_set\\\":[";int k=0;for(auto row:solutions){f<<(k++?",[":"[");for(int t=0;t<(int)row.size();t++)f<<(t?",":"")<<row[t];f<<"]";}f<<"]";}
   int never=0;''')
 # Output legal X/Y extraction for the reduced control too.
 lat=lat.replace('i<14','i<xcount').replace('pop(y)<13','pop(y)<ycount')
 prefix='#define main lb1095_full_main\n#include "lb1095_full.cpp"\n#undef main\n'
 (ROOT/'scripts/lb1095_solver.cpp').write_text(prefix+lat+'\n'+(ROOT/'scripts/lb1095_main.inc').read_text())
 command=['clang++','-O2','-std=c++17',str(ROOT/'scripts/lb1095_solver.cpp'),'-o',str(G/'solver')]
 subprocess.run(command,check=True)
 write(R/'BUILD1095.json',dict(command=command,fulltext_copy=pin(ROOT/'scripts/lb1095_full.cpp'),fulltext_original=pin(ROOT/'scripts/bf1092_solver.cpp'),binary=pin(G/'solver'),source=pin(ROOT/'scripts/lb1095_solver.cpp')))
 clock('stage1_build_checkpoint')
if __name__=='__main__':main()
