// Exact first-return calculation for the puzzle's physical card actions.
#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <string>
#include <vector>
using namespace std;
constexpr int N=83,K=65;
int main(int argc,char**argv){
 if(argc<7)return 2;int A=stoi(argv[1]);string model=argv[2];int count=stoi(argv[6]);
 ifstream tf(argv[3],ios::binary),ff(argv[4]);ofstream out(argv[5],ios::binary);
 vector<uint8_t>dest((istreambuf_iterator<char>(tf)),{}),pull(dest.size());vector<double>f(A);for(auto&x:f)ff>>x;
 int tables=dest.size()/N;
 for(int j=0;j<tables;j++)for(int s=0;s<N;s++)pull[j*N+dest[j*N+s]]=s;
 int roots=model=="CL"?A*A*A*A:A*A;if(count>0)roots=min(roots,count);
 int L[9]={98,102,117,101,136,123,118,119,113},O[9]={24,24,24,5,9,5,20,20,20};double opportunity[136]{};
 for(int g=1;g<136;g++)for(int b=0;b<9;b++)opportunity[g]+=max(0,L[b]-O[b]-g);
 int reader[30];for(int a=0;a<A;a++)reader[a]=A<=27?3*a:N*a/A;
 auto start=chrono::steady_clock::now();
 int first=argc>7?stoi(argv[7]):0;
 for(int id=first;id<first+roots;id++){
  int w[4]{},z=id;for(int j=(model=="CL"?3:1);j>=0;j--){w[j]=z%A;z/=A;}
  const uint8_t*P[30];const uint8_t*D[30];
  for(int a=0;a<A;a++){int index=model=="CL"?a*A+w[a%4]:(w[0]*A+w[1])*A+a;P[a]=&pull[index*N];D[a]=&dest[index*N];}
  double v[N]{},nxt[N],pr[K]{};
  for(int a=0;a<A;a++)v[D[a][reader[a]]]+=f[a];
  for(int g=1;g<136;g++){
   double hit=0;for(int a=0;a<A;a++)hit+=f[a]*v[reader[a]];
   pr[min(64,g-1)]+=max(0.,hit)*opportunity[g];
   if(g==135)break;
   fill(nxt,nxt+N,0.);
   for(int a=0;a<A;a++){
    const uint8_t*p=P[a];double fa=f[a];
    for(int s=0;s<N;s++)nxt[s]+=fa*v[p[s]];
    nxt[D[a][reader[a]]]-=fa*v[reader[a]];
   }
   copy(nxt,nxt+N,v);
  }
  double total=accumulate(pr,pr+K,0.);double logs[K];for(int g=0;g<K;g++)logs[g]=log(max(1e-15,pr[g]/total));
  out.write((char*)logs,sizeof(logs));
  if(id&&id%50000==0)cerr<<model<<" A"<<A<<" "<<id<<" seconds "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"\n";
 }
 cerr<<"COMPLETE "<<roots<<" seconds "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"\n";
}
