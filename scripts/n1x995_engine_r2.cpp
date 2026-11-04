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
#include <random>
#include <set>
#include <bitset>
using namespace std;
using Clock = chrono::steady_clock;
constexpr int NN=83, BB=9;
using Deps=bitset<84>;
struct Body { Deps why; array<uint8_t,NN> deck{}; int pos=0; };
struct State { array<int,NN> q, owner; array<Deps,NN> why; array<Body,BB> body; };
int N,A,B,limit,enumerate_unused,search_mode,profile; double cap;
uint64_t seed, localnodes=0, nodebudget=0, restarts=0, learned=0, backjumps=0, checks=0;
bool restart_cut=false; mt19937_64 rng; vector<uint8_t> supplied;
vector<int> bodyorder, letterorder;
uint64_t bydepth[84]{},bybody[9]{},bylabel[83]{},choices[28]{},fails[4]{};
int decision_label[84],decision_site[84];
struct Clause{vector<pair<int,int>> literals;};
array<Clause,512> clauses;array<bool,512> occupied{};vector<int> watchers[NN*NN];int next_clause=0;
void clear_clauses(){for(int i=0;i<512;i++)if(occupied[i]){for(auto [l,p]:clauses[i].literals)watchers[l*NN+p].clear();occupied[i]=false;}next_clause=0;}

set<vector<int>> emitted;
Deps conflict;
vector<int> domains[4], ciphertext[BB], crib[BB];
int pulls[27][27][NN], action[27][NN], keyword[4];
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
  cout<<"{\"type\":\"witness\",\"keyword\":[";
  for(int j=0;j<4;j++)cout<<(j?",":"")<<keyword[j];
  cout<<"],\"q\":[";for(int j=0;j<N;j++)cout<<(j?",":"")<<complete.q[j];
  cout<<"],\"unseen\":"<<labels.size()<<"}"<<endl;
  witnesses++;
  if(witnesses>=(uint64_t)limit){limited=true;return;}
  if(!enumerate_unused)break;
 }while(next_permutation(sites.begin(),sites.end()));
}

