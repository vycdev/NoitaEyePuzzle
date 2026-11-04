import sys;sys.dont_write_bytecode=True
"""Persistent input wrapper; per-call search and native caps are unchanged."""
from lg1013_common import *
def main():
 clock('batch_build_begin');s=(ROOT/'scripts/lg1013_engine.cpp').read_text();prefix=s[:s.index('int main(')]
 tail=s[s.index(' done:\n'):];tail=tail[:tail.rfind('}')]
 main=r'''
int main(int argc,char**argv){
 if(argc!=3)return 8;
 {ifstream f(argv[1],ios::binary);supplied=vector<uint8_t>(istreambuf_iterator<char>(f),{});if(supplied.empty())return 9;}
 if(string(argv[2])!="-"){ifstream f(argv[2],ios::binary);float x;while(f.read((char*)&x,4))language.push_back(x);}
 ios::sync_with_stdio(false);cin.tie(nullptr);int fixedA=-1,fixedN=-1;
 while(cin>>N>>A>>B>>cap>>limit>>enumerate_unused>>arm>>seed>>profile){
  if(N>NN||B>BB||A>30||reader(A-1)>=N||arm==3)return 2;
  if(fixedA<0){fixedA=A;fixedN=N;}else if(A!=fixedA||N!=fixedN)return 15;
  powers[0]=1;for(int n=1;n<=5;n++){powers[n]=powers[n-1]*A;offsets[n]=n==1?0:offsets[n-1]+powers[n-1];}
  if(!language.empty()&&language.size()!=offsets[5]+powers[5])return 10;
  if(supplied.size()!=(size_t)A*A*A*N)return 14;
  rng.seed(seed);nodes=keywords_started=keywords_finished=witnesses=0;evaluations=accepted=restarts=0;
  capped=limited=false;budget_cut=false;discrepancy_budget=lower_budget=0;completed_budget=-1;
  emitted.clear();best_fitness=-1e100;best_logp=0;best_depth=0;best_q.fill(0);
  for(int k=0;k<4;k++){int z;cin>>z;domains[k].resize(z);for(int&v:domains[k])cin>>v;}
  State initial;initial.q.fill(-1);initial.owner.fill(-1);
  for(int l=0;l<N;l++){int site;cin>>site;if(site>=0&&!assign_card(initial,l,site))return 3;}
  for(int b=0;b<B;b++){
   int n,p;cin>>n>>p;ciphertext[b].resize(n);crib[b].resize(p);
   for(int&v:ciphertext[b])cin>>v;for(int&v:crib[b])cin>>v;
   iota(initial.body[b].deck.begin(),initial.body[b].deck.begin()+N,0);
  }
  if(!cin)return 4;began=Clock::now();
  for(int w0:domains[0])for(int w1:domains[1])for(int w2:domains[2])for(int w3:domains[3]){
   if(capped||limited)goto done;if(expired()){capped=true;goto done;}
   keyword[0]=w0;keyword[1]=w1;keyword[2]=w2;keyword[3]=w3;keywords_started++;
   for(int a=0;a<A;a++)for(int p=0;p<N;p++)action[a][p]=supplied[((w0*A+w1)*A+a)*N+p];
   if(arm==1){for(int d=0;d<=N;d++){discrepancy_budget=d;lower_budget=d;budget_cut=false;search(initial);if(capped||limited)break;completed_budget=d;if(!budget_cut)break;}}
   else if(arm==2)anneal(initial);else search(initial);
   if(!capped&&!limited)keywords_finished++;
  }
'''
 target=ROOT/'scripts/lg1013_batch_engine.cpp';target.write_text(prefix+main+tail+'\n }\n}\n')
 subprocess.run(['clang++','-O3','-std=c++17',str(target),'-o',str(G/'batch_engine')],check=True)
 write(R/'BATCH_BUILD1013.json',dict(source_sha256=sha(target),binary_sha256=sha(G/'batch_engine'),base_source_sha256=sha(ROOT/'scripts/lg1013_engine.cpp'),changes='Load immutable A4 table/model once; reset all per-call globals; identical search/anneal/ordering/emission functions; skip unused CL action initialization. Same native timer boundary. One alphabet/N per process.'))
 clock('batch_build_complete')
if __name__=='__main__':main()
