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
struct State { array<int,NN> q, owner; array<Body,BB> body; };
vector<uint8_t> supplied;
int N,A,B,limit,enumerate_unused,arm,profile; uint64_t seed; double cap;
vector<float> language; uint64_t offsets[6]{},powers[6]{};
mt19937_64 rng; uint64_t evaluations=0,accepted=0,restarts=0;
int discrepancy_budget=0,lower_budget=0,completed_budget=-1;
bool budget_cut=false; set<vector<int>> emitted;
array<int,NN> truthq; vector<int> truthranks;
double best_fitness=-1e100,best_logp=0; int best_depth=0;
array<int,NN> best_q,preferred_q; int best_keyword[4]{};vector<int> prior_ids;
map<pair<int,int>,array<int,NN>> seed_names; bool prefer=false;
int reader(int a){return A<=27?3*a:N*a/A;}
double logp(const Body&b,int a){int n=min(b.hlen+1,5);return language.empty()?-log((double)A):language[offsets[n]+b.context*A+a];}
void observe(Body&b,int a){b.score+=logp(b,a);b.context=(b.context*A+a)%powers[4];b.hlen=min(4,b.hlen+1);}
extern int keyword[4];
void keepbest(const State&s){double lp=0;int depth=0;for(int b=0;b<B;b++){lp+=s.body[b].score;depth+=s.body[b].pos;}double f=6*depth+lp;if(f>best_fitness){best_fitness=f;best_logp=lp;best_depth=depth;best_q=s.q;copy(keyword,keyword+4,best_keyword);}}

