// Independent CL puzzle solver, derived only from ENGINE_SPEC981.md.
// Propagate every body to its next unknown card, then branch on a letter in
// the most advanced body (ties reverse body order). No frontier-domain ranking.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <vector>
#include <fstream>
#include <cmath>
#include <random>
#include <set>
#include <map>
using namespace std;
using Clock = chrono::steady_clock;
constexpr int NN=83, BB=9;
struct Body { array<uint8_t,NN> deck{}; int pos=0,hlen=0; uint64_t context=0; double score=0; };
struct State { array<int,NN> q, owner; array<Body,BB> body; array<int,1027> eq,pt; };
vector<uint8_t> supplied;
int N,A,B,limit,enumerate_unused,arm,profile; uint64_t seed; double cap;
vector<float> language; uint64_t offsets[6]{},powers[6]{};
mt19937_64 rng; uint64_t evaluations=0,accepted=0,restarts=0;
int discrepancy_budget=0,lower_budget=0,completed_budget=-1;
bool budget_cut=false; set<vector<int>> emitted;
array<int,NN> truthq; vector<int> truthranks;
double best_fitness=-1e100,best_logp=0; int best_depth=0;
array<int,NN> best_q,preferred_q;array<int,4> best_word;int keyword[4];
map<pair<int,int>,array<int,NN>> seed_names; bool prefer=false;
int reader(int a){return A<=27?3*a:N*a/A;}
double logp(const Body&b,int a){int n=min(b.hlen+1,5);return language.empty()?-log((double)A):language[offsets[n]+b.context*A+a];}
void observe(Body&b,int a){b.score+=logp(b,a);b.context=(b.context*A+a)%powers[4];b.hlen=min(4,b.hlen+1);}
void keepbest(const State&s){double lp=0;int depth=0;for(int b=0;b<B;b++){lp+=s.body[b].score;depth+=s.body[b].pos;}double f=6*depth+lp;if(f>best_fitness){best_fitness=f;best_logp=lp;best_depth=depth;best_q=s.q;copy(keyword,keyword+4,best_word.begin());}}

vector<int> domains[4], ciphertext[BB], crib[BB];
int tie_mode=0, total=0, off[BB]{}, component[1027]; vector<pair<int,int>> tie_pairs; vector<array<int,4>> root_order;
int find_component(int p){return component[p]==p?p:component[p]=find_component(component[p]);}
void join_component(int a,int b){a=find_component(a);b=find_component(b);if(a!=b)component[b]=a;}
bool record_letter(State&s,int b,int a){int p=off[b]+s.body[b].pos,c=find_component(p);if(s.eq[c]>=0&&s.eq[c]!=a)return false;s.eq[c]=a;s.pt[p]=a;return true;}

