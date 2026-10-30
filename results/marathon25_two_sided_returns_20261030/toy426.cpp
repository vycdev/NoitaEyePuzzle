#include "geometry426.hpp"
#include <cstdint>
#include <iostream>
uint64_t state=426010000;
uint64_t next64(){uint64_t z=(state+=0x9e3779b97f4a7c15ULL);z=(z^(z>>30))*0xbf58476d1ce4e5b9ULL;z=(z^(z>>27))*0x94d049bb133111ebULL;return z^(z>>31);}
int below(int n){return int(next64()%uint64_t(n));}
void printp(P p){std::cout<<"[";for(int i=0;i<int(p.size());i++)std::cout<<(i?",":"")<<p[i];std::cout<<"]";}
int main(int argc,char**argv){std::vector<std::string> fs={"DS","FL","IC","GS","ZW","OR","AP","NT","DB","SA"};
 if(argc>1&&std::string(argv[1])=="fixture"){std::cout<<"[";int count=0;for(auto f:fs)for(int n:{7,8,9,83})for(int ah:{0,1})for(int bh:{0,1})for(int a=0;a<(n==83?30:3);a++){if(count++)std::cout<<",";std::cout<<"{\"f\":\""<<f<<"\",\"n\":"<<n<<",\"a\":"<<a<<",\"ah\":"<<ah<<",\"bh\":"<<bh<<",\"g\":";printp(generator(f,n,a,ah));std::cout<<",\"Q\":";printp(scaffold(n,bh));std::cout<<"}";}std::cout<<"]\n";return 0;}
 int draws=argc>1?std::stoi(argv[1]):100000;std::cout<<"{\"seed\":426010000,\"draws_per_N_per_factor_cell\":"<<draws<<",\"cells\":{";int count=0;
 for(int arm=0;arm<int(fs.size());arm++)for(int ah:{0,1})for(int bh:{0,1}){auto f=fs[arm];if(count++)std::cout<<",";std::cout<<"\""<<f<<ah<<bh<<"\":[";
  for(int n=7;n<=9;n++){if(n>7)std::cout<<",";state=426010000+arm*10000+ah*1000+bh*100+n;P Q=scaffold(n,bh),read={0,2,4};std::vector<P>u(3),inv(3);bool legal=true;
   for(int a=0;a<3;a++){P t=permutation(f,n,a,ah,a);u[a]=t;for(int i=0;i<n;i++)u[a][i]=Q[t[i]];inv[a]=inverse(u[a]);for(int s:read)if(u[a][s]==read[a])legal=false;
    int cycles=0;std::vector<bool>seen(n);for(int i=0;i<n;i++)if(!seen[i]){cycles++;for(int j=i;!seen[j];j=t[j])seen[j]=true;}if((n-cycles)>8||((n-cycles)&1))return 9;}
   uint64_t early=0,total=0,support=0,checks=0,any=0,bad=0;int accepted=legal?draws:0;
   for(int z=0;z<accepted;z++){std::vector<P>d(3,ids(n)),pos(3,ids(n));std::vector<int>last(3,-1);std::vector<P>maps(3,P(n));uint32_t vis[3]={0,0,0};bool returned[3]={false,false,false};
    auto tick=[&](int b,int a){int c=d[b][read[a]],other=-1;for(int x=0;x<n;x++)if(pos[b][x]==read[a])other=x;if(c!=other||c==last[b])exit(7);P dd=d[b],pp=pos[b];for(int j=0;j<n;j++){d[b][j]=dd[u[a][j]];pos[b][j]=inv[a][pp[j]];}for(int j=0;j<n;j++)if(pos[b][d[b][j]]!=j)exit(8);last[b]=c;checks++;return c;};
    for(int a=0;a<3;a++)tick(a,a);
    for(int j=0;j<n;j++){maps[0][d[0][j]]=d[1][j];maps[1][d[0][j]]=d[2][j];maps[2][d[1][j]]=d[2][j];}
    for(int k=0;k<8;k++){int a=below(3),c[3];for(int b=0;b<3;b++){c[b]=tick(b,a);vis[b]|=1u<<c[b];}if(maps[0][c[0]]!=c[1]||maps[1][c[0]]!=c[2]||maps[2][c[1]]!=c[2])bad++;
     int pair=0;for(int b=0;b<3;b++)for(int e=b+1;e<3;e++){if(c[b]==c[e]){total++;if(k<2)early++;returned[pair]=true;}pair++;}}
    support+=std::min({__builtin_popcount(vis[0]),__builtin_popcount(vis[1]),__builtin_popcount(vis[2])});for(bool t:returned)any+=t;
   }
   std::cout<<"{\"N\":"<<n<<",\"A\":3,\"draws\":"<<draws<<",\"legal\":"<<accepted<<",\"fork_pairs\":"<<3*accepted<<",\"early\":"<<early<<",\"total\":"<<total<<",\"pairs_with_rejoin\":"<<any<<",\"support_sum\":"<<support<<",\"physical_ticks\":"<<checks<<",\"covariance_failures\":"<<bad<<"}";
  }std::cout<<"]";
 }std::cout<<"}}\n";
}
