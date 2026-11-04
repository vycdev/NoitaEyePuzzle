// Supplied-key source constructor for a Noita puzzle power test.
// It changes source letters only. It neither recovers keys nor reads Eye data.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <string>
#include <vector>
using namespace std;
using Clock=chrono::steady_clock;
struct State {array<array<uint8_t,83>,2> d;array<array<uint8_t,102>,2> pt{};double score=0;};
struct Edge {int parent;uint8_t a,b;double score;};
int main(int argc,char**argv){
 if(argc!=3)return 2;
 int A,x,k,width;double cap;cin>>A>>x>>k>>width>>cap;
 array<array<int,102>,2> base{};array<bool,98> mask{};
 int e2;cin>>e2;for(int j=0;j<2;j++)for(int t=0;t<102;t++)cin>>base[j][t];for(int t=0;t<98;t++){int z;cin>>z;mask[t]=z;}
 vector<uint8_t> tables;{ifstream f(argv[1],ios::binary);tables=vector<uint8_t>(istreambuf_iterator<char>(f),{});}
 vector<float> lm;{ifstream f(argv[2],ios::binary);float z;while(f.read((char*)&z,4))lm.push_back(z);}
 if(tables.size()!=size_t(A*A*A*83))return 3;
 int act[30][83],rd[30];for(int a=0;a<A;a++){rd[a]=A<=27?3*a:83*a/A;for(int p=0;p<83;p++)act[a][p]=tables[((x*A+k)*A+a)*83+p];}
 size_t powers[6]{1},off[6]{};for(int i=1;i<=5;i++){powers[i]=powers[i-1]*A;off[i]=i==1?0:off[i-1]+powers[i-1];}
 if(lm.size()!=off[5]+powers[5])return 4;
 auto start=Clock::now();uint64_t expansions=0;int completed=24;
 auto expired=[&](){return chrono::duration<double>(Clock::now()-start).count()>=cap;};
 auto advance=[&](State&s,int j,int a,int t){auto d=s.d[j];for(int p=0;p<83;p++)s.d[j][p]=d[act[a][p]];s.pt[j][t]=a;};
 auto lp=[&](const State&s,int j,int a,int t){size_t idx=0;int n=min(5,t+1);for(int i=t-(n-1);i<t;i++)idx=idx*A+s.pt[j][i];idx=idx*A+a;return double(lm[off[n]+idx]);};
 State init;for(auto&d:init.d)iota(d.begin(),d.end(),0);
 for(int t=0;t<24;t++)for(int j=0;j<2;j++){if(base[0][t]!=base[1][t])return 5;advance(init,j,base[j][t],t);}
 vector<State> beam{init};bool capped=false;vector<int> counts;
 for(int t=24;t<98;t++){
  if(expired()){capped=true;break;}
  vector<Edge> edges;edges.reserve(size_t(beam.size())*min(A*A,100));
  for(int i=0;i<(int)beam.size();i++){
   if((i&1023)==0&&expired()){capped=true;break;}
   auto&s=beam[i];bool forced=(t>=31&&t<=64)||(t>=67&&t<=97);int bforced=forced?s.pt[0][t-3]:-1;
   // At t62..64 the right source still refers to the first copied passage;
   // at t67 onward it refers to the second, with the same lag3 equation.
   double leftlp[30],rightlp[30];for(int a=0;a<A;a++){leftlp[a]=lp(s,0,a,t)+1.5*(a==base[0][t]);rightlp[a]=lp(s,1,a,t)+1.5*(a==base[1][t]);}
   int rightIndex[83];fill(rightIndex,rightIndex+83,-1);for(int b=0;b<A;b++)rightIndex[s.d[1][rd[b]]]=b;
   vector<Edge> local;
   for(int a=0;a<A;a++){
    int first=forced?bforced:mask[t]?rightIndex[s.d[0][rd[a]]]:0;
    int last=forced||mask[t]?first+1:A;if(first<0)continue;
    for(int b=first;b<last;b++){
     if(t==24&&(a==b||a==e2||b==e2))continue;
     bool eq=s.d[0][rd[a]]==s.d[1][rd[b]];if(eq!=mask[t])continue;
     double score=s.score+leftlp[a]+rightlp[b];
     local.push_back({i,(uint8_t)a,(uint8_t)b,score});expansions++;
    }
   }
   // Source construction is a bounded heuristic, not an exhaustive source law.
   // At two-free-letter positions retain the best12 local pairs per parent.
   auto localcmp=[](const Edge&a,const Edge&b){if(a.score!=b.score)return a.score>b.score;return a.a!=b.a?a.a<b.a:a.b<b.b;};
   if(!forced&&!mask[t]&&local.size()>12){nth_element(local.begin(),local.begin()+12,local.end(),localcmp);local.resize(12);}
   edges.insert(edges.end(),local.begin(),local.end());
  }
  if(capped)break;
  auto cmp=[](const Edge&a,const Edge&b){if(a.score!=b.score)return a.score>b.score;if(a.parent!=b.parent)return a.parent<b.parent;return a.a!=b.a?a.a<b.a:a.b<b.b;};
  if(edges.size()>size_t(width)){nth_element(edges.begin(),edges.begin()+width,edges.end(),cmp);edges.resize(width);}sort(edges.begin(),edges.end(),cmp);
  vector<State> next;next.reserve(edges.size());for(auto&e:edges){State s=beam[e.parent];advance(s,0,e.a,t);advance(s,1,e.b,t);s.score=e.score;next.push_back(s);}beam=std::move(next);counts.push_back(beam.size());completed=t+1;
  if(beam.empty())break;
 }
 cout<<"{\"status\":\""<<(capped?"UNKNOWN":beam.empty()?"BEAM_EMPTY":"CONSTRUCTED")<<"\",\"width\":"<<width<<",\"completed\":"<<completed<<",\"expansions\":"<<expansions<<",\"seconds\":"<<chrono::duration<double>(Clock::now()-start).count()<<",\"counts\":[";
 for(int i=0;i<(int)counts.size();i++)cout<<(i?",":"")<<counts[i];cout<<"],\"text\":[";
 if(!beam.empty()&&!capped){auto&s=beam[0];for(int j=0;j<2;j++){cout<<(j?",":"")<<'[';for(int t=0;t<98;t++)cout<<(t?",":"")<<int(s.pt[j][t]);cout<<']';}}
 cout<<"]}\n";
}
