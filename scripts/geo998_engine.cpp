// Crib-free exact whole-key legality census for Noita puzzle card orders.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
using Clock=chrono::steady_clock;
using Perm=array<uint8_t,83>;
int mod(int x,int n){x%=n;return x<0?x+n:x;}
int main(){
 int family,A,B,O,W;double cap;cin>>family>>A>>B>>O>>W>>cap;
 if(A<1||A>30||B<1||B>9||O<1||W<1)return 2;
 vector<int>oid(O);vector<Perm>qs(O);vector<array<int,4>>words(W);
 for(int o=0;o<O;o++){cin>>oid[o];int x;for(auto&v:qs[o]){cin>>x;v=x;}}
 for(auto&w:words)for(auto&v:w)cin>>v;
 vector<vector<int>>ct(B);int total=0;for(auto&c:ct){int n;cin>>n;total+=n;c.resize(n);for(auto&y:c)cin>>y;}
 vector<int>rs(A);for(int a=0;a<A;a++)rs[a]=A==27?3*a:83*a/A;
 int letter[83];fill(letter,letter+83,-1);for(int a=0;a<A;a++)letter[rs[a]]=a;
 vector<vector<Perm>> moves;vector<Perm>cl(A*A);
 auto make=[&](int a,const array<int,4>&w){
  Perm ans{};int old[83];iota(old,old+83,0);
  if(family==4){
   int T[83];iota(T,T+83,0);for(int g=0;g<2;g++){
    vector<int>s;for(int p=0;p<83;p++)if((letter[p]>=0)==(g==0))s.push_back(p);
    int n=s.size();vector<int>route(n);iota(route.begin(),route.end(),0);int v=w[a%4];
    sort(route.begin(),route.end(),[&](int x,int y){return pair<int,int>((x+a+3*v)%5,(x+2*v+a/3)%n)<pair<int,int>((y+a+3*v)%5,(y+2*v+a/3)%n);});
    for(int i=0;i<n;i++)T[s[route[i]]]=s[route[(i+1+a%3)%n]];
   }for(int p=0;p<83;p++)old[p]=T[(p+1)%83];
  }else{
   int u=w[0],v=w[1];vector<int>readers(A),order;
   if(family==2||family==3){
    if(family==2){order.push_back(u);if(v!=u)order.push_back(v);}
    for(int b=0;b<A;b++)if(find(order.begin(),order.end(),b)==order.end())order.push_back(b);
    for(int b=0;b<A;b++)readers[b]=1+int(find(order.begin(),order.end(),b)-order.begin());
    for(int p=0;p<83;p++)old[p]=(p+readers[a])%83;
   }else{
    for(int b=0;b<A;b++)readers[b]=2*((b+v)%A);
    int b=(a+v)%A;
    if(b==0)for(int p=0;p<83;p++)old[p]=(p+1)%83;
    else if(family==1){int sign=b%2?-1:1;int shift=sign==1?2*((b+u)%15)+1:53+2*((b+u)%15);for(int p=0;p<83;p++)old[p]=mod(sign*p+shift,83);}
    else{
     int P[83];iota(P,P+83,0);
     for(int g=0;g<2;g++){
      vector<int>s;for(int p=0;p<83;p++)if((p<2*A&&p%2==0)==(g==0))s.push_back(p);
      int z=mod((g==0?b:3*b)+u,s.size());for(int i=0;i<int(s.size());i++)P[s[i]]=s[(i+z)%s.size()];
     }for(int p=0;p<83;p++)old[p]=P[(p+1)%83];
    }
   }
   int H[83],inv[83];fill(H,H+83,-1);for(int b=0;b<A;b++)H[rs[b]]=readers[b];int next=0;
   for(int p=0;p<83;p++)if(H[p]<0){while(find(readers.begin(),readers.end(),next)!=readers.end())next++;H[p]=next++;}
   for(int p=0;p<83;p++)inv[H[p]]=p;
   int conj[83];for(int p=0;p<83;p++)conj[p]=inv[old[H[p]]];copy(conj,conj+83,old);
  }
  for(int dest=0;dest<83;dest++)ans[old[dest]]=dest;
  return ans;
 };
 if(family==4){for(int a=0;a<A;a++)for(int v=0;v<A;v++){array<int,4>w{v,v,v,v};cl[a*A+v]=make(a,w);}}
 else{moves.resize(W,vector<Perm>(A));for(int wi=0;wi<W;wi++)for(int a=0;a<A;a++)moves[wi][a]=make(a,words[wi]);}
 auto start=Clock::now();uint64_t keys=0,hits=0,updates=0;vector<uint64_t>hist(total+1);int maximum=0;bool stopped=false;
 for(int o=0;o<O&&!stopped;o++)for(int wi=0;wi<W;wi++){
  if((keys&4095)==0&&chrono::duration<double>(Clock::now()-start).count()>=cap){stopped=true;break;}
  keys++;int depth=0;bool legal=true;vector<vector<int>>text;
  // No crib, source windows, source words or language model enter this search.
  for(const auto&c:ct){Perm positions=qs[o];vector<int>body;body.reserve(c.size());
   for(int y:c){int a=letter[positions[y]];if(a<0){legal=false;break;}depth++;body.push_back(a);
    const Perm&move=family==4?cl[a*A+words[wi][a%4]]:moves[wi][a];
    for(auto&p:positions)p=move[p];updates++;
   }if(!legal)break;text.push_back(move(body));
  }
  hist[depth]++;maximum=max(maximum,depth);
  if(legal){hits++;cout<<"{\"type\":\"witness\",\"order\":"<<oid[o]<<",\"w\":[";for(int k=0;k<4;k++)cout<<(k?",":"")<<words[wi][k];cout<<"],\"text\":[";
   for(int b=0;b<B;b++){cout<<(b?",":"")<<"[";for(int t=0;t<int(text[b].size());t++)cout<<(t?",":"")<<text[b][t];cout<<"]";}cout<<"]}\n";
  }
 }
 double sec=chrono::duration<double>(Clock::now()-start).count();
 cout<<"{\"type\":\"summary\",\"status\":\""<<(stopped?"UNKNOWN":hits?"EXHAUSTIVE":"EMPTY")<<"\",\"keys\":"<<keys<<",\"domain\":"<<uint64_t(O)*W<<",\"hits\":"<<hits<<",\"seconds\":"<<sec<<",\"max_legal_depth\":"<<maximum<<",\"updates\":"<<updates<<",\"depth_histogram\":{";
 bool first=true;for(int d=0;d<=total;d++)if(hist[d]){cout<<(first?"":",")<<"\""<<d<<"\":"<<hist[d];first=false;}cout<<"}}\n";
}
