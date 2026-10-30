from common import *
p=ROOT/'enumerate_fast613.cpp';s=p.read_text()
s=s.replace('int n,L,reads[3],k;','int n,L,A=3,reads[5],k;').replace('Action dom[3][36];int sizes[3];const Action*chosen[3]={nullptr,nullptr,nullptr};','Action dom[5][36];int sizes[5];const Action*chosen[5]={};').replace('int letters[126];','vector<int>letters;')
s=s.replace('int pending[3]','int pending[5]').replace('a<3','a<A').replace('a==3','a==A').replace('int names[3]={-1,-1,-1}','int names[5]={-1,-1,-1,-1,-1}').replace('int rr[3],pp[6]','int rr[5],pp[10]').replace('join(rr,3)','join(rr,A)').replace('join(pp,6)','join(pp,2*A)').replace('mask==7','mask==((1<<A)-1)')
s=s.replace('int n=z.n;if(n!=5&&n!=7&&n!=9)return 2;','int n=z.n;z.A=argc>4?stoi(argv[4]):3;int A=z.A;if((n!=5&&n!=7&&n!=9)||A<3||A>5)return 2;')
s=s.replace('if(ct[0][0]!=0||z.L>125)return 3;','if(ct[0][0]!=0)return 3;').replace('auto start=chrono::steady_clock::now();','z.letters.resize(z.nodes.size());auto start=chrono::steady_clock::now();')
start=s.index(' for(int r1=1;');end=s.index('  for(int i=0;i<n;i++)z.s[i]=i;',start)
s=s[:start]+''' vector<vector<int>> reader_sets;vector<int>tmp{0};
 auto build=[&](auto&&self,int at)->void{if(tmp.size()==A){reader_sets.push_back(tmp);return;}for(int v=at;v<n;v++){tmp.push_back(v);self(self,v+1);tmp.pop_back();}};build(build,1);
 for(auto rr:reader_sets){
  for(int a=0;a<A;a++)z.reads[a]=rr[a];bool inside[9]={};for(int a=0;a<A;a++)inside[z.reads[a]]=true;
  uint64_t legal[9]={};for(int pre=0;pre<n;pre++)for(int p=0;p<P;p++){
   int dest=pre==px[p]?py[p]:pre==py[p]?px[p]:pre;if(!inside[dest])legal[pre]|=1ULL<<p;
  }
  bool first_ok=true;for(auto &b:ct)if(!inside[b[0]])first_ok=false;
''' + s[end:]
s=s.replace('int pre[3]={inv[0],inv[r1],inv[r2]};','int pre[5];for(int a=0;a<A;a++)pre[a]=inv[z.reads[a]];')
s=s.replace('combos+=uint64_t(__builtin_popcountll(legal[pre[0]]))*__builtin_popcountll(legal[pre[1]])*__builtin_popcountll(legal[pre[2]]);','uint64_t product=1;for(int a=0;a<A;a++)product*=__builtin_popcountll(legal[pre[a]]);combos+=product;')
s=s.replace('uint64_t masks[3]={legal[pre[0]],legal[pre[1]],legal[pre[2]]};','uint64_t masks[5];for(int a=0;a<A;a++)masks[a]=legal[pre[a]];')
s=s.replace('int counts[3]={__builtin_popcountll(masks[0]),__builtin_popcountll(masks[1]),__builtin_popcountll(masks[2])};\n   opening+=uint64_t(counts[0])*counts[1]*counts[2];\n   if(!counts[0]||!counts[1]||!counts[2])continue;++viable_blocks;\n   z.k=!inside[pre[0]]+!inside[pre[1]]+!inside[pre[2]];','product=1;for(int a=0;a<A;a++)product*=__builtin_popcountll(masks[a]);opening+=product;if(!product)continue;++viable_blocks;\n   z.k=0;for(int a=0;a<A;a++)z.k+=!inside[pre[a]];')
(ROOT/'enumerate732.cpp').write_text(s)
save('REPAIR_LOG.json',dict(no_value=[dict(phase='before_new_packets',issue='generalization helper marker indentation caused substring error; no binary or scientific row produced',fix='use observed two-space marker')],logic=[],formatting=[]))