vector<int> domains[4], ciphertext[BB], crib[BB];
int pulls[30][30][NN], action[30][NN], keyword[4];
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
    if(t<(int)crib[b].size()){
     a=crib[b][t];if(!assign_card(s,lab,bs.deck[reader(a)]))return false;
    }else if(s.q[lab]>=0){
     for(int j=0;j<A;j++)if(bs.deck[reader(j)]==s.q[lab]){a=j;break;}
     if(a<0)return false;
    }else break;
    advance(bs,a);changed=true;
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
  auto c=candidates[i];State child=s;assign_card(child,lab,c.site);advance(child.body[chosen],c.a);search(child,used+cost);
  if(capped||limited)return;
 }
}
struct Evaluation{double lp=0,fitness=0;int depth=0;bool full=true;};
Evaluation evaluate(const State&root,const array<int,NN>&q){
 Evaluation v;evaluations++;
 for(int b=0;b<B;b++){
  Body z=root.body[b];
  while(z.pos<(int)ciphertext[b].size()){
   int origin=q[ciphertext[b][z.pos]],a=-1;
   for(int j=0;j<A;j++)if(z.deck[reader(j)]==origin){a=j;break;}
   if(a<0||(z.pos<(int)crib[b].size()&&a!=crib[b][z.pos])){v.full=false;break;}
   advance(z,a);
  }
  v.depth+=z.pos;v.lp+=z.score;
 }v.fitness=6*v.depth+v.lp;return v;
}
void anneal(State root){
 if(!propagate(root))return;
 if(chosenbody(root)<0){search(root);return;}
 vector<int> labels,sites;for(int l=0;l<N;l++)if(root.q[l]<0)labels.push_back(l);for(int p=0;p<N;p++)if(root.owner[p]<0)sites.push_back(p);
 auto q=root.q;shuffle(sites.begin(),sites.end(),rng);for(int j=0;j<(int)labels.size();j++)q[labels[j]]=sites[j];
 auto current=evaluate(root,q);auto bestq=q;auto best=current;
 uniform_real_distribution<double> unit(0,1);
 while(!expired()){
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
 best_q=bestq;best_depth=best.depth;best_logp=best.lp;best_fitness=best.fitness;copy(keyword,keyword+4,best_keyword);
 cout<<"{\"type\":\"anneal_best\",\"keyword\":["<<keyword[0]<<","<<keyword[1]<<",0,0],\"q\":[";for(int l=0;l<N;l++)cout<<(l?",":"")<<bestq[l];cout<<"]}"<<endl;
 // Every final proposal is completed/refuted by the unchanged exact consumer.
 State final=root;final.q=bestq;final.owner.fill(-1);for(int l=0;l<N;l++)final.owner[bestq[l]]=l;
 bool hadcap=capped;capped=false;int savedarm=arm;arm=0;search(final);arm=savedarm;capped=hadcap||expired();
}


uint64_t exchange_trials=0,exchange_accepts=0;
void replica_exchange(State root){
 if(!propagate(root))return;
 if(chosenbody(root)<0){search(root);return;}
 // Reduced complete-set controls use exact enumeration, as in1047. This
 // fallback is not enabled on any full-size study packet.
 if(N<=7){int save=arm;arm=0;search(root);arm=save;return;}
 vector<int>labels,sites;for(int l=0;l<N;l++)if(root.q[l]<0)labels.push_back(l);for(int p=0;p<N;p++)if(root.owner[p]<0)sites.push_back(p);
 struct Replica{array<int,NN>q;Evaluation value;double temperature;uint64_t evaluations=0;};
 vector<Replica>rep(12);uniform_real_distribution<double>unit(0,1);
 auto remember=[&](const Evaluation&v,const array<int,NN>&q){if(v.fitness>best_fitness){best_fitness=v.fitness;best_logp=v.lp;best_depth=v.depth;best_q=q;copy(keyword,keyword+4,best_keyword);}};
 auto complete=[&](const Replica&r){if(!r.value.full)return;State final=root;final.q=r.q;final.owner.fill(-1);for(int l=0;l<N;l++)final.owner[r.q[l]]=l;int save=arm;arm=0;search(final);arm=save;};
 for(int r=0;r<12;r++){
  rep[r].q=root.q;shuffle(sites.begin(),sites.end(),rng);for(int j=0;j<(int)labels.size();j++)rep[r].q[labels[j]]=sites[j];
  rep[r].temperature=.4*pow(30.,double(r)/11);rep[r].value=evaluate(root,rep[r].q);rep[r].evaluations++;remember(rep[r].value,rep[r].q);complete(rep[r]);if(limited)return;
 }
 for(uint64_t sweep=0;!expired()&&!limited;sweep++){
  if(labels.size()<2)break;
  for(auto&r:rep){
   if(limited||expired())break;
   int x=labels[rng()%labels.size()],y=labels[rng()%labels.size()];if(x==y)continue;
   swap(r.q[x],r.q[y]);auto proposal=evaluate(root,r.q);r.evaluations++;
   if(proposal.fitness>=r.value.fitness||log(max(unit(rng),1e-300))<(proposal.fitness-r.value.fitness)/r.temperature){r.value=proposal;accepted++;}else swap(r.q[x],r.q[y]);
   remember(r.value,r.q);complete(r);
   if(r.evaluations%100000==0){shuffle(sites.begin(),sites.end(),rng);for(int j=0;j<(int)labels.size();j++)r.q[labels[j]]=sites[j];r.value=evaluate(root,r.q);r.evaluations++;restarts++;remember(r.value,r.q);complete(r);}
  }
  if(sweep%32==31)for(int r=(sweep/32)%2;r+1<12;r+=2){exchange_trials++;double logratio=(1/rep[r].temperature-1/rep[r+1].temperature)*(rep[r+1].value.fitness-rep[r].value.fitness);if(log(max(unit(rng),1e-300))<min(0.,logratio)){swap(rep[r].q,rep[r+1].q);swap(rep[r].value,rep[r+1].value);exchange_accepts++;}}
 }
 cout<<"{\"type\":\"anneal_best\",\"keyword\":["<<keyword[0]<<","<<keyword[1]<<",0,0],\"q\":[";for(int l=0;l<N;l++)cout<<(l?",":"")<<best_q[l];cout<<"]}"<<endl;
 capped=expired();
}

int main(int argc,char**argv){
 if(argc<3||argc>4)return 8;
 if(argc==4){ifstream pf(argv[3]);int id;while(pf>>id)prior_ids.push_back(id);}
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
  exchange_trials=exchange_accepts=0;fill(best_keyword,best_keyword+4,-1);
  emitted.clear();best_fitness=-1e100;best_logp=0;best_depth=0;best_q.fill(0);
  for(int k=0;k<4;k++){int z;cin>>z;domains[k].resize(z);for(int&v:domains[k])cin>>v;}
  State initial;initial.q.fill(-1);initial.owner.fill(-1);
  for(int l=0;l<N;l++){int site;cin>>site;if(site>=0&&!assign_card(initial,l,site))return 3;}
  for(int b=0;b<B;b++){
   int n,p;cin>>n>>p;ciphertext[b].resize(n);crib[b].resize(p);
   for(int&v:ciphertext[b])cin>>v;for(int&v:crib[b])cin>>v;
   iota(initial.body[b].deck.begin(),initial.body[b].deck.begin()+N,0);
  }
  seed_names.clear();prefer=false;
  if(arm==5){int count;cin>>count;for(int i=0;i<count;i++){int x,k;cin>>x>>k;array<int,NN> q;q.fill(-1);for(int l=0;l<N;l++)cin>>q[l];seed_names[{x,k}]=q;}}
  if(!cin)return 4;began=Clock::now();
  vector<array<int,4>> visits;for(int w0:domains[0])for(int w1:domains[1])for(int w2:domains[2])for(int w3:domains[3])visits.push_back({w0,w1,w2,w3});
  if(!prior_ids.empty())stable_sort(visits.begin(),visits.end(),[&](auto&u,auto&v){auto rank=[&](auto&w){auto it=find(prior_ids.begin(),prior_ids.end(),w[0]*A+w[1]);return it-prior_ids.begin();};return rank(u)<rank(v);});
  for(auto word:visits){int w0=word[0],w1=word[1],w2=word[2],w3=word[3];
   if(capped||limited)goto done;if(expired()){capped=true;goto done;}
   keyword[0]=w0;keyword[1]=w1;keyword[2]=w2;keyword[3]=w3;keywords_started++;
   prefer=seed_names.count({w0,w1});if(prefer)preferred_q=seed_names[{w0,w1}];
   for(int a=0;a<A;a++)for(int p=0;p<N;p++)action[a][p]=supplied[((w0*A+w1)*A+a)*N+p];
   State audit=initial;bool root_legal=propagate(audit);int forced=0,rootdepth=0;for(int l=0;l<N;l++)forced+=audit.q[l]>=0;for(int b=0;b<B;b++)rootdepth+=audit.body[b].pos;cout<<"{\"type\":\"root\",\"keyword\":["<<w0<<","<<w1<<",0,0],\"legal\":"<<(root_legal?"true":"false")<<",\"forced\":"<<forced<<",\"depth\":"<<rootdepth<<"}"<<endl;
   if(arm==1||arm==5){for(int d=0;d<=N;d++){discrepancy_budget=d;lower_budget=d;budget_cut=false;search(initial);if(capped||limited)break;completed_budget=d;if(!budget_cut)break;}}
   else if(arm==2)anneal(initial);else if(arm==6)replica_exchange(initial);else search(initial);
   if(!capped&&!limited)keywords_finished++;
  }
 done:
 cout<<"{\"type\":\"summary\",\"status\":\""<<(capped?"UNKNOWN":limited?"WITNESS_LIMIT":witnesses?"EXHAUSTIVE":"EMPTY")
     <<"\",\"keys\":"<<witnesses<<",\"nodes\":"<<nodes<<",\"keywords_started\":"<<keywords_started
     <<",\"keywords_finished\":"<<keywords_finished<<",\"seconds\":"
     <<chrono::duration<double>(Clock::now()-began).count()
     <<",\"exchange_trials\":"<<exchange_trials<<",\"exchange_accepts\":"<<exchange_accepts<<",\"best_keyword\":["<<best_keyword[0]<<","<<best_keyword[1]<<",0,0]"
     <<",\"evaluations\":"<<evaluations<<",\"accepted\":"<<accepted<<",\"restarts\":"<<restarts
     <<",\"completed_discrepancy_budget\":"<<completed_budget<<",\"active_discrepancy_budget\":"<<discrepancy_budget
     <<",\"best_prefix_depth\":"<<best_depth<<",\"best_prefix_logp\":"<<best_logp<<",\"best_fitness\":"<<best_fitness<<",\"best_q\":[";
 for(int l=0;l<N;l++)cout<<(l?",":"")<<best_q[l];cout<<"]}"<<endl;

 }
}
