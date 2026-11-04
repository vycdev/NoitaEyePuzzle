// Independent A4 natural-crib puzzle consumer: physical-card coordinates,
// prefix injection followed by forced-event propagation and head-label MRV.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
constexpr int NN=100,BB=12;
struct Body {int t=0;array<uint8_t,NN>d{},inv{};};
struct State {array<Body,BB>body;array<int,NN>q,owner;};
struct Answer {int x,k;vector<int>q;vector<vector<int>>text;};
int N,A,B,X,K,maxw,allcompletions;
double cap;
vector<pair<int,int>> words;
vector<vector<int>> cipher,crib;
int pull[NN][NN],rankread[NN];
vector<int> H,Hinv;
vector<Answer> answers;
uint64_t nodes=0,prefixreject=0,keywordstried=0;
bool timed=false,limited=false;
chrono::steady_clock::time_point start;
double elapsed(){return chrono::duration<double>(chrono::steady_clock::now()-start).count();}
bool stopped(){if((nodes%1024==0)&&elapsed()>=cap)timed=true;return timed||limited;}

void actions(int x,int k){
  vector<int> bank,other;array<int,NN>ix{};
  for(int p=0;p<N;p++)if(p%2==0&&p<2*A)bank.push_back(p);else other.push_back(p);
  H.assign(N,-1);Hinv.assign(N,-1);
  for(int a=0;a<A;a++){
    int c=(A==27?3*a:N*a/A),r=2*((a+k)%A);H[c]=r;Hinv[r]=c;
  }
  vector<int> cs,ps;
  for(int p=0;p<N;p++){if(H[p]<0)cs.push_back(p);if(Hinv[p]<0)ps.push_back(p);}
  for(size_t i=0;i<cs.size();i++){H[cs[i]]=ps[i];Hinv[ps[i]]=cs[i];}
  fill(rankread,rankread+N,-1);
  for(int a=0;a<A;a++){
    int b=(a+k)%A;rankread[2*b]=a;
    array<int,NN> T; iota(T.begin(),T.begin()+N,0);
    if(b){
      for(size_t j=0;j<bank.size();j++)T[bank[j]]=bank[(j+b+x)%bank.size()];
      for(size_t j=0;j<other.size();j++)T[other[j]]=other[(j+3*b+x)%other.size()];
    }
    for(int p=0;p<N;p++)pull[a][p]=T[(p+1)%N];
  }
}
void advance(Body& st,int a){
  array<uint8_t,NN> next;
  for(int p=0;p<N;p++){next[p]=st.d[pull[a][p]];st.inv[next[p]]=p;}
  st.d=next;++st.t;
}
bool bind(State& s,int label,int origin){
  if(s.q[label]>=0)return s.q[label]==origin;
  if(s.owner[origin]>=0)return false;
  s.q[label]=origin;s.owner[origin]=label;return true;
}
void emit(State& s,int x,int k){
  Answer answer;answer.x=x;answer.k=k;answer.q.resize(N);answer.text.resize(B);
  for(int label=0;label<N;label++)answer.q[label]=Hinv[s.q[label]];
  vector<int> actual(N);
  for(int label=0;label<N;label++)actual[s.q[label]]=label;
  for(int b=0;b<B;b++){
    vector<int>d=actual,nd(N);
    for(int l:cipher[b]){
      int a=-1;
      for(int j=0;j<A;j++)if(d[2*((j+k)%A)]==l)a=j;
      if(a<0)return;answer.text[b].push_back(a);
      for(int p=0;p<N;p++)nd[p]=d[pull[a][p]];d.swap(nd);
    }
  }
  answers.push_back(answer);
  if((int)answers.size()>=maxw)limited=true;
}
void finish(State& s,int x,int k,int label=0){
  while(label<N&&s.q[label]>=0)++label;
  if(label==N){emit(s,x,k);return;}
  // Ascending chart sites produce the same canonical unused completion.
  for(int chart=0;chart<N;chart++){
    int origin=H[chart];if(s.owner[origin]>=0)continue;
    bind(s,label,origin);finish(s,x,k,label+1);s.q[label]=-1;s.owner[origin]=-1;
    if(!allcompletions||stopped())break;
  }
}
void search(State s,int x,int k){
  ++nodes;if(stopped())return;
  // Repeatedly consume every event whose naming is already determined.
  bool change=true;
  while(change){
    change=false;
    for(int b=0;b<B;b++){
      Body& st=s.body[b];
      while(st.t<(int)cipher[b].size()){
        int label=cipher[b][st.t];if(s.q[label]<0)break;
        int a=rankread[st.inv[s.q[label]]];
        if(a<0 || (st.t<(int)crib[b].size()&&a!=crib[b][st.t]))return;
        advance(st,a);change=true;
      }
    }
  }
  int bestlabel=-1;vector<int>best;
  for(int b=0;b<B;b++){
    Body& st=s.body[b];if(st.t==(int)cipher[b].size())continue;
    int label=cipher[b][st.t];vector<int>choices;
    for(int a=0;a<A;a++){
      if(st.t<(int)crib[b].size()&&a!=crib[b][st.t])continue;
      int origin=st.d[2*((a+k)%A)];if(s.owner[origin]>=0)continue;
      bool ok=true;
      for(int c=0;c<B;c++){
        Body& ot=s.body[c];
        if(ot.t==(int)cipher[c].size()||cipher[c][ot.t]!=label)continue;
        int ca=rankread[ot.inv[origin]];
        if(ca<0 || (ot.t<(int)crib[c].size()&&ca!=crib[c][ot.t])){ok=false;break;}
      }
      if(ok)choices.push_back(origin);
    }
    if(choices.empty())return;
    if(bestlabel<0||choices.size()<best.size()||(choices.size()==best.size()&&label<bestlabel)){
      bestlabel=label;best=choices;
    }
  }
  if(bestlabel<0){finish(s,x,k);return;}
  sort(best.begin(),best.end(),[](int u,int v){return Hinv[u]<Hinv[v];});
  for(int p:best){State next=s;bind(next,bestlabel,p);search(next,x,k);if(stopped())return;}
}