int pulls[30][30][NN], action[30][NN];
Clock::time_point began; bool capped=false, limited=false;
uint64_t nodes=0, keywords_started=0, keywords_finished=0, witnesses=0;
bool expired(){return chrono::duration<double>(Clock::now()-began).count()>=cap;}
void init_pulls(){
 for(int a=0;a<A;a++) for(int w=0;w<A;w++){
  int T[NN]; iota(T,T+N,0);
  for(int g=0;g<2;g++){
   vector<int> sites;
   for(int i=0;i<N;i++) if((i%3==0 && i/3<A)==(g==0))sites.push_back(i);
   int n=sites.size(); if(!n)continue;
   vector<int> route(n);iota(route.begin(),route.end(),0);
   sort(route.begin(),route.end(),[&](int x,int y){
    return pair<int,int>((x+a+3*w)%5,(x+2*w+a/3)%n)<
           pair<int,int>((y+a+3*w)%5,(y+2*w+a/3)%n);
   });
   for(int j=0;j<n;j++)T[sites[route[j]]]=sites[route[(j+1+a%3)%n]];
  }
  for(int i=0;i<N;i++)pulls[a][w][i]=T[(i+1)%N];
 }
}
void advance(Body& b,int a){
 observe(b,a);
 array<uint8_t,NN> old=b.deck;
 for(int i=0;i<N;i++)b.deck[i]=old[action[a][i]];
 b.pos++;
}
bool assign_card(State& s,int label,int site){
 if(s.q[label]>=0)return s.q[label]==site;
 if(s.owner[site]>=0)return false;
 s.q[label]=site;s.owner[site]=label;return true;
}
void emit(State& s){
 vector<int> labels,sites;
 for(int l=0;l<N;l++)if(s.q[l]<0)labels.push_back(l);
 for(int i=0;i<N;i++)if(s.owner[i]<0)sites.push_back(i);
 do{
  State complete=s;
  for(size_t j=0;j<labels.size();j++)complete.q[labels[j]]=sites[j];
  vector<int> signature(keyword,keyword+4);for(int l=0;l<N;l++)signature.push_back(complete.q[l]);
  if(!emitted.insert(signature).second)continue;
  cout<<"{\"type\":\"witness\",\"nodes_at_emit\":"<<nodes<<",\"evaluations_at_emit\":"<<evaluations<<",\"seconds_at_emit\":"<<chrono::duration<double>(Clock::now()-began).count()<<",\"keyword\":[";
  for(int j=0;j<4;j++)cout<<(j?",":"")<<keyword[j];
  cout<<"],\"q\":[";for(int j=0;j<N;j++)cout<<(j?",":"")<<complete.q[j];
  cout<<"],\"unseen\":"<<labels.size()<<"}"<<endl;
  witnesses++;
  if(witnesses>=(uint64_t)limit){limited=true;return;}
  if(!enumerate_unused)break;
 }while(next_permutation(sites.begin(),sites.end()));
}

