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
using namespace std;
using Clock = chrono::steady_clock;
constexpr int NN=83, BB=9;
int inverse_sites[9][150];bool mapped=false;
struct Body { array<int16_t,150> original{};array<bool,150> credited{};int which=0;array<uint8_t,NN> deck{}; int pos=0,hlen=0; uint64_t context=0; double score=0; };
struct State { array<int,NN> q, owner; array<Body,BB> body; };
vector<uint8_t> supplied;
int N,A,B,limit,enumerate_unused,arm,profile; uint64_t seed; double cap;
vector<float> language; uint64_t offsets[6]{},powers[6]{};
mt19937_64 rng; uint64_t evaluations=0,accepted=0,restarts=0;
int discrepancy_budget=0,lower_budget=0,completed_budget=-1;
bool budget_cut=false; set<vector<int>> emitted;
array<int,NN> truthq; vector<int> truthranks;
double best_fitness=-1e100,best_logp=0; int best_depth=0;
array<int,NN> best_q;
int reader(int a){return A<=27?3*a:N*a/A;}
double logp(const Body&b,int a){int n=min(b.hlen+1,5);return language.empty()?-log((double)A):language[offsets[n]+b.context*A+a];}
void observe(Body&b,int a){
 if(!mapped){b.score+=logp(b,a);b.context=(b.context*A+a)%powers[4];b.hlen=min(4,b.hlen+1);return;}
 int j=inverse_sites[b.which][b.pos];b.original[j]=a;
 for(int q=j;q<=j+4&&q<150;q++){
  if(b.credited[q])continue;int lo=max(0,q-4),ix=0;bool ready=true;
  for(int k=lo;k<=q;k++){if(b.original[k]<0){ready=false;break;}ix=ix*A+b.original[k];}
  if(ready){int n=q-lo+1;b.score+=language.empty()?-log((double)A):language[offsets[n]+ix];b.credited[q]=true;}
 }
}
void keepbest(const State&s){double lp=0;int depth=0;for(int b=0;b<B;b++){lp+=s.body[b].score;depth+=s.body[b].pos;}double f=6*depth+lp;if(f>best_fitness){best_fitness=f;best_logp=lp;best_depth=depth;best_q=s.q;}}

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
  cout<<"{\"type\":\"witness\",\"nodes_at_emit\":"<<nodes<<",\"evaluations_at_emit\":"<<evaluations<<",\"keyword\":[";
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
    if(t<(int)crib[b].size()&&crib[b][t]>=0){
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
   if(aa<0||(z.pos<(int)crib[b].size()&&crib[b][z.pos]>=0&&aa!=crib[b][z.pos])){bad=true;break;}
   advance(z,aa);forced++;
  }
  // A detected failure is ordered last, never removed from the exact tree.
  out.push_back({a,site,forced,bad?-1e90:z.score-before});
 }
 if(language_order)stable_sort(out.begin(),out.end(),[](auto&u,auto&v){return u.score>v.score||(u.score==v.score&&u.a<v.a);});
 return out;
}
void search(State s,int used=0){
 nodes++;if((nodes&1023)==0&&expired()){capped=true;return;}
 if(!propagate(s))return;keepbest(s);int chosen=chosenbody(s);
 if(chosen<0){if(arm!=1||used>=lower_budget)emit(s);return;}
 int lab=ciphertext[chosen][s.body[chosen].pos];auto candidates=ordered(s,chosen,arm==1||arm==3);
 if(arm==3){
  int index=-1;for(int i=0;i<(int)candidates.size();i++)if(candidates[i].site==truthq[lab])index=i;
  if(index<0){cerr<<"truth path absent";exit(11);}truthranks.push_back(index+1);auto c=candidates[index];
  cout<<"{\"type\":\"trace\",\"body\":"<<chosen<<",\"position\":"<<s.body[chosen].pos<<",\"label\":"<<lab<<",\"rank\":"<<index+1<<",\"choices\":"<<candidates.size()<<",\"letter\":"<<c.a<<",\"forced\":"<<c.forced<<",\"score\":"<<c.score<<"}"<<endl;
  assign_card(s,lab,c.site);advance(s.body[chosen],c.a);search(s);return;
 }
 for(int i=0;i<(int)candidates.size();i++){
  int cost=(arm==1&&i>0)?1:0;
  if(arm==1&&used+cost>discrepancy_budget){budget_cut=true;continue;}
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
   if(a<0||(z.pos<(int)crib[b].size()&&crib[b][z.pos]>=0&&a!=crib[b][z.pos])){v.full=false;break;}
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
 best_q=bestq;best_depth=best.depth;best_logp=best.lp;best_fitness=best.fitness;
 // Every final proposal is completed/refuted by the unchanged exact consumer.
 State final=root;final.q=bestq;final.owner.fill(-1);for(int l=0;l<N;l++)final.owner[bestq[l]]=l;
 bool hadcap=capped;capped=false;int savedarm=arm;arm=0;search(final);arm=savedarm;capped=hadcap||expired();
}

void set_whole_actions(){
 for(int a=0;a<A;a++)copy(pulls[a][keyword[a%4]],pulls[a][keyword[a%4]]+N,action[a]);
 if(!supplied.empty())for(int a=0;a<A;a++)for(int p=0;p<N;p++)action[a][p]=supplied[((keyword[0]*A+keyword[1])*A+a)*N+p];
}
Evaluation whole_evaluate(const State&root,const array<int,NN>&q){
 Evaluation v;evaluations++;int violations=0,total_distance=0;
 for(int b=0;b<B;b++){
  Body z=root.body[b];
  while(z.pos<(int)ciphertext[b].size()){
   int t=z.pos,origin=q[ciphertext[b][t]],best=-1,dist=N;
   int specified=t<(int)crib[b].size()?crib[b][t]:-1;
   for(int a=0;a<A;a++){
    if(specified>=0&&a!=specified)continue;
    int d=abs(origin-(int)z.deck[reader(a)]);d=min(d,N-d);
    if(d<dist){dist=d;best=a;}
   }
   if(best<0)abort();
   if(dist){v.full=false;violations++;total_distance+=dist;}else v.depth++;
   // Complete the projected body even after a physical mismatch. A projected
   // letter is an objective aid, never a decoded/certified puzzle character.
   advance(z,best);
  }
  v.lp+=z.score;
 }
 v.fitness=v.lp-8.0*violations-.15*total_distance;return v;
}
void whole_global(State root){
 vector<int> labels,sites;
 for(int l=0;l<N;l++)if(root.q[l]<0)labels.push_back(l);
 for(int p=0;p<N;p++)if(root.owner[p]<0)sites.push_back(p);
 for(int j=0;j<4;j++)keyword[j]=domains[j][rng()%domains[j].size()];
 set_whole_actions();keywords_started=1;
 auto q=root.q;shuffle(sites.begin(),sites.end(),rng);
 for(int j=0;j<(int)labels.size();j++)q[labels[j]]=sites[j];
 auto cur=whole_evaluate(root,q);double best=-1e100;array<int,4> bestword{};
 uniform_real_distribution<double> unit(0,1);uint64_t iterations=0;
 auto finish=[&](){
  State s=root;s.q=q;s.owner.fill(-1);for(int l=0;l<N;l++)s.owner[q[l]]=l;
  int old=arm;arm=0;search(s);arm=old;
 };
 while(!expired()){
  if(cur.fitness>best){best=cur.fitness;best_q=q;best_logp=cur.lp;best_depth=cur.depth;best_fitness=best;copy(keyword,keyword+4,bestword.begin());}
  if(cur.full){finish();if(limited)return;}
  if(labels.size()<2&&domains[0].size()==1&&domains[1].size()==1)break;
  auto nextq=q;array<int,4> oldword;copy(keyword,keyword+4,oldword.begin());
  bool wordmove=labels.size()<2||unit(rng)<.10;
  if(wordmove){int j=rng()%2;keyword[j]=domains[j][rng()%domains[j].size()];set_whole_actions();keywords_started++;}
  else{int x=labels[rng()%labels.size()],y=labels[rng()%labels.size()];swap(nextq[x],nextq[y]);}
  auto prop=whole_evaluate(root,nextq);iterations++;
  double phase=(iterations%20000)/20000.0,temp=20*pow(.025,phase);
  if(prop.fitness>=cur.fitness||unit(rng)<exp((prop.fitness-cur.fitness)/temp)){q=nextq;cur=prop;accepted++;}
  else if(wordmove){copy(oldword.begin(),oldword.end(),keyword);set_whole_actions();}
  if(iterations%2000==0){
   shuffle(sites.begin(),sites.end(),rng);for(int j=0;j<(int)labels.size();j++)q[labels[j]]=sites[j];
   for(int j=0;j<2;j++)keyword[j]=domains[j][rng()%domains[j].size()];set_whole_actions();cur=whole_evaluate(root,q);restarts++;
  }
 }
 // The whole-body objective has no acceptance threshold. Only the exact
 // physical/crib finish can emit a key, including at the best final proposal.
 q=best_q;copy(bestword.begin(),bestword.end(),keyword);set_whole_actions();
 State final=root;final.q=q;final.owner.fill(-1);for(int l=0;l<N;l++)final.owner[q[l]]=l;
 int old=arm;arm=0;search(final);arm=old;capped=expired();
}

int main(int argc,char**argv){
 if(argc<3)return 8;if(string(argv[1])!="-"){ifstream f(argv[1],ios::binary);supplied=vector<uint8_t>(istreambuf_iterator<char>(f),{});if(supplied.empty())return 9;}
 ios::sync_with_stdio(false);cin.tie(nullptr);
 cin>>N>>A>>B>>cap>>limit>>enumerate_unused>>arm>>seed>>profile;rng.seed(seed);
 powers[0]=1;for(int n=1;n<=5;n++){powers[n]=powers[n-1]*A;offsets[n]=n==1?0:offsets[n-1]+powers[n-1];}
 if(string(argv[2])!="-"){ifstream f(argv[2],ios::binary);float x;while(f.read((char*)&x,4))language.push_back(x);if(language.size()!=offsets[5]+powers[5])return 10;}
 if(argc==5){ifstream m(argv[4]);for(int b=0;b<B;b++)for(int t=0;t<150;t++)m>>inverse_sites[b][t];if(!m)return 14;mapped=true;}
 if(arm==3){if(argc!=4)return 12;ifstream f(argv[3]);for(int l=0;l<N;l++)f>>truthq[l];if(!f)return 13;}

 if(N>NN||B>BB||A>30||reader(A-1)>=N)return 2;
 for(int k=0;k<4;k++){int size;cin>>size;domains[k].resize(size);for(int&v:domains[k])cin>>v;}
 State initial;initial.q.fill(-1);initial.owner.fill(-1);
 for(int l=0;l<N;l++){int site;cin>>site;if(site>=0 && !assign_card(initial,l,site))return 3;}
 for(int b=0;b<B;b++){
  int len,known;cin>>len>>known;ciphertext[b].resize(len);crib[b].resize(known);
  for(int&v:ciphertext[b])cin>>v;for(int&v:crib[b])cin>>v;
  initial.body[b].which=b;initial.body[b].original.fill(-1);iota(initial.body[b].deck.begin(),initial.body[b].deck.begin()+N,0);
 }
 if(!cin)return 4;
 init_pulls();began=Clock::now();
 if(arm==4){whole_global(initial);goto done;}
 for(int w0:domains[0])for(int w1:domains[1])for(int w2:domains[2])for(int w3:domains[3]){
  if(capped||limited)goto done;
  if(expired()){capped=true;goto done;}
  keyword[0]=w0;keyword[1]=w1;keyword[2]=w2;keyword[3]=w3;keywords_started++;
  for(int a=0;a<A;a++)copy(pulls[a][keyword[a%4]],pulls[a][keyword[a%4]]+N,action[a]);
  if(!supplied.empty())for(int a=0;a<A;a++)for(int p=0;p<N;p++)action[a][p]=supplied[((w0*A+w1)*A+a)*N+p];
  if(arm==1){
   for(int d=0;d<=N;d++){discrepancy_budget=d;lower_budget=d;budget_cut=false;search(initial);if(capped||limited)break;completed_budget=d;if(!budget_cut)break;}
  }else if(arm==2)anneal(initial);else search(initial);
  if(!capped&&!limited)keywords_finished++;
 }
 done:
 cout<<"{\"type\":\"summary\",\"status\":\""<<(capped?"UNKNOWN":limited?"WITNESS_LIMIT":witnesses?"EXHAUSTIVE":"EMPTY")
     <<"\",\"keys\":"<<witnesses<<",\"nodes\":"<<nodes<<",\"keywords_started\":"<<keywords_started
     <<",\"keywords_finished\":"<<keywords_finished<<",\"seconds\":"
     <<chrono::duration<double>(Clock::now()-began).count()
     <<",\"evaluations\":"<<evaluations<<",\"accepted\":"<<accepted<<",\"restarts\":"<<restarts
     <<",\"completed_discrepancy_budget\":"<<completed_budget<<",\"active_discrepancy_budget\":"<<discrepancy_budget
     <<",\"best_matched_sites\":"<<best_depth<<",\"best_prefix_logp\":"<<best_logp<<",\"best_fitness\":"<<best_fitness<<",\"best_q\":[";
 for(int l=0;l<N;l++)cout<<(l?",":"")<<best_q[l];cout<<"]}"<<endl;
}
