#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <set>
#include <vector>
using namespace std; using P=vector<int>;
P inv(const P&p){P q(p.size());for(int i=0;i<p.size();i++)q[p[i]]=i;return q;}
P mul(const P&a,const P&b){P q(a.size());for(int i=0;i<a.size();i++)q[i]=a[b[i]];return q;}
int main(int argc,char**argv){int n=stoi(argv[1]);P p(n);iota(p.begin(),p.end(),0);vector<P> valid,other,group;do{if(p[0]!=0&&p[1]!=0)valid.push_back(p);if(p[0]!=1&&p[1]!=1)other.push_back(p);if(p[0]==0&&p[1]==1)group.push_back(p);}while(next_permutation(p.begin(),p.end()));set<P> seen;uint64_t counts[256][33][2]{};int reps=0;uint64_t pairs=0;
for(auto&a:valid){if(seen.count(a))continue;set<P> orb;for(auto&g:group)orb.insert(mul(mul(g,a),inv(g)));seen.insert(orb.begin(),orb.end());reps++;int path[32];path[0]=0;for(int i=1;i<32;i++)path[i]=a[path[i-1]];for(auto&b:other){int mask=0,cost=0;for(int i=0;i<32;i++)if(a[path[i]]==b[path[i]]){cost++;if(i<8)mask|=1<<i;}int fixed=0;for(int i=0;i<n;i++)if(a[i]==b[i])fixed|=1<<i;int reach=3;bool early=false,late=false;for(int t=0;t<8;t++){if(reach&fixed){if(t<4)early=true;else late=true;}int next=0;for(int i=0;i<n;i++)if(reach&(1<<i))next|=(1<<a[i])|(1<<b[i]);reach=next;}int graph=!early&&late;counts[mask][cost][graph]+=(uint64_t)orb.size()*n*(n-1);pairs++;}}
cout<<"META "<<n<<" "<<valid.size()<<" "<<seen.size()<<" "<<reps<<" "<<pairs<<"\n";for(int m=0;m<256;m++)for(int c=0;c<=32;c++)for(int g=0;g<2;g++)if(counts[m][c][g])cout<<m<<" "<<c<<" "<<g<<" "<<counts[m][c][g]<<"\n";}
