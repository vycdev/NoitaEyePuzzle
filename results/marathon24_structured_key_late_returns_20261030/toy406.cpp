// Serial N7-N9/A3 quenched-key Monte Carlo. No files or target constants read.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <string>
#include <vector>
using P=std::array<int,9>;
uint64_t state=406010000;
uint64_t next64(){uint64_t z=(state+=0x9e3779b97f4a7c15ULL);z=(z^(z>>30))*0xbf58476d1ce4e5b9ULL;z=(z^(z>>27))*0x94d049bb133111ebULL;return z^(z>>31);}
int below(int n){return int(next64()%uint64_t(n));}
P ident(int n){P p{};std::iota(p.begin(),p.begin()+n,0);return p;}
void rot(P& p,std::vector<int> sites,int e){int m=sites.size();e=(e%m+m)%m;for(int i=0;i<m;i++)p[sites[i]]=sites[(i+e)%m];}
int main(int argc,char**argv){const int draws=argc>1?std::stoi(argv[1]):100000;
 const std::vector<std::string> names={"AP10","SA10","PC9","IR9","OR10","ER82","DB8","RF10","CG10","WT10","ID83","NT9","K0"};
 std::cout<<"{\"description\":\"100000 independent quenched-key/iid-common-suffix draws per family and N7,N8,N9, A3; scaled parity-preserving generators padded to exactly eight swaps, raw legality counted before conditioning; inverse-site and pull-deck agree on every accepted tick. The small apertures and polynomial modulus are scaled; no N83 transfer theorem is asserted.\",\"seed\":406010000,\"cells\":{";
 for(int arm=0;arm<int(names.size());arm++){
  if(arm)std::cout<<",";std::cout<<"\""<<names[arm]<<"\":[";
  for(int n=7;n<=9;n++){
   if(n>7)std::cout<<",";state=406010000+uint64_t(arm)*10000000+uint64_t(n)*100000;
   uint64_t legal=0,early=0,total=0,support=0,support7=0,noearly=0,late=0,checks=0,words=0;
   for(int z=0;z<draws;z++){
    P Q=ident(n),R=ident(n);for(int i=0;i<n;i++)Q[i]=(i+1)%n;
    std::array<int,3> read={0,2,4};int m=2*((n-1)/2),h=m/2,coeff0=below(3),coeff1=below(3),coeff2=1+below(2),mask=1+below(3),codeu=1+below(2),codev=below(3);
    if(arm==3||arm==10){int u=1+below(h-1),v=below(h);while(std::gcd(u,h)!=1)u=1+below(h-1);for(int a=0;a<3;a++)read[a]=2*((u*a+v)%h);}
    if(arm==5){int nn=n%2?n-1:n;for(int i=0;i<n;i++)Q[i]=i==nn?i:(i+1)%nn;}
    if(arm==12){for(int i=n-1;i>0;i--)std::swap(Q[i],Q[below(i+1)]);}
    std::array<P,3> U,inv;
    bool good=true;
    for(int a=0;a<3;a++){
     P t=ident(n);int e=a;
     if(arm==0||arm==1||arm==8){std::vector<int>s;for(int j=0;j<m;j++)s.push_back(j);rot(t,s,2*(arm==8?(codeu*a+codev)%3:e));}
     if(arm==2||arm==3||arm==5){rot(t,{0,2,4},(coeff0+coeff1*a+coeff2*a*a)%3);}
     if(arm==11)rot(t,{0,2,4},a);
     if(arm==4){std::vector<int>x,y;for(int j=0;j<h;j++){x.push_back(2*j);y.push_back(2*j+1);}rot(t,x,e);rot(t,y,-e);}
     if(arm==6&&(a<2?a:below(2))){std::swap(t[0],t[2]);std::swap(t[1],t[3]);}
     if(arm==7){e=a<2?a:below(2);for(int j=0;j<6;j++)t[j]=(2*e-j+6)%6;}
     if(arm==9){int b=__builtin_parity(unsigned(a&mask));rot(t,{0,1,2,3,4,5},2*b);}
     if(arm==12)for(int j=0;j<8;j++){int x=below(n),y=below(n-1);if(y>=x)y++;std::swap(t[x],t[y]);}
     int cycles=0;std::array<bool,9>seen{};for(int i=0;i<n;i++)if(!seen[i]){cycles++;for(int j=i;!seen[j];j=t[j])seen[j]=true;}
     if((n-cycles)>8||((n-cycles)&1))return 3;
     for(int i=0;i<n;i++)U[a][i]=Q[t[i]];
     for(int i=0;i<n;i++)inv[a][U[a][i]]=i;
     for(int b=0;b<3;b++)if(U[a][read[b]]==read[a])good=false;
    }
    if(!good)continue;legal++;P d0=ident(n),d1=ident(n),p0=ident(n),p1=ident(n);uint32_t visited=0;int early_here=0,total_here=0;
    auto tick=[&](int a,P&d,P&p){int c=d[read[a]],other=-1;for(int f=0;f<n;f++)if(p[f]==read[a])other=f;if(c!=other)exit(7);P dd=d,pp=p;for(int j=0;j<n;j++){d[j]=dd[U[a][j]];p[j]=inv[a][pp[j]];}for(int j=0;j<n;j++)if(p[d[j]]!=j)exit(8);checks++;return c;};
    tick(0,d0,p0);tick(1,d1,p1);
    for(int k=0;k<8;k++){int a=below(3),x=tick(a,d0,p0),y=tick(a,d1,p1);visited|=1u<<x;if(x==y){total_here++;if(k<2)early_here++;}}
    early+=early_here;total+=total_here;int s=__builtin_popcount(visited);support+=s;support7+=s>=7;noearly+=early_here==0;late+=early_here==0&&total_here>0;words++;
   }
   std::cout<<"{\"N\":"<<n<<",\"A\":3,\"draws\":"<<draws<<",\"legal\":"<<legal<<",\"early\":"<<early<<",\"total\":"<<total<<",\"support_sum\":"<<support<<",\"support_ge7\":"<<support7<<",\"no_early\":"<<noearly<<",\"no_early_with_late\":"<<late<<",\"independent_tick_checks\":"<<checks<<",\"words\":"<<words<<"}";
  }std::cout<<"]";
 }std::cout<<"}}\n";
}
