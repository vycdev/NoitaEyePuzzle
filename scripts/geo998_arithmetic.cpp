// Exact GEO-named arithmetic puzzle census. Share suffix work across reset q.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;using Clock=chrono::steady_clock;
int mod(int x){x%=83;return x<0?x+83:x;}
int main(){
 int A,B,O,M,Q,V;double cap;cin>>A>>B>>O>>M>>Q>>V>>cap;vector<int>steps(A),ms(M),qs(Q),bs(V),oid(O);vector<array<int,83>>inverse(O);
 for(auto&x:steps)cin>>x;for(int o=0;o<O;o++){cin>>oid[o];for(auto&x:inverse[o])cin>>x;}for(auto&x:ms)cin>>x;for(auto&x:qs)cin>>x;for(auto&x:bs)cin>>x;
 vector<vector<int>>ct(B);int total=0;for(auto&c:ct){int n;cin>>n;c.resize(n);total+=n;for(auto&y:c)cin>>y;}
 auto start=Clock::now();uint64_t keys=0,hits=0,groups=0;bool stopped=false;vector<uint64_t>hist(total+1);int maximum=0;
 for(int o=0;o<O&&!stopped;o++)for(int m:ms){
  if(stopped)break;int letter[83];fill(letter,letter+83,-1);for(int a=0;a<A;a++)letter[m*steps[a]%83]=a;
  for(int b:bs){
   if((groups&4095)==0&&chrono::duration<double>(Clock::now()-start).count()>=cap){stopped=true;break;}
   groups++;keys+=Q;vector<int>active=qs;vector<vector<int>>text(B);int depth=0;
   for(int bi=0;bi<B&&!active.empty();bi++){
    int first=inverse[o][mod(ct[bi][0]-b)];vector<int>remain;
    for(int q:active)if(letter[mod(first-q)]>=0)remain.push_back(q);else hist[depth]++;
    active=std::move(remain);if(active.empty())break;depth++;text[bi].push_back(-1);int old=first;
    for(int t=1;t<int(ct[bi].size());t++){
     int next=inverse[o][mod(ct[bi][t]-b)];int a=letter[mod(next-old)];
     if(a<0){hist[depth]+=active.size();active.clear();break;}
     text[bi].push_back(a);depth++;old=next;
    }
   }
   maximum=max(maximum,depth);
   for(int q:active){hits++;hist[total]++;cout<<"{\"type\":\"witness\",\"order\":"<<oid[o]<<",\"m\":"<<m<<",\"q\":"<<q<<",\"b\":"<<b<<",\"text\":[";
    for(int bi=0;bi<B;bi++){cout<<(bi?",":"")<<"[";int first=inverse[o][mod(ct[bi][0]-b)];cout<<letter[mod(first-q)];for(int t=1;t<int(text[bi].size());t++)cout<<","<<text[bi][t];cout<<"]";}cout<<"]}\n";
   }
  }
 }
 cout<<"{\"type\":\"summary\",\"status\":\""<<(stopped?"UNKNOWN":hits?"EXHAUSTIVE":"EMPTY")<<"\",\"keys\":"<<keys<<",\"domain\":"<<uint64_t(O)*M*Q*V<<",\"hits\":"<<hits<<",\"seconds\":"<<chrono::duration<double>(Clock::now()-start).count()<<",\"groups\":"<<groups<<",\"max_legal_depth\":"<<maximum<<",\"depth_histogram\":{";
 bool first=true;for(int d=0;d<=total;d++)if(hist[d]){cout<<(first?"":",")<<"\""<<d<<"\":"<<hist[d];first=false;}cout<<"}}\n";
}
