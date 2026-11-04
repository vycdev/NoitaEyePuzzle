from gr1029_common import *
# Batch adapters preserve the literal1025 propagation definitions unchanged.
base=(ROOT/'scripts/m76_1025_grow.cpp').read_text().split('int main(')[0]
main=r'''
int main(){double cc;int width,depth,kind;if(!(cin>>N>>A>>M>>cc>>width>>depth>>kind))return2;
 fill(fixedQ,fixedQ+N,-1);for(int j=0;j<M;j++){cin>>lens[j]>>plen[j];ct[j].resize(lens[j]);cr[j].resize(plen[j]);for(int&v:ct[j])cin>>v;for(int&v:cr[j])cin>>v;}
 for(int a=0;a<A;a++)rd[a]=(N==83&&A==27)?3*a:N*a/A;
 actions.resize(A*A);for(int x=0;x<A;x++)for(int k=0;k<A;k++){xword=x;kword=k;makeActions();copy(&act[0][0],&act[0][0]+NN*NN,&actions[x*A+k][0][0]);}
 auto ev=schedule(depth);int queries;cin>>queries;while(queries--){string code;cin>>code;if(code=="-")code.clear();for(int j=0;j<M;j++){plen[j]=0;cr[j].clear();}
 for(size_t z=0;z<code.size();z++)for(int j:ev[z].bodies){cr[j].push_back(code[z]-97);plen[j]++;}
 cout<<"{\"code\":\""<<code<<"\",\"legal_words\":[";bool comma=false;
 for(int w=0;w<A*A;w++){selectWord(w);GrowthState t{};initialize(t.s);if(closure(t)){cout<<(comma?",":"")<<w;comma=true;}}
 cout<<"]}\n";}return0;}
'''.replace('return2','return 2').replace('return0','return 0')
(G/'old_batch.cpp').write_text(base+main)
base=(ROOT/'scripts/m76_1025_oracle.cpp').read_text().split('int main(')[0]
main=r'''
int main(){double cc;int width,kind;if(!(cin>>n>>a>>m>>cc>>width>>depth>>kind))return 2;
 cipher.resize(m);known.resize(m);for(int j=0;j<m;j++){int ll,cl;cin>>ll>>cl;cipher[j].resize(ll);known[j].resize(cl);for(int&v:cipher[j])cin>>v;for(int&v:known[j])cin>>v;}
 for(int l=0;l<a;l++)readers.push_back(n==83&&a==27?3*l:n*l/a);
 for(int x=0;x<a;x++)for(int k=0;k<a;k++)destinations.push_back(build(x,k));
 vector<pair<int,vector<int>>>ev;for(int p=0;p<depth;p++){vector<vector<int>>groups;for(int j=0;j<m;j++){int g=-1;for(int i=0;i<int(groups.size());i++)if(equal(cipher[j].begin(),cipher[j].begin()+p+1,cipher[groups[i][0]].begin())){g=i;break;}if(g<0)groups.push_back({j});else groups[g].push_back(j);}for(auto v:groups)ev.push_back({p,v});}
 int queries;cin>>queries;while(queries--){string code;cin>>code;if(code=="-")code.clear();vector<vector<int>>crib(m);for(size_t z=0;z<code.size();z++)for(int j:ev[z].second)crib[j].push_back(code[z]-97);
 cout<<"{\"code\":\""<<code<<"\",\"legal_words\":[";bool comma=false;for(int w=0;w<a*a;w++)if(legal(crib,w)){cout<<(comma?",":"")<<w;comma=true;}cout<<"]}\n";}return 0;}
'''
(G/'oracle_batch.cpp').write_text(base+main)
for name in ['old_batch','oracle_batch']:
 subprocess.run(['clang++','-std=c++17','-O3','-I',str(ROOT/'scripts'),str(G/(name+'.cpp')),'-o',str(G/name)],check=True)
write(R/'CONSUMERS1029.json',dict(old=pin(G/'old_batch.cpp'),oracle=pin(G/'oracle_batch.cpp'),builder=pin(Path(__file__)),old_binary=pin(G/'old_batch'),oracle_binary=pin(G/'oracle_batch'),scope='Batch-only input adapters around unchanged1025 closure and independent origin-to-site definitions; no search code reused by oracle.'))
