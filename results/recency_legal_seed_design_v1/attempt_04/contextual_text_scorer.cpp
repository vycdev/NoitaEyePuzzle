#include <algorithm>
#include <cmath>
#include <iomanip>
#include <iostream>
#include <limits>
#include <map>
#include <set>
#include <string>
#include <unordered_map>
#include <vector>
using Map=std::vector<int>;
struct Node{std::vector<int> next;double end=-std::numeric_limits<double>::infinity();};
static double la(double a,double b){if(!std::isfinite(a))return b;if(!std::isfinite(b))return a;double m=std::max(a,b);return m+std::log1p(std::exp(std::min(a,b)-m));}
struct WB{
 int A;std::vector<double> base;std::unordered_map<std::uint64_t,std::vector<int>> followers;
 std::unordered_map<std::uint64_t,std::vector<double>> cache;
 explicit WB(int a):A(a),base(a){}
 std::uint64_t code(const std::vector<int>&h)const{std::uint64_t x=0;for(int c:h)x=x*(A+1)+(c+1);return x;}
 std::vector<double> dist(const std::vector<int>&h0){std::vector<int>h=h0;if(h.size()>5)h.erase(h.begin(),h.end()-5);auto k=code(h);auto it=cache.find(k);if(it!=cache.end())return it->second;
  std::vector<double> p(A);if(h.empty()){p=base;}else{std::vector<int>s(h.begin()+1,h.end());auto low=dist(s);auto f=followers.find(k);if(f==followers.end()){p=low;}else{int n=0,t=0;for(int x:f->second)if(x>0){n+=x;++t;}if(n==0)p=low;else for(int c=0;c<A;++c)p[c]=(f->second[c]+t*low[c])/(n+t);}}
  cache.emplace(k,p);return p;}
};
struct Model{int A;WB wb;std::vector<Node> trie;std::vector<std::vector<int>> bodies;std::vector<int> pool;
 Model(int a):A(a),wb(a),trie(1){trie[0].next.assign(A,-1);}
 void addword(const std::vector<int>&w,double lp){int x=0;for(int c:w){if(trie[x].next[c]<0){int child=trie.size();trie[x].next[c]=child;Node n;n.next.assign(A,-1);trie.push_back(std::move(n));}x=trie[x].next[c];}trie[x].end=la(trie[x].end,lp);}
 double textscore(const std::vector<int>&s){int n=s.size();std::vector<double>d(n+1,-std::numeric_limits<double>::infinity());d[0]=0;const double half=std::log(0.5);for(int i=0;i<n;++i){if(!std::isfinite(d[i]))continue;std::vector<int>h(s.begin()+std::max(0,i-5),s.begin()+i);auto p=wb.dist(h);d[i+1]=la(d[i+1],d[i]+half+std::log(p[s[i]]));int x=0;for(int j=i;j<n;++j){x=trie[x].next[s[j]];if(x<0)break;if(std::isfinite(trie[x].end))d[j+1]=la(d[j+1],d[i]+half+trie[x].end);}}return d[n];}
 bool legal(const Map&m)const{for(auto&b:bodies){std::vector<int>last(A,-1);for(int q:b){int x=m[q];if(last[x]==q)return false;last[x]=q;}}return true;}
 double channel(const Map&m)const{std::vector<int>sz(A);for(int x:m)++sz[x];double v=0;for(auto&b:bodies){std::vector<int>last(A,-1);for(int q:b){int x=m[q];int den=sz[x]-(last[x]>=0?1:0);if(den<=0||last[x]==q)return -std::numeric_limits<double>::infinity();v-=std::log(den);last[x]=q;}}return v;}
 double text(const Map&m){double v=0;for(auto&b:bodies){std::vector<int>s;s.reserve(b.size());for(int q:b)s.push_back(m[q]);v+=textscore(s);}return v;}
 double objective(const Map&m){return text(m)+channel(m);}
};
int main(int argc,char**argv){
 std::ios::sync_with_stdio(false);std::cin.tie(nullptr);bool server=argc>1&&std::string(argv[1])=="--server";int A,R;if(!(std::cin>>A>>R))return 2;Model model(A);
 for(int i=0;i<R;++i){int n;std::cin>>n;std::vector<int>g(n);for(int&x:g)std::cin>>x;int count;std::cin>>count;if(n==1)model.wb.base[g[0]]=count;else{std::vector<int>ctx(g.begin(),g.end()-1);auto k=model.wb.code(ctx);if(!model.wb.followers.count(k))model.wb.followers[k].assign(A,0);model.wb.followers[k][g.back()]+=count;}}
 double uni=0;for(double x:model.wb.base)uni+=x;for(double&x:model.wb.base)x=(x+0.5)/(uni+0.5*A);
 int W;if(!(std::cin>>W))return 3;for(int i=0;i<W;++i){int n;std::cin>>n;std::vector<int>w(n);for(int&x:w)std::cin>>x;double q;std::cin>>q;model.addword(w,std::log(q));}
 int B;if(!(std::cin>>B))return 4;for(int i=0;i<B;++i){int n;std::cin>>n;std::vector<int>b(n);for(int&x:b)std::cin>>x;model.bodies.push_back(std::move(b));}
 std::cout<<std::setprecision(17);if(server){while(true){Map m(83);bool ok=true;for(int&y:m)if(!(std::cin>>y)){ok=false;break;}if(!ok)break;model.wb.cache.clear();std::cout<<"{\"body_log_masses\":[";for(size_t b=0;b<model.bodies.size();++b){if(b)std::cout<<",";std::vector<int>text;for(int q:model.bodies[b])text.push_back(m[q]);std::cout<<model.textscore(text);}std::cout<<"],\"raw_log_mass\":"<<model.text(m)<<"}\n"<<std::flush;}return 0;}
 int N;if(!(std::cin>>N))return 5;std::vector<Map>maps(N);for(auto&x:maps){x.resize(83);for(int&y:x)std::cin>>y;}
 std::cout<<"{\"status\":\"COMPLETE\",\"scores\":[";
 for(int i=0;i<N;++i){if(i)std::cout<<",";auto&m=maps[i];model.wb.cache.clear();std::cout<<"{\"map\":[";for(int j=0;j<83;++j){if(j)std::cout<<",";std::cout<<m[j];}std::cout<<"],\"body_log_masses\":[";for(size_t b=0;b<model.bodies.size();++b){if(b)std::cout<<",";std::vector<int>text;for(int q:model.bodies[b])text.push_back(m[q]);std::cout<<model.textscore(text);}std::cout<<"],\"raw_log_mass\":"<<model.text(m)<<"}";}
 std::cout<<"]}\n";return 0;
}
