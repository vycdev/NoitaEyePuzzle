// Independent physical-deck exhaustive enumerator. No relative-state transition.
#include <algorithm>
#include <array>
#include <cassert>
#include <fstream>
#include <iostream>
#include <numeric>
#include <string>
#include <vector>
using P=std::array<int,9>;
int n;
P identity(){P p{};std::iota(p.begin(),p.end(),0);return p;}
int parity(const std::vector<int>& p){int s=0;for(int i=0;i<(int)p.size();i++)for(int j=i+1;j<(int)p.size();j++)s^=(p[i]>p[j]);return s;}
std::vector<P> choices(const std::string& cls){
  int m=(n-1)/2;std::vector<std::vector<int>> ps;std::vector<int> v(m);std::iota(v.begin(),v.end(),0);
  do{ps.push_back(v);}while(std::next_permutation(v.begin(),v.end()));
  std::vector<P> out;
  for(const auto& a:ps)for(const auto& b:ps){P p=identity();for(int i=0;i<m;i++){p[2*i]=2*a[i];p[2*i+1]=2*b[i]+1;}
    int supp=0;for(int i=0;i<n;i++)supp+=(p[i]!=i);
    if(cls=="support4"&&supp>4)continue;
    if(cls=="TC8"&&(parity(a)^parity(b)))continue;
    out.push_back(p);
  }
  std::sort(out.begin(),out.end());return out;
}
struct Counts{std::array<int,8> occ{},risk{},first{};};
void walk(const P& D,const P& E,const std::array<P,2>& U,int t,bool live,Counts& c){
  if(t==8)return;
  int weight=1<<(7-t);
  for(int a=0;a<2;a++){
    bool hit=D[2*a]==E[2*a];c.occ[t]+=weight*hit;c.risk[t]+=weight*live;c.first[t]+=weight*(live&&hit);
    P dn{},en{};for(int i=0;i<n;i++){dn[i]=D[U[a][i]];en[i]=E[U[a][i]];}
    walk(dn,en,U,t+1,live&&!hit,c);
  }
}
int main(int argc,char**argv){
  assert(argc==2);std::ofstream f(argv[1]);f<<"N,class,i,j,support";for(auto k:{"o","r","f"})for(int t=1;t<=8;t++)f<<","<<k<<t;f<<"\n";
  long long keys=0;
  for(n=7;n<=9;n++)for(auto cls:{std::string("support4"),std::string("TC8")}){
    auto ts=choices(cls);
    for(int i=0;i<(int)ts.size();i++)for(int j=0;j<(int)ts.size();j++){
      std::array<P,2> U;for(int a=0;a<2;a++)for(int x=0;x<n;x++)U[a][x]=((a?ts[j]:ts[i])[x]+1)%n;
      for(int a=0;a<2;a++)for(int b=0;b<2;b++)assert(U[a][2*b]!=2*a);
      P D=U[0],E=U[1];Counts c;walk(D,E,U,0,true,c);int s=0;for(int x=0;x<n;x++)s+=(D[x]!=E[x]);
      f<<n<<","<<cls<<","<<i<<","<<j<<","<<s;
      for(const auto& a:{c.occ,c.risk,c.first})for(int x:a)f<<","<<x;f<<"\n";keys++;
    }
    std::cerr<<"N="<<n<<" class="<<cls<<" actions="<<ts.size()<<" keys="<<ts.size()*ts.size()<<"\n";
  }
  std::cerr<<"Total keys "<<keys<<"\n";
}