// Same all-body fixed point as995; legal rejection conditions unchanged.
bool propagate(State& s){
 bool changed=true;
 while(changed){changed=false;
  for(int b=B-1;b>=0;b--){Body&bs=s.body[b];
   while(bs.pos<(int)ciphertext[b].size()){
    int t=bs.pos,lab=ciphertext[b][t],a=-1;
    int want=s.eq[find_component(off[b]+t)];
    if(t<(int)crib[b].size()){if(want>=0&&want!=crib[b][t])return false;want=crib[b][t];}
    if(want>=0){
     a=want;if(!assign_card(s,lab,bs.deck[reader(a)]))return false;
    }else if(s.q[lab]>=0){
     for(int j=0;j<A;j++)if(bs.deck[reader(j)]==s.q[lab]){a=j;break;}
     if(a<0)return false;
    }else break;
    if(!record_letter(s,b,a))return false;advance(bs,a);changed=true;
   }
  }
 }return true;
}
int chosenbody(const State&s){int chosen=-1;for(int b=B-1;b>=0;b--)if(s.body[b].pos<(int)ciphertext[b].size())if(chosen<0||s.body[b].pos>s.body[chosen].pos)chosen=b;return chosen;}
struct Candidate{int a,site,forced;double score;};
vector<Candidate> ordered(const State&s,int b,bool language_order){
 vector<Candidate> out;int label=ciphertext[b][s.body[b].pos];
 for(int a=0;a<A;a++){
  int site=s.body[b].deck[reader(a)];if(s.owner[site]>=0)continue;
  Body z=s.body[b];double before=z.score;advance(z,a);int forced=1;bool bad=false;
  if(language_order)while(z.pos<(int)ciphertext[b].size()){
   int l=ciphertext[b][z.pos];int origin=l==label?site:s.q[l];if(origin<0)break;
   int aa=-1;for(int j=0;j<A;j++)if(z.deck[reader(j)]==origin){aa=j;break;}
   if(aa<0||(z.pos<(int)crib[b].size()&&aa!=crib[b][z.pos])){bad=true;break;}
   advance(z,aa);forced++;
  }
  // A detected failure is ordered last, never removed from the exact tree.
  out.push_back({a,site,forced,bad?-1e90:z.score-before});
 }
 if(language_order)stable_sort(out.begin(),out.end(),[](auto&u,auto&v){return u.score>v.score||(u.score==v.score&&u.a<v.a);});
 if(arm==5&&prefer){auto it=find_if(out.begin(),out.end(),[&](auto&c){return c.site==preferred_q[label];});if(it!=out.end())rotate(out.begin(),it,it+1);}
 return out;
}
void search(State s,int used=0){
 nodes++;if((nodes&1023)==0&&expired()){capped=true;return;}
 if(!propagate(s))return;keepbest(s);int chosen=chosenbody(s);
 if(chosen<0){if((arm!=1&&arm!=5)||used>=lower_budget)emit(s);return;}
 int lab=ciphertext[chosen][s.body[chosen].pos];auto candidates=ordered(s,chosen,arm==1||arm==3||arm==5);
 if(arm==3){
  int index=-1;for(int i=0;i<(int)candidates.size();i++)if(candidates[i].site==truthq[lab])index=i;
  if(index<0){cerr<<"truth path absent";exit(11);}truthranks.push_back(index+1);auto c=candidates[index];
  cout<<"{\"type\":\"trace\",\"body\":"<<chosen<<",\"position\":"<<s.body[chosen].pos<<",\"label\":"<<lab<<",\"rank\":"<<index+1<<",\"choices\":"<<candidates.size()<<",\"letter\":"<<c.a<<",\"forced\":"<<c.forced<<",\"score\":"<<c.score<<"}"<<endl;
  assign_card(s,lab,c.site);advance(s.body[chosen],c.a);search(s);return;
 }
 for(int i=0;i<(int)candidates.size();i++){
  int cost=((arm==1||arm==5)&&i>0)?1:0;
  if((arm==1||arm==5)&&used+cost>discrepancy_budget){budget_cut=true;continue;}
  auto c=candidates[i];State child=s;assign_card(child,lab,c.site);if(!record_letter(child,chosen,c.a))continue;advance(child.body[chosen],c.a);search(child,used+cost);
  if(capped||limited)return;
 }
}
struct Evaluation{double lp=0,fitness=0;int depth=0;bool full=true;};
Evaluation evaluate(const State&root,const array<int,NN>&q){
 Evaluation v;evaluations++;auto eq=root.eq;auto pt=root.pt;
 for(int b=0;b<B;b++){
  Body z=root.body[b];
  while(z.pos<(int)ciphertext[b].size()){
   int origin=q[ciphertext[b][z.pos]],a=-1;
   for(int j=0;j<A;j++)if(z.deck[reader(j)]==origin){a=j;break;}
   if(a<0||(z.pos<(int)crib[b].size()&&a!=crib[b][z.pos])){v.full=false;break;}
   int pos=off[b]+z.pos,c=find_component(pos);
   if(eq[c]>=0&&eq[c]!=a){v.full=false;break;}eq[c]=a;pt[pos]=a;
   advance(z,a);
  }
  v.depth+=z.pos;v.lp+=z.score;
 }v.fitness=6*v.depth+v.lp;
 if(tie_mode==2)for(auto [a,b]:tie_pairs)if(pt[a]>=0&&pt[b]>=0&&pt[a]!=pt[b])v.fitness-=6;
 return v;
}
double root_slice=0; bool sliced_unfinished=false;
struct AnnealMemory { bool initialized=false; vector<int> labels,sites; array<int,NN> q,bestq; Evaluation current,best; };
map<pair<int,int>,AnnealMemory> memories;
void anneal(State root){
 auto root_began=Clock::now();
 if(!propagate(root))return;
 if(chosenbody(root)<0){search(root);return;}
 auto& memory=memories[{keyword[0],keyword[1]}];
 auto& labels=memory.labels;auto& sites=memory.sites;auto& q=memory.q;
 auto& current=memory.current;auto& bestq=memory.bestq;auto& best=memory.best;
 if(!memory.initialized){
  for(int l=0;l<N;l++)if(root.q[l]<0)labels.push_back(l);
  for(int p=0;p<N;p++)if(root.owner[p]<0)sites.push_back(p);
  q=root.q;shuffle(sites.begin(),sites.end(),rng);
  for(int j=0;j<(int)labels.size();j++)q[labels[j]]=sites[j];
  current=evaluate(root,q);bestq=q;best=current;memory.initialized=true;
  cout<<"{\"type\":\"chain_init\",\"keyword\":["<<keyword[0]<<","<<keyword[1]<<",0,0]}"<<endl;
 }
 uniform_real_distribution<double> unit(0,1);
 while(!expired() && (root_slice<=0 || chrono::duration<double>(Clock::now()-root_began).count()<root_slice)){
  if(current.full){State final=root;final.q=q;final.owner.fill(-1);for(int l=0;l<N;l++)final.owner[q[l]]=l;search(final);if(limited)return;}
  if(labels.size()<2)break;
  int x=labels[rng()%labels.size()],y=labels[rng()%labels.size()];if(x==y)continue;
  swap(q[x],q[y]);auto proposed=evaluate(root,q);
  // Geometric cooling with deterministic reheating; one serial chain.
  double phase=(evaluations%20000)/20000.0,temperature=8*pow(.05,phase);
  if(proposed.fitness>=current.fitness||unit(rng)<exp((proposed.fitness-current.fitness)/temperature)){current=proposed;accepted++;}else swap(q[x],q[y]);
  if(current.fitness>best.fitness){best=current;bestq=q;}
  if(evaluations%100000==0){shuffle(sites.begin(),sites.end(),rng);for(int j=0;j<(int)labels.size();j++)q[labels[j]]=sites[j];current=evaluate(root,q);restarts++;}
 }
 if(root_slice>0 && !expired())sliced_unfinished=true;
 copy(keyword,keyword+4,best_word.begin());best_q=bestq;best_depth=best.depth;best_logp=best.lp;best_fitness=best.fitness;
 cout<<"{\"type\":\"anneal_best\",\"keyword\":["<<keyword[0]<<","<<keyword[1]<<",0,0],\"q\":[";for(int l=0;l<N;l++)cout<<(l?",":"")<<bestq[l];cout<<"]}"<<endl;
 // Every final proposal is completed/refuted by the unchanged exact consumer.
 State final=root;final.q=bestq;final.owner.fill(-1);for(int l=0;l<N;l++)final.owner[bestq[l]]=l;
 bool hadcap=capped;capped=false;int savedarm=arm;arm=0;search(final);arm=savedarm;capped=hadcap||expired();
}