void learn(const State&s,Deps d){
 if(search_mode!=2||d.none()||d.count()>10)return;
 Clause c;for(int i=0;i<84;i++)if(d[i])c.literals.emplace_back(decision_label[i],decision_site[i]);
 int id=next_clause;next_clause=(next_clause+1)%512;
 if(occupied[id])for(auto [l,p]:clauses[id].literals){auto&v=watchers[l*NN+p];v.erase(remove(v.begin(),v.end(),id),v.end());}
 clauses[id]=move(c);occupied[id]=true;
 for(auto [l,p]:clauses[id].literals)watchers[l*NN+p].push_back(id);learned++;
}
bool bind995(State&s,int lab,int site,Deps why){
 if(s.q[lab]>=0){if(s.q[lab]==site)return true;conflict=why|s.why[lab];fails[0]++;return false;}
 if(s.owner[site]>=0){conflict=why|s.why[s.owner[site]];fails[1]++;return false;}
 s.q[lab]=site;s.owner[site]=lab;s.why[lab]=why;
 if(search_mode==2)for(int id:watchers[lab*NN+site]){
  bool hit=true;Deps explanation;
  for(auto [l,p]:clauses[id].literals){checks++;if(s.q[l]!=p){hit=false;break;}explanation|=s.why[l];}
  if(hit){conflict=explanation;fails[3]++;return false;}
 }
 return true;
}
Deps search(State s,int depth=0){
 uint64_t entry_witnesses=witnesses;
 nodes++;localnodes++;if(profile)bydepth[depth]++;
 if((nodes&1023)==0&&expired()){capped=true;return {};}
 if(nodebudget&&localnodes>=nodebudget){restart_cut=true;return {};}
 bool changed=true;
 while(changed){changed=false;
  for(int b:bodyorder){Body&bs=s.body[b];
   while(bs.pos<(int)ciphertext[b].size()){
    int t=bs.pos,lab=ciphertext[b][t],a=-1;
    if(t<(int)crib[b].size()){
     a=crib[b][t];if(!bind995(s,lab,bs.deck[3*a],bs.why)){learn(s,conflict);return conflict;}
    }else if(s.q[lab]>=0){
     int site=s.q[lab];for(int j=0;j<A;j++)if(bs.deck[3*j]==site){a=j;break;}
     if(a<0){conflict=bs.why|s.why[lab];fails[2]++;learn(s,conflict);return conflict;}
    }else break;
    bs.why|=s.why[lab];advance(bs,a);changed=true;
   }
  }
 }
 int chosen=-1;
 for(int b:bodyorder)if(s.body[b].pos<(int)ciphertext[b].size())
  if(chosen<0||s.body[b].pos>s.body[chosen].pos)chosen=b;
 if(chosen<0){emit(s);return {};}
 int lab=ciphertext[chosen][s.body[chosen].pos];
 if(profile){bybody[chosen]++;bylabel[lab]++;}
 Deps reason=s.body[chosen].why;int count=0;
 for(int a:letterorder){
  int site=s.body[chosen].deck[3*a];
  if(s.owner[site]>=0){reason|=s.why[s.owner[site]];continue;}
  count++;State child=s;Deps d=s.body[chosen].why;d.set(depth);
  decision_label[depth]=lab;decision_site[depth]=site;
  bool valid=bind995(child,lab,site,d);
  uint64_t before=witnesses;Deps result;
  if(valid){child.body[chosen].why|=d;advance(child.body[chosen],a);result=search(child,depth+1);}else result=conflict;
  if(capped||limited||restart_cut)return {};
  // A witness is a satisfying subtree, so conflict-directed skipping is
  // disabled for that return. Exhaustive enumeration still visits siblings.
  if(search_mode==2&&witnesses==before&&!result[depth]){backjumps++;learn(s,result);return result;}
  result.reset(depth);reason|=result;
 }
 if(profile)choices[count]++;
 if(search_mode==2&&witnesses==entry_witnesses)learn(s,reason);
 return reason;
}
int luby(int x){int k=1;while((1<<k)-1<x)k++;if(x==(1<<k)-1)return 1<<(k-1);return luby(x-(1<<(k-1))+1);}
void ordering(bool randomized){
 bodyorder.clear();letterorder.clear();for(int b=B-1;b>=0;b--)bodyorder.push_back(b);for(int a=0;a<A;a++)letterorder.push_back(a);
 if(randomized){shuffle(bodyorder.begin(),bodyorder.end(),rng);shuffle(letterorder.begin(),letterorder.end(),rng);}
}
int main(int argc,char**argv){
 if(argc!=2)return 8;if(string(argv[1])!="-"){ifstream f(argv[1],ios::binary);supplied=vector<uint8_t>(istreambuf_iterator<char>(f),{});if(supplied.empty())return 9;}
 ios::sync_with_stdio(false);cin.tie(nullptr);
 cin>>N>>A>>B>>cap>>limit>>enumerate_unused>>search_mode>>seed>>profile; if(search_mode>=10)search_mode-=10; rng.seed(seed);
 if(N>NN||B>BB||A>27||3*(A-1)>=N)return 2;
 for(int k=0;k<4;k++){int size;cin>>size;domains[k].resize(size);for(int&v:domains[k])cin>>v;}
 State initial;initial.q.fill(-1);initial.owner.fill(-1);
 for(int l=0;l<N;l++){int site;cin>>site;if(site>=0 && !assign_card(initial,l,site))return 3;}
 for(int b=0;b<B;b++){
  int len,known;cin>>len>>known;ciphertext[b].resize(len);crib[b].resize(known);
  for(int&v:ciphertext[b])cin>>v;for(int&v:crib[b])cin>>v;
  iota(initial.body[b].deck.begin(),initial.body[b].deck.begin()+N,0);
 }
 if(!cin)return 4;
 init_pulls();began=Clock::now();
 for(int w0:domains[0])for(int w1:domains[1])for(int w2:domains[2])for(int w3:domains[3]){
  if(capped||limited)goto done;
  if(expired()){capped=true;goto done;}
  keyword[0]=w0;keyword[1]=w1;keyword[2]=w2;keyword[3]=w3;keywords_started++;
  for(int a=0;a<A;a++)copy(pulls[a][keyword[a%4]],pulls[a][keyword[a%4]]+N,action[a]);
  if(!supplied.empty())for(int a=0;a<A;a++)for(int p=0;p<N;p++)action[a][p]=supplied[((w0*27+w1)*A+a)*N+p];
  clear_clauses();
  if(search_mode==1){
   for(int r=1;;r++){rng.seed(seed+(r-1)%8);ordering(true);localnodes=0;restart_cut=false;nodebudget=33554432ULL*luby(r);restarts++;search(initial);if(capped||limited||!restart_cut)break;}
  }else{ordering(seed!=0);nodebudget=0;search(initial);}

  if(!capped&&!limited)keywords_finished++;
 }
 done:
 cout<<"{\"type\":\"summary\",\"status\":\""<<(capped?"UNKNOWN":limited?"WITNESS_LIMIT":witnesses?"EXHAUSTIVE":"EMPTY")
     <<"\",\"keys\":"<<witnesses<<",\"nodes\":"<<nodes<<",\"keywords_started\":"<<keywords_started
     <<",\"keywords_finished\":"<<keywords_finished<<",\"seconds\":"
     <<chrono::duration<double>(Clock::now()-began).count()
     <<",\"restarts\":"<<restarts<<",\"learned\":"<<learned<<",\"backjumps\":"<<backjumps<<",\"clause_literal_checks\":"<<checks;
 auto arr=[&](const char*name,uint64_t*p,int n){cout<<",\""<<name<<"\":[";for(int i=0;i<n;i++)cout<<(i?",":"")<<p[i];cout<<"]";};
 arr("by_depth",bydepth,84);arr("by_body",bybody,9);arr("by_label",bylabel,83);arr("branch_choices",choices,28);arr("conflicts",fails,4);
 cout<<"}"<<endl;
}
