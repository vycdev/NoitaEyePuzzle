from common916 import *
clock('stage1_form_and_stage2_build_before')
s=(D/'pins/solver874.cpp').read_text()
s=s.replace('vector<int> bank,deck,bankindex,poolid,T,initialT;','vector<int> bank,deck,bankindex,poolid,T,initialT; vector<vector<int>> crib;')
s=s.replace('int a=(ri-shift)%A;if(a<0)a+=A;','int a=(ri-shift)%A;if(a<0)a+=A; if(crib[b][t]>=0 && crib[b][t]!=a){conflicts++;return -1;}')
s=s.replace('inferred[b][t]=t<(int)plain[b].size()?plain[b][t]:hard?vals[classes[offsets[b]+t]]:-1;', 'inferred[b][t]=t<(int)plain[b].size()?plain[b][t]:crib[b][t]>=0?crib[b][t]:hard?vals[classes[offsets[b]+t]]:-1;')
s=s.replace('if(haslm){string path;f>>path;', 'crib.resize(B);for(int b=0;b<B;b++){crib[b].resize(cipher[b].size());for(int &v:crib[b]){f>>v;if(v < -1 || v >= A)throw runtime_error("bad crib");}} if(!f)throw runtime_error("missing crib");\n  if(haslm){string path;f>>path;')
# Clock checks inside long path propagation, no change to the feasible set.
s=s.replace('for(int c=0;c<N;c++)if(!seen[c].empty()){','for(int c=0;c<N;c++)if(!seen[c].empty()){ if(elapsed()>=cap){timedout=true;return false;}')
(D/'solver916.cpp').write_text(s)
t=time.monotonic();subprocess.run(['clang++','-std=c++17','-O2',str(D/'solver916.cpp'),'-o',str(G/'solver916')],check=True);charge('compile_labels_solver',time.monotonic()-t)
write(D/'BUILD.json',dict(base=pin(D/'pins/solver874.cpp'),adapter=pin(D/'solver916.cpp'),changes=['hard plaintext checks on emissions','future crib used by exact path domains','input crib matrix','clock check per card path']))
clock('stage1_form_frozen_stage2_build_complete')
