// Counts-only consumer of the pinned P1 puzzle propagator. No text/key output.
#define main pinned_p1_main
#include "hy1019_engine.cpp"
#undef main
int main(int argc,char**argv){
 if(argc!=2)return 8;
 {ifstream f(argv[1],ios::binary);supplied=vector<uint8_t>(istreambuf_iterator<char>(f),{});}
 ios::sync_with_stdio(false);cin.tie(nullptr);
 while(cin>>N>>A>>B>>cap>>limit>>enumerate_unused>>arm>>seed>>profile){
  if(N>NN||B>BB||A>30||reader(A-1)>=N||supplied.size()!=(size_t)A*A*A*N)return 2;
  powers[0]=1;for(int j=1;j<=5;j++)powers[j]=powers[j-1]*A;
  for(int k=0;k<4;k++){int z;cin>>z;domains[k].resize(z);for(int&v:domains[k])cin>>v;}
  State initial;initial.q.fill(-1);initial.owner.fill(-1);
  for(int l=0;l<N;l++){int site;cin>>site;if(site<0||!assign_card(initial,l,site))return 3;}
  for(int b=0;b<B;b++){int n,p;cin>>n>>p;if(p!=0)return 9;ciphertext[b].resize(n);crib[b].clear();for(int&v:ciphertext[b])cin>>v;iota(initial.body[b].deck.begin(),initial.body[b].deck.begin()+N,0);}
  if(!cin)return 4;began=Clock::now();vector<int>live;uint64_t words=0,complete=0;bool stop=false;
  for(int x:domains[0])for(int k:domains[1])for(int v:domains[2])for(int w:domains[3]){
   if(v||w)return 5;if(expired()){stop=true;goto done;}
   for(int z=0;z<A;z++)for(int p=0;p<N;p++)action[z][p]=supplied[((x*A+k)*A+z)*N+p];
   {State s=initial;if(propagate(s)){if(chosenbody(s)>=0)return 10;live.push_back(x*A+k);complete++;}}words++;
  }
 done:
  cout<<"{\"status\":\""<<(stop?"UNRESOLVED":"ROOT_CENSUS")<<"\",\"words\":"<<words<<",\"root_complete\":"<<complete<<",\"language_evaluations\":0,\"naming_branches\":0,\"key_outputs\":0,\"seconds\":"<<chrono::duration<double>(Clock::now()-began).count()<<",\"survivor_ids\":[";
  for(size_t i=0;i<live.size();i++)cout<<(i?",":"")<<live[i];cout<<"]}"<<endl;
 }
}
