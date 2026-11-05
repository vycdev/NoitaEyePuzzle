// Task1046 leader-frame legality census. Pinned P1 forced propagation only.
#define main pinned_p1_main
#include "hy1019_engine.cpp"
#undef main
struct Death1046 {int b=-1,t=-1,why=0;};
bool force1046(State&s,Death1046&d){
 bool changed=true;
 while(changed){changed=false;
  for(int b=B-1;b>=0;b--){auto&bs=s.body[b];
   while(bs.pos<(int)ciphertext[b].size()){
    int t=bs.pos,y=ciphertext[b][t],a=-1;
    if(t<(int)crib[b].size()){
     a=crib[b][t];if(!assign_card(s,y,bs.deck[reader(a)])){d={b,t,2};return false;}
    }else if(s.q[y]>=0){
     for(int z=0;z<A;z++)if(bs.deck[reader(z)]==s.q[y]){a=z;break;}
     if(a<0){d={b,t,1};return false;}
    }else break;
    advance(bs,a);changed=true;
   }
  }
 }return true;
}
int main(int argc,char**argv){
 if(argc!=2)return 8;
 {ifstream f(argv[1],ios::binary);supplied=vector<uint8_t>(istreambuf_iterator<char>(f),{});}
 ios::sync_with_stdio(false);cin.tie(nullptr);
 while(cin>>N>>A>>B>>cap>>limit>>enumerate_unused>>arm>>seed>>profile){
  // arm 0=DETACH,1=ENCIPH; profile=h. Input has full framed ciphertext,
  // transported cribs. All namings supplied on input refer to the preleader deck.
  powers[0]=1;for(int j=1;j<=5;j++)powers[j]=powers[j-1]*A;
  int h=profile;if(h<0||h>2||N>NN||B>BB||A>30||supplied.size()!=(size_t)A*A*A*N)return 2;
  for(int k=0;k<4;k++){int z;cin>>z;domains[k].resize(z);for(int&v:domains[k])cin>>v;}
  array<int,NN>given;given.fill(-1);for(int y=0;y<N;y++)cin>>given[y];
  vector<vector<int>>full(B);vector<int>leader(h,-1);
  for(int b=0;b<B;b++){
   int n,c;cin>>n>>c;full[b].resize(n);crib[b].resize(c);for(int&v:full[b])cin>>v;for(int&v:crib[b])cin>>v;
   if(n<h)return 3;for(int t=0;t<h;t++){if(b&&leader[t]!=full[b][t])return 4;leader[t]=full[b][t];}
   ciphertext[b]=vector<int>(full[b].begin()+h,full[b].end());
  }
  if(!cin)return 5;began=Clock::now();
  vector<int>live,base_deaths;map<array<int,3>,uint64_t>hist;uint64_t words=0,raw=0,basewords=0,complete=0;bool stop=false;
  for(int x:domains[0])for(int k:domains[1]){
   if(expired()){stop=true;goto done;}
   for(int z=0;z<A;z++)for(int p=0;p<N;p++)action[z][p]=supplied[((x*A+k)*A+z)*N+p];
   int push[30][NN];for(int a=0;a<A;a++)for(int p=0;p<N;p++)push[a][action[a][p]]=p;
   State initial;initial.q.fill(-1);initial.owner.fill(-1);
   for(int b=0;b<B;b++)iota(initial.body[b].deck.begin(),initial.body[b].deck.begin()+N,0);
   Death1046 d;bool baseok=force1046(initial,d);basewords++;
   base_deaths.push_back(baseok?-1:d.b*200+d.t+h);
   int exc=(A-k)%A;vector<int>first;
   if(arm&&h)first=x==0?vector<int>{0}:vector<int>{exc,exc==0?1:0};else first={-1};
   for(int cls=0;cls<(int)first.size();cls++)for(int second=0;second<(arm&&h==2?A:1);second++){
    int a0=first[cls],a1=second;int mult=arm&&h?(x==0?A:cls==0?1:A-1):1;
    int id=arm&&h?((x*A+k)*2+cls)*(h==2?A:1)+second:x*A+k;
    words++;raw+=mult;
    if(!baseok){hist[{d.b,d.t+h,d.why}]+=mult;continue;}
    State s=initial;bool ok=true;Death1046 why;
    if(arm&&h){
     int p0=push[a0][reader(a0)];if(h==2)p0=push[a1][p0];
     if(!assign_card(s,leader[0],p0)){ok=false;why={0,0,3};}
     if(ok&&h==2&&!assign_card(s,leader[1],push[a1][reader(a1)])){ok=false;why={0,1,3};}
    }
    if(ok)for(int y=0;y<N;y++)if(given[y]>=0){
     int p=given[y];if(arm&&h){p=push[a0][p];if(h==2)p=push[a1][p];}
     if(!assign_card(s,y,p)){ok=false;why={-1,0,4};break;}
    }
    if(ok){ok=force1046(s,why);if(!ok)why.t+=h;}
    if(ok){live.push_back(id);if(chosenbody(s)<0)complete++;}
    else hist[{why.b,why.t,why.why}]+=mult;
   }
  }
 done:
  cout<<"{\"status\":\""<<(stop?"UNRESOLVED":"ROOT_CENSUS")<<"\",\"words\":"<<words<<",\"base_roots\":"<<basewords<<",\"represented_roots\":"<<raw<<",\"root_complete\":"<<complete
      <<",\"language_evaluations\":0,\"naming_branches\":0,\"key_outputs\":0,\"seconds\":"<<chrono::duration<double>(Clock::now()-began).count()<<",\"survivor_ids\":[";
  for(size_t i=0;i<live.size();i++)cout<<(i?",":"")<<live[i];cout<<"],\"base_deaths\":[";
  for(size_t i=0;i<base_deaths.size();i++)cout<<(i?",":"")<<base_deaths[i];cout<<"],\"death_histogram\":[";
  bool comma=false;for(auto [loc,count]:hist){cout<<(comma?",":"")<<"["<<loc[0]<<","<<loc[1]<<","<<loc[2]<<","<<count<<"]";comma=true;}
  cout<<"]}"<<endl;
 }
}
