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
using namespace std;
using Clock = chrono::steady_clock;
constexpr int NN=83, BB=9;
struct Body { array<uint8_t,NN> deck{}; int pos=0; };
struct State { array<int,NN> q, owner; array<Body,BB> body; };
vector<uint8_t> supplied;
int N,A,B,limit,enumerate_unused; double cap;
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
  cout<<"{\"type\":\"witness\",\"keyword\":[";
  for(int j=0;j<4;j++)cout<<(j?",":"")<<keyword[j];
  cout<<"],\"q\":[";for(int j=0;j<N;j++)cout<<(j?",":"")<<complete.q[j];
  cout<<"],\"unseen\":"<<labels.size()<<"}"<<endl;
  witnesses++;
  if(witnesses>=(uint64_t)limit){limited=true;return;}
  if(!enumerate_unused)break;
 }while(next_permutation(sites.begin(),sites.end()));
}
void search(State s){
 nodes++; if((nodes&1023)==0 && expired()){capped=true;return;}
 // All-body forced-letter propagation reaches a fixed point. Binding the
 // branch card can unlock any body, regardless of its current clock position.
 bool changed=true;
 while(changed){
  changed=false;
  for(int b=B-1;b>=0;b--){
   Body& bs=s.body[b];
   while(bs.pos<(int)ciphertext[b].size()){
    int t=bs.pos,lab=ciphertext[b][t],a=-1;
    if(t<(int)crib[b].size()){
     a=crib[b][t];if(!assign_card(s,lab,bs.deck[3*a]))return;
    }else if(s.q[lab]>=0){
     int site=s.q[lab];for(int j=0;j<A;j++)if(bs.deck[3*j]==site){a=j;break;}
     if(a<0)return;
    }else break;
    advance(bs,a);changed=true;
   }
  }
 }
 int chosen=-1;
 for(int b=B-1;b>=0;b--)if(s.body[b].pos<(int)ciphertext[b].size()){
  if(chosen<0 || s.body[b].pos>s.body[chosen].pos)chosen=b;
 }
 if(chosen<0){emit(s);return;}
 int lab=ciphertext[chosen][s.body[chosen].pos];
 // Branch in plaintext-letter order, rather than initial-site order. Every
 // legal next reader is tried exactly once. Other bodies reject conflicts.
 for(int a=0;a<A;a++){
  int site=s.body[chosen].deck[3*a];
  if(s.owner[site]>=0)continue;
  State child=s; if(!assign_card(child,lab,site))continue;
  advance(child.body[chosen],a);search(child);
  if(capped||limited)return;
 }
}
int main(int argc,char**argv){
 if(argc!=2)return 8;if(string(argv[1])!="-"){ifstream f(argv[1],ios::binary);supplied=vector<uint8_t>(istreambuf_iterator<char>(f),{});if(supplied.empty())return 9;}
 ios::sync_with_stdio(false);cin.tie(nullptr);
 cin>>N>>A>>B>>cap>>limit>>enumerate_unused;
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
  search(initial);
  if(!capped&&!limited)keywords_finished++;
 }
 done:
 cout<<"{\"type\":\"summary\",\"status\":\""<<(capped?"UNKNOWN":limited?"WITNESS_LIMIT":witnesses?"EXHAUSTIVE":"EMPTY")
     <<"\",\"keys\":"<<witnesses<<",\"nodes\":"<<nodes<<",\"keywords_started\":"<<keywords_started
     <<",\"keywords_finished\":"<<keywords_finished<<",\"seconds\":"
     <<chrono::duration<double>(Clock::now()-began).count()<<"}"<<endl;
}
