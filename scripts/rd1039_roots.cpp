// Exact A4 common-initial-offset quotient; no naming branch or key output.
// The pinned P1 State/actions are reused. Only its forced propagation is called.
#define main pinned_p1_main
#include "hy1019_engine.cpp"
#undef main
struct Death { int id,b,t,reason,multiplicity; };
string fault1039;
bool force1039(State&s,int&db,int&dt,int&why){
 bool changed=true;
 while(changed){changed=false;
  for(int b=B-1;b>=0;b--){auto&bs=s.body[b];
   while(bs.pos<(int)ciphertext[b].size()){
    int t=bs.pos,label=ciphertext[b][t],a=-1;
    if(t<(int)crib[b].size()){
     a=crib[b][t];if(!assign_card(s,label,bs.deck[reader(a)])){db=b;dt=t;why=2;return false;}
    }else if(s.q[label]>=0){
     for(int z=0;z<A;z++)if(bs.deck[reader(z)]==s.q[label]){a=z;break;}
     if(a<0){db=b;dt=t;why=1;return false;}
    }else break;
    advance(bs,a);changed=true;
   }
  }
 }
 return true;
}
// R is a forward physical-position permutation; H is the pinned reader chart.
array<int,NN> transform1039(const array<int,NN>&q,int k,int u,int v){
 if(fault1039=="drop_bank")u=0;
 if(fault1039=="wrong_group"){v=(v+u)%(N-A);u=0;}
 vector<int>h(N,-1),hi(N),bank,rest;
 for(int p=0;p<N;p++)((p%2==0&&p<2*A)?bank:rest).push_back(p);
 for(int z=0;z<A;z++)h[reader(z)]=bank[(z+k)%A];
 vector<bool>used(N);for(int p:h)if(p>=0)used[p]=true;
 int cursor=0;for(int&p:h)if(p<0){while(used[cursor])cursor++;p=cursor++;}
 for(int p=0;p<N;p++)hi[h[p]]=p;
 vector<int>r(N);iota(r.begin(),r.end(),0);
 for(int j=0;j<A;j++)r[bank[j]]=bank[(j+u)%A];
 for(int j=0;j<N-A;j++)r[rest[j]]=rest[(j+v)%(N-A)];
 auto out=q;for(int y=0;y<N;y++)if(q[y]>=0)out[y]=hi[r[h[q[y]]]];
 return out;
}
int main(int argc,char**argv){
 if(argc!=2&&argc!=3)return 8;if(argc==3)fault1039=argv[2];
 {ifstream f(argv[1],ios::binary);supplied=vector<uint8_t>(istreambuf_iterator<char>(f),{});}
 ios::sync_with_stdio(false);cin.tie(nullptr);
 while(cin>>N>>A>>B>>cap>>limit>>enumerate_unused>>arm>>seed>>profile){
  if(N>NN||B>BB||A>27||reader(A-1)>=N||supplied.size()!=(size_t)A*A*A*N)return 2;
  powers[0]=1;for(int j=1;j<=5;j++)powers[j]=powers[j-1]*A;
  for(int j=0;j<4;j++){int z;cin>>z;domains[j].resize(z);for(int&v:domains[j])cin>>v;}
  for(int j=0;j<4;j++)for(int v:domains[j])if(v<0||v>=(j==3?N-A:A))return 9;
  array<int,NN>given;given.fill(-1);bool free=true;
  for(int l=0;l<N;l++){cin>>given[l];if(given[l]>=N)return 3;if(given[l]>=0)free=false;}
  State initial;initial.q.fill(-1);initial.owner.fill(-1);
  for(int b=0;b<B;b++){
   int n,c;cin>>n>>c;ciphertext[b].resize(n);crib[b].resize(c);
   for(int&v:ciphertext[b])cin>>v;for(int&v:crib[b])cin>>v;
   iota(initial.body[b].deck.begin(),initial.body[b].deck.begin()+N,0);
  }
  if(!cin)return 4;began=Clock::now();
  vector<int>live;vector<Death>dead;uint64_t reps=0,raw=0,complete=0;bool stop=false;
  int offsets=domains[2].size()*domains[3].size();
  for(int x:domains[0])for(int k:domains[1]){
   for(int z=0;z<A;z++)for(int p=0;p<N;p++)action[z][p]=supplied[((x*A+k)*A+z)*N+p];
   for(int u:domains[2])for(int v:domains[3]){
    if(fault1039=="short_range"&&u==A-1)continue;
    if(free&&(u!=domains[2][0]||v!=domains[3][0]))continue;
    if(expired()){stop=true;goto done;}
    int multiplicity=free?offsets:1;State s=initial;
    if(!free){auto q=transform1039(given,k,u,v);for(int y=0;y<N;y++)if(q[y]>=0&&!assign_card(s,y,q[y]))return 3;}
    int b=-1,t=-1,why=0;bool ok=force1039(s,b,t,why);
    int id=free?x*A+k:((x*A+k)*A+u)*(N-A)+v;
    if(ok){live.push_back(id);if(chosenbody(s)<0)complete+=multiplicity;}
    else dead.push_back({id,b,t,why,multiplicity});
    reps++;raw+=multiplicity;
   }
  }
 done:
  cout<<"{\"status\":\""<<(stop?"UNRESOLVED":"ROOT_CENSUS")<<"\",\"words\":"<<reps<<",\"represented_roots\":"<<raw
      <<",\"root_complete\":"<<complete<<",\"offset_multiplicity\":"<<(free?offsets:1)
      <<",\"free_naming_quotient\":"<<(free?"true":"false")
      <<",\"language_evaluations\":0,\"naming_branches\":0,\"key_outputs\":0,\"seconds\":"
      <<chrono::duration<double>(Clock::now()-began).count()<<",\"survivor_ids\":[";
  for(size_t j=0;j<live.size();j++)cout<<(j?",":"")<<live[j];
  cout<<"],\"surviving_raw_roots\":"<<live.size()*(free?offsets:1)<<",\"first_contradictions\":[";
  for(size_t j=0;j<dead.size();j++){auto d=dead[j];cout<<(j?",":"")<<"["<<d.id<<","<<d.b<<","<<d.t<<","<<d.reason<<","<<d.multiplicity<<"]";}
  cout<<"]}"<<endl;
 }
}
