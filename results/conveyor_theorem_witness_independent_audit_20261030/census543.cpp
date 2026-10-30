#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <map>
#include <numeric>
#include <set>
#include <string>
#include <vector>
using namespace std;
using P=vector<int>;
P inv(const P&p){P q(p.size());for(int i=0;i<(int)p.size();i++)q[p[i]]=i;return q;}
P compose(const P&a,const P&b){P c(a.size());for(int i=0;i<(int)a.size();i++)c[i]=a[b[i]];return c;}
bool legal(const P&p){return p[0]>=2&&p[1]>=2;}
int pattern(const P&a,const P&b){auto ai=inv(a);auto d=compose(ai,b);int x=0,mask=0;for(int t=0;t<8;t++){if(d[x]==x)mask|=1<<t;x=a[x];}return mask;}
int physical(const P&a,const P&b){P d(a.size()),e(a.size());iota(d.begin(),d.end(),0);e=d;d=compose(d,a);e=compose(e,b);int mask=0;for(int t=0;t<8;t++){if(d[0]==e[0])mask|=1<<t;d=compose(d,a);e=compose(e,a);}return mask;}
int main(int argc,char**argv){int n=stoi(argv[1]);int limit=argc>2?stoi(argv[2]):999999;P p(n);iota(p.begin(),p.end(),0);vector<P> perms,group;do{if(legal(p))perms.push_back(p);if(p[0]==0&&p[1]==1)group.push_back(p);}while(next_permutation(p.begin(),p.end()));set<P> visited;array<uint64_t,256> counts{};array<P,256> wa,wb;int reps=0; uint64_t pairs=0;auto start=chrono::steady_clock::now();for(auto&a:perms){if(visited.count(a))continue;set<P> orb;for(auto&g:group)orb.insert(compose(compose(g,a),inv(g)));for(auto&q:orb)visited.insert(q);reps++;for(auto&b:perms){int v=pattern(a,b);if(physical(a,b)!=v){cerr<<"FAILED_CONTROL\n";return 2;} counts[v]+=orb.size()*n*(n-1);pairs++;if(wa[v].empty()){wa[v]=a;wb[v]=b;}}if(reps>=limit)break;}cout<<"N "<<n<<" reps "<<reps<<" pairs "<<pairs<<" covered_u0 "<<visited.size()<<" legal_u "<<perms.size()<<" seconds "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<"\n";for(int i=0;i<256;i++){cout<<i<<" "<<counts[i];if(!wa[i].empty()){cout<<" ";for(int x:wa[i])cout<<x<<",";cout<<" ";for(int x:wb[i])cout<<x<<",";}cout<<"\n";}}
