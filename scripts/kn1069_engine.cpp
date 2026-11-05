// Supplied-root Noita puzzle naming. The pinned 1066 action/advance/name
// primitives stay unchanged; this layer adds exact copy constraints and LDS.
#define main pinned_1066_main
#include "hy1019_engine.cpp"
#undef main
#include <iomanip>
#include <stdexcept>
using Mask=__uint128_t;
constexpr int PP=1027, SS=36;
struct KState {
 State s;
 array<int16_t,PP> eq{},pt{};
 array<Mask,NN> dom{};
 array<array<uint8_t,NN>,SS> snap{};
 uint64_t captured=0;
};
struct Block {int i,t,j,u,n,si,sj;vector<pair<int,int>> labels;};
vector<Block> blocks;
vector<pair<int,int>> equality;
vector<pair<int,int>> snap_positions;
int offk[BB],parentk[PP],totalp;
bool tracing=false;
uint64_t props=0,relations=0;
int maximum_bound=0,root_bound=0;
double next_progress=1;
array<int,NN> maximum_q;
int rootk(int p){return parentk[p]==p?p:parentk[p]=rootk(parentk[p]);}
Mask bit(int p){return Mask(1)<<p;}
int singleton(Mask m){if(!m||(m&(m-1)))return -1;uint64_t lo=uint64_t(m);return lo?__builtin_ctzll(lo):64+__builtin_ctzll(uint64_t(m>>64));}
bool restrictk(Mask&d,Mask allowed,bool&changed){Mask z=d&allowed;if(!z)return false;if(z!=d){d=z;changed=true;}return true;}
bool recordk(KState&k,int b,int a){int p=offk[b]+k.s.body[b].pos,c=rootk(p);if(k.eq[c]>=0&&k.eq[c]!=a)return false;k.eq[c]=a;k.pt[p]=a;return true;}
void capturek(KState&k,int b){for(int i=0;i<int(snap_positions.size());i++)if(snap_positions[i]==pair<int,int>(b,k.s.body[b].pos)) {k.snap[i]=k.s.body[b].deck;k.captured|=uint64_t(1)<<i;}}
Mask mapped(Mask m,const array<int,NN>&p){Mask z=0;while(m){uint64_t lo=uint64_t(m);int v=lo?__builtin_ctzll(lo):64+__builtin_ctzll(uint64_t(m>>64));m&=m-1;z|=bit(p[v]);}return z;}
bool krprop(KState&k){
 props++;bool changed=true;
 while(changed){
  changed=false;
  Mask free=0;for(int p=0;p<N;p++)if(k.s.owner[p]<0)free|=bit(p);
  for(int l=0;l<N;l++){
   if(k.s.q[l]>=0){if(!restrictk(k.dom[l],bit(k.s.q[l]),changed))return false;}
   else if(!restrictk(k.dom[l],free,changed))return false;
   int p=singleton(k.dom[l]);if(p>=0&&k.s.q[l]<0){if(!assign_card(k.s,l,p))return false;changed=true;}
  }
  // Chronological propagation is the1066 all-body fixed point, extended by
  // known equality letters. Each body starts from its own identity deck.
  for(int b=B-1;b>=0;b--){Body&bs=k.s.body[b];
   while(bs.pos<int(ciphertext[b].size())){
    capturek(k,b);int t=bs.pos,l=ciphertext[b][t],a=-1,want=k.eq[rootk(offk[b]+t)];
    if(t<int(crib[b].size())){if(want>=0&&want!=crib[b][t])return false;want=crib[b][t];}
    if(want>=0){a=want;int site=bs.deck[reader(a)];if(!(k.dom[l]&bit(site))||!assign_card(k.s,l,site))return false;}
    else if(k.s.q[l]>=0){for(int j=0;j<A;j++)if(bs.deck[reader(j)]==k.s.q[l]){a=j;break;}if(a<0)return false;}
    else break;
    if(!recordk(k,b,a))return false;advance(bs,a);changed=true;
   }
  }
  // All currently exposed members of an equality class must admit the same
  // letter. This can force a name without a language guess.
  array<uint32_t,PP> letters{};array<bool,PP> seen{};
  for(int b=0;b<B;b++){auto&bs=k.s.body[b];if(bs.pos==int(ciphertext[b].size()))continue;
   int c=rootk(offk[b]+bs.pos),l=ciphertext[b][bs.pos];uint32_t m=0;
   for(int a=0;a<A;a++)if((k.dom[l]&bit(bs.deck[reader(a)]))&&(k.s.owner[bs.deck[reader(a)]]<0||k.s.owner[bs.deck[reader(a)]]==l))m|=uint32_t(1)<<a;
   if(k.eq[c]>=0)m&=uint32_t(1)<<k.eq[c];
   if(seen[c])letters[c]&=m;else{seen[c]=true;letters[c]=m;}if(!letters[c])return false;
  }
  for(int b=0;b<B;b++){auto&bs=k.s.body[b];if(bs.pos==int(ciphertext[b].size()))continue;
   int c=rootk(offk[b]+bs.pos),l=ciphertext[b][bs.pos];uint32_t m=letters[c];Mask sites=0;
   for(int a=0;a<A;a++)if(m&(uint32_t(1)<<a))sites|=bit(bs.deck[reader(a)]);
   if(!restrictk(k.dom[l],sites,changed))return false;
   if((m&(m-1))==0&&k.eq[c]<0){k.eq[c]=__builtin_ctz(m);changed=true;}
  }
  // Equal text applies the same sequence of pulls. Therefore the starting
  // decks give an exact, time-independent bijection between copied labels.
  for(auto&h:blocks)if((k.captured&(uint64_t(1)<<h.si))&&(k.captured&(uint64_t(1)<<h.sj))){
   array<int,NN> p{},inv{};for(int z=0;z<N;z++){p[k.snap[h.si][z]]=k.snap[h.sj][z];inv[k.snap[h.sj][z]]=k.snap[h.si][z];}
   for(auto [u,v]:h.labels){relations++;
    if(u==v){Mask fix=0;for(int z=0;z<N;z++)if(p[z]==z)fix|=bit(z);if(!restrictk(k.dom[u],fix,changed))return false;}
    else if(!restrictk(k.dom[v],mapped(k.dom[u],p),changed)||!restrictk(k.dom[u],mapped(k.dom[v],inv),changed))return false;
   }
  }
 }
 return true;
}
void progressk(const KState&k,bool force=false){
 int n=0,depth=0;for(int l=0;l<N;l++)n+=k.s.q[l]>=0;for(int b=0;b<B;b++)depth+=k.s.body[b].pos;
 bool improved=n>maximum_bound;if(improved){maximum_bound=n;maximum_q=k.s.q;}
 double sec=chrono::duration<double>(Clock::now()-began).count();
 if(improved||force||sec>=next_progress){next_progress=sec+1;
  cout<<"{\"type\":\"progress\",\"seconds\":"<<sec<<",\"nodes\":"<<nodes<<",\"bound\":"<<n<<",\"maximum_bound\":"<<maximum_bound<<",\"depth\":"<<depth<<",\"discrepancy\":"<<discrepancy_budget<<",\"q\":[";
  for(int l=0;l<N;l++)cout<<(l?",":"")<<k.s.q[l];cout<<"]}"<<endl;
 }
}
bool verifyk(const KState&k,const array<int,NN>&q){
 array<int,NN> owner{};owner.fill(-1);for(int l=0;l<N;l++){if(q[l]<0||q[l]>=N||owner[q[l]]>=0)return false;owner[q[l]]=l;}
 array<int,PP> pt{};
 for(int b=0;b<B;b++){Body bs; iota(bs.deck.begin(),bs.deck.begin()+N,0);
  for(int t=0;t<int(ciphertext[b].size());t++){int a=k.pt[offk[b]+t];if(a<0||a>=A||owner[bs.deck[reader(a)]]!=ciphertext[b][t]||(t<int(crib[b].size())&&crib[b][t]!=a))return false;pt[offk[b]+t]=a;advance(bs,a);}
 }
 for(auto [u,v]:equality)if(pt[u]!=pt[v])return false;return true;
}
void emitk(KState&k){
 State s=k.s;vector<int> labels,sites;for(int l=0;l<N;l++)if(s.q[l]<0)labels.push_back(l);for(int p=0;p<N;p++)if(s.owner[p]<0)sites.push_back(p);
 do{for(int i=0;i<int(labels.size());i++)s.q[labels[i]]=sites[i];if(!verifyk(k,s.q))throw runtime_error("FAILED_CONTROL emission replay");
  vector<int> sig(s.q.begin(),s.q.begin()+N);if(!emitted.insert(sig).second)continue;
  cout<<"{\"type\":\"witness\",\"keyword\":["<<keyword[0]<<","<<keyword[1]<<",0,0],\"seconds_at_emit\":"<<chrono::duration<double>(Clock::now()-began).count()<<",\"nodes_at_emit\":"<<nodes<<",\"q\":[";
  for(int l=0;l<N;l++)cout<<(l?",":"")<<s.q[l];cout<<"],\"replay\":true}"<<endl;witnesses++;
  if(witnesses>=uint64_t(limit)){limited=true;return;}if(!enumerate_unused)break;
 }while(next_permutation(sites.begin(),sites.end()));
}
struct KCandidate{int a,site;double score;};
vector<KCandidate> orderk(const KState&k,int b){
 vector<KCandidate> out;int l=ciphertext[b][k.s.body[b].pos];double before=0;int depth=0;for(int j=0;j<B;j++){before+=k.s.body[j].score;depth+=k.s.body[j].pos;}
 for(int a=0;a<A;a++){int site=k.s.body[b].deck[reader(a)];if(!(k.dom[l]&bit(site))||k.s.owner[site]>=0)continue;
  KState child=k;if(!assign_card(child.s,l,site)||!krprop(child))continue;
  // Frozen1013 character log likelihood over the exact forced continuation.
  // Only ordering uses this score; every legality condition is exact.
  double after=0;for(int j=0;j<B;j++)after+=child.s.body[j].score;
  out.push_back({a,site,after-before});
 }
 stable_sort(out.begin(),out.end(),[](auto&x,auto&y){return x.score>y.score||(x.score==y.score&&x.a<y.a);});return out;
}
void searchk(KState k,int used=0){
 nodes++;if(expired()){capped=true;return;}if(!krprop(k))return;progressk(k);int b=chosenbody(k.s);
 if(b<0){if(tracing||used==discrepancy_budget)emitk(k);return;}
 int l=ciphertext[b][k.s.body[b].pos];auto candidates=orderk(k,b);
 if(tracing){int rank=-1;for(int i=0;i<int(candidates.size());i++)if(candidates[i].site==truthq[l])rank=i;
  if(rank<0)throw runtime_error("FAILED_CONTROL true path removed");auto c=candidates[rank];
  cout<<"{\"type\":\"trace\",\"label\":"<<l<<",\"body\":"<<b<<",\"position\":"<<k.s.body[b].pos<<",\"rank\":"<<rank+1<<",\"choices\":"<<candidates.size()<<",\"score\":"<<c.score<<"}"<<endl;
  assign_card(k.s,l,c.site);searchk(k);return;
 }
 for(int i=0;i<int(candidates.size());i++){int cost=i>0;if(used+cost>discrepancy_budget){budget_cut=true;continue;}KState child=k;assign_card(child.s,l,candidates[i].site);searchk(child,used+cost);if(capped||limited)return;}
}
int main(int argc,char**argv){
 if(argc!=3)return 8;{ifstream f(argv[1],ios::binary);supplied=vector<uint8_t>(istreambuf_iterator<char>(f),{});}if(string(argv[2])!="-"){ifstream f(argv[2],ios::binary);float x;while(f.read((char*)&x,4))language.push_back(x);}
 ios::sync_with_stdio(false);cin.tie(nullptr);cout<<setprecision(12);
 while(cin>>N>>A>>B>>cap>>limit>>enumerate_unused>>arm>>seed>>profile){
  if(N>NN||B>BB||A>30||reader(A-1)>=N||supplied.size()!=size_t(A*A*A*N))return 2;
  powers[0]=1;for(int n=1;n<=5;n++){powers[n]=powers[n-1]*A;offsets[n]=n==1?0:offsets[n-1]+powers[n-1];}if(!language.empty()&&language.size()!=offsets[5]+powers[5])return 10;
  for(int j=0;j<4;j++){int n;cin>>n;domains[j].resize(n);for(int&v:domains[j])cin>>v;}if(domains[0].size()!=1||domains[1].size()!=1)return 5;
  keyword[0]=domains[0][0];keyword[1]=domains[1][0];keyword[2]=keyword[3]=0;
  for(int a=0;a<A;a++)for(int p=0;p<N;p++)action[a][p]=supplied[((keyword[0]*A+keyword[1])*A+a)*N+p];
  KState initial;initial.s.q.fill(-1);initial.s.owner.fill(-1);initial.eq.fill(-1);initial.pt.fill(-1);for(int l=0;l<N;l++){initial.dom[l]=(bit(N)-1);int p;cin>>p;if(p>=0&&!assign_card(initial.s,l,p))return 3;}
  totalp=0;for(int b=0;b<B;b++){int n,c;cin>>n>>c;offk[b]=totalp;totalp+=n;if(totalp>PP)return 6;ciphertext[b].resize(n);crib[b].resize(c);for(int&v:ciphertext[b])cin>>v;for(int&v:crib[b])cin>>v;iota(initial.s.body[b].deck.begin(),initial.s.body[b].deck.begin()+N,0);}
  iota(parentk,parentk+totalp,0);equality.clear();int ne;cin>>ne;for(int i=0;i<ne;i++){int u,v;cin>>u>>v;if(u<0||v<0||u>=totalp||v>=totalp)return 7;equality.push_back({u,v});parentk[rootk(v)]=rootk(u);}
  int nb;cin>>nb;blocks.clear();snap_positions.clear();auto snapid=[](int b,int t){pair<int,int>p{b,t};auto it=find(snap_positions.begin(),snap_positions.end(),p);if(it==snap_positions.end()){snap_positions.push_back(p);return int(snap_positions.size()-1);}return int(it-snap_positions.begin());};
  for(int i=0;i<nb;i++){Block h;cin>>h.i>>h.t>>h.j>>h.u>>h.n;h.si=snapid(h.i,h.t);h.sj=snapid(h.j,h.u);set<pair<int,int>> labels;for(int t=0;t<h.n;t++)labels.insert({ciphertext[h.i][h.t+t],ciphertext[h.j][h.u+t]});h.labels.assign(labels.begin(),labels.end());blocks.push_back(h);}if(snap_positions.size()>SS)return 9;
  tracing=profile==9;if(tracing)for(int l=0;l<N;l++)cin>>truthq[l];if(!cin)return 4;
  nodes=witnesses=props=relations=0;capped=limited=false;emitted.clear();maximum_bound=0;maximum_q.fill(-1);next_progress=1;completed_budget=-1;began=Clock::now();
  bool legal=krprop(initial);root_bound=0;for(int l=0;l<N;l++)root_bound+=initial.s.q[l]>=0;
  cout<<"{\"type\":\"root\",\"legal\":"<<(legal?"true":"false")<<",\"bound\":"<<root_bound<<"}"<<endl;
  if(legal){progressk(initial,true);for(int d=0;d<=N;d++){discrepancy_budget=d;budget_cut=false;searchk(initial);if(capped||limited)break;completed_budget=d;if(tracing||!budget_cut)break;}}
  cout<<"{\"type\":\"summary\",\"status\":\""<<(capped?"UNKNOWN":limited?"WITNESS_LIMIT":witnesses?"EXHAUSTIVE":"EMPTY")<<"\",\"keys\":"<<witnesses<<",\"seconds\":"<<chrono::duration<double>(Clock::now()-began).count()<<",\"nodes\":"<<nodes<<",\"propagations\":"<<props<<",\"relation_checks\":"<<relations<<",\"root_bound\":"<<root_bound<<",\"maximum_bound\":"<<maximum_bound<<",\"completed_discrepancy_budget\":"<<completed_budget<<",\"active_discrepancy_budget\":"<<discrepancy_budget<<",\"maximum_q\":[";
  for(int l=0;l<N;l++)cout<<(l?",":"")<<maximum_q[l];cout<<"]}"<<endl;
 }
}