int main(int argc,char**argv){
 if(argc!=4)return 8;root_slice=stod(argv[3]);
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
  State initial;initial.q.fill(-1);initial.owner.fill(-1);initial.eq.fill(-1);initial.pt.fill(-1);total=0;
  for(int l=0;l<N;l++){int site;cin>>site;if(site>=0&&!assign_card(initial,l,site))return 3;}
  for(int b=0;b<B;b++){
   int n,p;cin>>n>>p;off[b]=total;total+=n;ciphertext[b].resize(n);crib[b].resize(p);
   for(int&v:ciphertext[b])cin>>v;for(int&v:crib[b])cin>>v;
   iota(initial.body[b].deck.begin(),initial.body[b].deck.begin()+N,0);
  }
  seed_names.clear();prefer=false;
  if(arm==5){int count;cin>>count;for(int i=0;i<count;i++){int x,k;cin>>x>>k;array<int,NN> q;q.fill(-1);for(int l=0;l<N;l++)cin>>q[l];seed_names[{x,k}]=q;}}
  int pair_count,open_count,root_count;cin>>tie_mode>>pair_count;
  tie_pairs.clear();for(int i=0;i<pair_count;i++){int a,b;cin>>a>>b;tie_pairs.push_back({a,b});}
  iota(component,component+total,0);cin>>open_count;for(int i=0;i<open_count;i++){int a,b;cin>>a>>b;join_component(a,b);}
  if(tie_mode==1)for(auto [a,b]:tie_pairs)join_component(a,b);
  cin>>root_count;root_order.clear();for(int i=0;i<root_count;i++){int id;cin>>id;root_order.push_back({id/A,id%A,0,0});}
  if(!cin)return 4;began=Clock::now();
  if(root_order.empty())for(int w0:domains[0])for(int w1:domains[1])for(int w2:domains[2])for(int w3:domains[3])root_order.push_back({w0,w1,w2,w3});
  for(int round=0;;round++){
  for(auto word:root_order){int w0=word[0],w1=word[1],w2=word[2],w3=word[3];
   if(capped||limited)goto done;if(expired()){capped=true;goto done;}
   keyword[0]=w0;keyword[1]=w1;keyword[2]=w2;keyword[3]=w3;keywords_started++;
   prefer=seed_names.count({w0,w1});if(prefer)preferred_q=seed_names[{w0,w1}];
   for(int a=0;a<A;a++)for(int p=0;p<N;p++)action[a][p]=supplied[((w0*A+w1)*A+a)*N+p];
   auto root_started=Clock::now();
   State audit=initial;bool legal=propagate(audit);int bound=0,depth=0;for(int l=0;l<N;l++)bound+=audit.q[l]>=0;for(int b=0;b<B;b++)depth+=audit.body[b].pos;
   cout<<"{\"type\":\"root\",\"keyword\":["<<w0<<","<<w1<<",0,0],\"legal\":"<<(legal?"true":"false")<<",\"bound\":"<<bound<<",\"depth\":"<<depth<<",\"q\":[";for(int l=0;l<N;l++)cout<<(l?",":"")<<audit.q[l];cout<<"]}"<<endl;
   if(arm==1||arm==5){for(int d=0;d<=N;d++){discrepancy_budget=d;lower_budget=d;budget_cut=false;search(initial);if(capped||limited)break;completed_budget=d;if(!budget_cut)break;}}
   else if(arm==2)anneal(initial);else search(initial);
   cout<<"{\"type\":\"root_finish\",\"keyword\":["<<w0<<","<<w1<<",0,0],\"seconds\":"<<chrono::duration<double>(Clock::now()-root_started).count()<<",\"elapsed\":"<<chrono::duration<double>(Clock::now()-began).count()<<"}"<<endl;
   if(!capped&&!limited)keywords_finished++;
  }
  if(root_slice<=0 || !sliced_unfinished)break;
  }
 done:
 cout<<"{\"type\":\"summary\",\"status\":\""<<(limited?"WITNESS_LIMIT":(capped||sliced_unfinished)?"UNKNOWN":witnesses?"EXHAUSTIVE":"EMPTY")
     <<"\",\"keys\":"<<witnesses<<",\"nodes\":"<<nodes<<",\"keywords_started\":"<<keywords_started
     <<",\"keywords_finished\":"<<keywords_finished<<",\"seconds\":"
     <<chrono::duration<double>(Clock::now()-began).count()
     <<",\"evaluations\":"<<evaluations<<",\"accepted\":"<<accepted<<",\"restarts\":"<<restarts
     <<",\"completed_discrepancy_budget\":"<<completed_budget<<",\"active_discrepancy_budget\":"<<discrepancy_budget
     <<",\"best_keyword\":["<<best_word[0]<<","<<best_word[1]<<",0,0]"<<",\"best_prefix_depth\":"<<best_depth<<",\"best_prefix_logp\":"<<best_logp<<",\"best_fitness\":"<<best_fitness<<",\"best_q\":[";
 for(int l=0;l<N;l++)cout<<(l?",":"")<<best_q[l];cout<<"]}"<<endl;

 }
}
