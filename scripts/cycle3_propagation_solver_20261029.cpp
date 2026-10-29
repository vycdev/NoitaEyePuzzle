// Chronological exact propagation, no language score and no answer access.
#include <algorithm>
#include <array>
#include <chrono>
#include <fstream>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
constexpr int M=83, L=32;
struct State {
 array<int,M> deck, label, origin;
 array<int,L> read, kind, x,y,z;
};
int N,A,B; double cap; vector<vector<int>> text,ct;
chrono::steady_clock::time_point start;
unsigned long long nodes=0,steps=0,contradictions=0,branches=0;
int max_actions=0,max_events=0,max_labels=0; bool timeout_flag=false,found=false;
State solution;
int elapsed_events(int b,int t){int k=t;for(int j=0;j<b;j++)k+=ct[j].size();return k;}
double seconds(){return chrono::duration<double>(chrono::steady_clock::now()-start).count();}
int act(const State&s,int a,int p){
 if(s.kind[a]==1){if(p==s.x[a])p=s.y[a];else if(p==s.y[a])p=s.z[a];else if(p==s.z[a])p=s.x[a];}
 return (p+1)%N;
}
bool legal(const State&s,int a){
 for(int j=0;j<A;j++)if(s.read[j]>=0 && act(s,a,s.read[j])==s.read[a])return false;
 return true;
}
bool reader_legal(const State&s,int a,int p){
 for(int j=0;j<A;j++)if(j!=a&&s.read[j]>=0){
  if(s.read[j]==p||(s.read[j]+1)%N==p||(p+1)%N==s.read[j])return false;
  if(s.kind[j]>=0&&act(s,j,p)==s.read[j])return false;
 }
 return true;
}
bool bind(State&s,int p,int c){
 if((s.label[p]>=0&&s.label[p]!=c)||(s.origin[c]>=0&&s.origin[c]!=p)){contradictions++;return false;}
 s.label[p]=c;s.origin[c]=p;return true;
}
bool dfs(State s,int b,int t);
bool complete_reads(State s,int a){
 while(a<A&&s.read[a]>=0)a++;
 if(a==A){
  for(int j=0;j<A;j++)if(s.kind[j]<0)s.kind[j]=0;
  vector<int>free;for(int c=0;c<N;c++)if(s.origin[c]<0)free.push_back(c);
  int i=0;for(int p=0;p<N;p++)if(s.label[p]<0){s.label[p]=free[i];s.origin[free[i++]]=p;}
  solution=s;found=true;return true;
 }
 for(int p=0;p<N;p++)if(reader_legal(s,a,p)){
  State q=s;q.read[a]=p;if(q.kind[a]<0)q.kind[a]=0;
  if(legal(q,a)&&complete_reads(q,a+1))return true;
 }
 return false;
}
bool advance(State s,int b,int t,int a){
 steps++;
 array<int,M>d;for(int p=0;p<N;p++)d[p]=s.deck[act(s,a,p)];s.deck=d;
 return dfs(s,b,t+1);
}
bool action(State s,int b,int t,int a){
 if(s.kind[a]>=0)return advance(s,b,t,a);
 s.kind[a]=0;branches++;
 if(legal(s,a)&&advance(s,b,t,a))return true;
 if(timeout_flag)return false;
 s.kind[a]=1;
 for(int x=0;x<N;x++)for(int y=x+1;y<N;y++)for(int z=x+1;z<N;z++)if(y!=z){
  s.x[a]=x;s.y[a]=y;s.z[a]=z;branches++;
  if(legal(s,a)&&advance(s,b,t,a))return true;
  if(timeout_flag)return false;
 }
 s.kind[a]=-1;return false;
}
bool letter(State s,int b,int t,int a){
 if(s.read[a]>=0){if(!bind(s,s.deck[s.read[a]],ct[b][t]))return false;return action(s,b,t,a);}
 // A global ring rotation is removed in R2 by setting the first used reader to 0.
 bool first=all_of(s.read.begin(),s.read.begin()+A,[](int p){return p<0;});
 for(int p=0;p<(first?1:N);p++)if(reader_legal(s,a,p)){
  State q=s;q.read[a]=p;branches++;
  if(bind(q,q.deck[p],ct[b][t])&&action(q,b,t,a))return true;
  if(timeout_flag)return false;
 }
 return false;
}
bool dfs(State s,int b,int t){
 nodes++;
 if((nodes&1023)==0&&seconds()>=cap){timeout_flag=true;return false;}
 if(b==B)return complete_reads(s,0);
 if(t==(int)ct[b].size()){
  iota(s.deck.begin(),s.deck.begin()+N,0);return dfs(s,b+1,0);
 }
 max_events=max(max_events,elapsed_events(b,t));
 max_actions=max(max_actions,(int)count_if(s.kind.begin(),s.kind.begin()+A,[](int k){return k>=0;}));
 max_labels=max(max_labels,(int)count_if(s.label.begin(),s.label.begin()+N,[](int k){return k>=0;}));
 if(text[b][t]>=0)return letter(s,b,t,text[b][t]);
 int card_origin=s.origin[ct[b][t]];
 for(int a=0;a<A;a++){
  if(s.read[a]>=0&&card_origin>=0&&s.deck[s.read[a]]!=card_origin)continue;
  if(letter(s,b,t,a))return true;
  if(timeout_flag)return false;
 }
 return false;
}
template<class T>void array_json(ostream&o,const T&a,int n){o<<'[';for(int i=0;i<n;i++){if(i)o<<',';o<<a[i];}o<<']';}
int main(int argc,char**argv){
 if(argc!=4)return 2;ifstream f(argv[1]);f>>N>>A>>B>>cap;
 if(N>M||A>L)return 3;State s;iota(s.deck.begin(),s.deck.begin()+N,0);s.label.fill(-1);s.origin.fill(-1);s.read.fill(-1);s.kind.fill(-1);s.x.fill(0);s.y.fill(0);s.z.fill(0);
 for(int a=0;a<A;a++)f>>s.read[a];
 for(int a=0;a<A;a++)f>>s.kind[a]>>s.x[a]>>s.y[a]>>s.z[a];
 for(int b=0;b<B;b++){int n;f>>n;vector<int>p(n),c(n);for(int&i:p)f>>i;for(int&i:c)f>>i;text.push_back(p);ct.push_back(c);}
 if(!f)return 4;start=chrono::steady_clock::now();
 for(int a=0;a<A;a++)if(s.read[a]>=0&&s.kind[a]>=0&&!legal(s,a))return 5;
 dfs(s,0,0);double took=seconds();ofstream o(argv[2]);
 o<<"{\"status\":\""<<(found?"SAT":timeout_flag?"UNKNOWN":"UNSAT")<<"\",\"seconds\":"<<took<<",\"nodes\":"<<nodes<<",\"steps\":"<<steps<<",\"branches\":"<<branches<<",\"contradictions\":"<<contradictions<<",\"max_assigned_actions\":"<<max_actions<<",\"max_events\":"<<max_events<<",\"max_bound_deck_entries\":"<<max_labels<<",\"propagation_steps_per_second\":"<<steps/max(took,1e-9);
 if(found){o<<",\"key\":{\"deck\":";array_json(o,solution.label,N);o<<",\"read\":";array_json(o,solution.read,A);o<<",\"kind\":";array_json(o,solution.kind,A);o<<",\"triples\":[";for(int a=0;a<A;a++){if(a)o<<',';o<<'['<<solution.x[a]<<','<<solution.y[a]<<','<<solution.z[a]<<']';}o<<"]}";}
 o<<"}\n";cout<<(found?"SAT":timeout_flag?"UNKNOWN":"UNSAT")<<" "<<took<<"s "<<nodes<<" nodes\n";
}