int main(){
  ios::sync_with_stdio(false);cin.tie(nullptr);
  int W;
  while(cin>>N>>A>>B>>W>>cap>>maxw>>allcompletions){
    words.clear();cipher.assign(B,{});crib.assign(B,{});answers.clear();
    for(int i=0;i<W;i++){int x,k;cin>>x>>k;words.emplace_back(x,k);}
    for(int b=0;b<B;b++){
      int n,p;cin>>n>>p;cipher[b].resize(n);crib[b].resize(p);
      for(int&v:cipher[b])cin>>v;for(int&v:crib[b])cin>>v;
    }
    start=chrono::steady_clock::now();nodes=prefixreject=keywordstried=0;timed=limited=false;
    for(auto [x,k]:words){
      if(elapsed()>=cap){timed=true;break;}++keywordstried;actions(x,k);
      State state;state.q.fill(-1);state.owner.fill(-1);bool ok=true;
      for(int b=0;b<B;b++){
        auto& st=state.body[b];iota(st.d.begin(),st.d.begin()+N,0);iota(st.inv.begin(),st.inv.begin()+N,0);
        for(int a:crib[b]){
          int label=cipher[b][st.t],origin=st.d[2*((a+k)%A)];
          if(!bind(state,label,origin)){ok=false;break;}advance(st,a);
        }
        if(!ok)break;
      }
      if(ok)search(state,x,k);else ++prefixreject;
      if(timed||limited)break;
    }
    cout<<"{\"status\":\""<<(timed?"TIME_CAP":limited?"WITNESS_CAP":answers.empty()?"EMPTY":"EXHAUSTIVE")
      <<"\",\"seconds\":"<<elapsed()<<",\"nodes\":"<<nodes<<",\"prefix_rejected\":"<<prefixreject
      <<",\"keywords\":"<<keywordstried<<",\"witnesses\":[";
    for(size_t i=0;i<answers.size();i++){
      if(i)cout<<',';auto& a=answers[i];cout<<"{\"word\":["<<a.x<<','<<a.k<<"],\"q\":[";
      for(int p=0;p<N;p++){if(p)cout<<',';cout<<a.q[p];}cout<<"],\"text\":[";
      for(int b=0;b<B;b++){if(b)cout<<',';cout<<'[';for(size_t t=0;t<a.text[b].size();t++){if(t)cout<<',';cout<<a.text[b][t];}cout<<']';}
      cout<<"]}";
    }
    cout<<"]}\n"<<flush;
  }
}
