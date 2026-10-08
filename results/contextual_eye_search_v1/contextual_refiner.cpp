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
int main(int argc,char**argv){std::ios::sync_with_stdio(false);std::cin.tie(nullptr);int A,R;if(!(std::cin>>A>>R))return 2;Model m(A);
 for(int i=0;i<R;++i){int n;std::cin>>n;std::vector<int>g(n);for(int&x:g)std::cin>>x;int count;std::cin>>count;if(n==1)m.wb.base[g[0]]=count;else{std::vector<int>ctx(g.begin(),g.end()-1);m.wb.followers[m.wb.code(ctx)].resize(A);m.wb.followers[m.wb.code(ctx)][g.back()]=count;}}
 double uni=0;for(double x:m.wb.base)uni+=x;for(double&x:m.wb.base)x=(x+0.5)/(uni+0.5*A);
 int W;std::cin>>W;for(int i=0;i<W;++i){int n;std::cin>>n;std::vector<int>w(n);for(int&x:w)std::cin>>x;double q;std::cin>>q;m.addword(w,std::log(q));}
 int B;std::cin>>B;for(int i=0;i<B;++i){int n;std::cin>>n;std::vector<int>b(n);for(int&x:b)std::cin>>x;m.bodies.push_back(std::move(b));}
 int N;std::cin>>N;std::vector<Map> maps(N);for(auto&x:maps){x.resize(83);for(int&y:x)std::cin>>y;}
 std::map<Map,double> pool;for(auto&x:maps)if(m.legal(x))pool.emplace(x,m.objective(x));std::vector<std::pair<Map,double>> ranked;for(auto&x:pool)ranked.push_back(x);std::sort(ranked.begin(),ranked.end(),[](auto&a,auto&b){if(a.second!=b.second)return a.second>b.second;return a.first<b.first;});
 std::cout<<std::setprecision(17)<<"{\"status\":\"COMPLETE\",\"legal_unique_input_maps\":"<<pool.size()<<",\"scored\":[";for(size_t i=0;i<ranked.size();++i){if(i)std::cout<<",";std::cout<<"{\"map\":[";for(int j=0;j<83;++j){if(j)std::cout<<",";std::cout<<ranked[i].first[j];}std::cout<<"],\"raw_log_mass\":"<<m.text(ranked[i].first)<<",\"channel_log_probability\":"<<m.channel(ranked[i].first)<<",\"objective\":"<<ranked[i].second<<"}";}std::cout<<"],\"finalists\":[";
 bool do_refine=!(argc>1&&std::string(argv[1])=="--score-only");if(!do_refine){for(size_t i=0;i<ranked.size();++i){if(i)std::cout<<",";std::cout<<"{\"map\":[";for(int j=0;j<83;++j){if(j)std::cout<<",";std::cout<<ranked[i].first[j];}std::cout<<"],\"objective\":"<<ranked[i].second<<"}";}std::cout<<"]}\n";return 0;}
 if(ranked.size()>4)ranked.resize(4);std::vector<std::pair<Map,double>> finals;
 for(auto seed:ranked){Map cur=seed.first;double cv=seed.second;for(int step=0;step<10;++step){auto best=std::make_pair(cur,cv);Map trial=cur;
   for(int i=0;i<83;++i){int old=trial[i];for(int x=0;x<A;++x)if(x!=old){trial[i]=x;if(m.legal(trial)){double s=m.objective(trial);if(s>best.second+1e-12||(std::abs(s-best.second)<=1e-12&&trial<best.first))best={trial,s};}}trial[i]=old;}
   for(int i=0;i<83;++i)for(int j=i+1;j<83;++j)if(trial[i]!=trial[j]){std::swap(trial[i],trial[j]);if(m.legal(trial)){double s=m.objective(trial);if(s>best.second+1e-12||(std::abs(s-best.second)<=1e-12&&trial<best.first))best={trial,s};}std::swap(trial[i],trial[j]);}
   if(best.second<=cv+1e-12)break;cur=best.first;cv=best.second;}finals.push_back({cur,cv});}
 std::sort(finals.begin(),finals.end(),[](auto&a,auto&b){if(a.second!=b.second)return a.second>b.second;return a.first<b.first;});std::set<Map>seen;bool first=true;for(auto&x:finals)if(seen.insert(x.first).second){if(!first)std::cout<<",";first=false;std::cout<<"{\"map\":[";for(int j=0;j<83;++j){if(j)std::cout<<",";std::cout<<x.first[j];}std::cout<<"],\"raw_log_mass\":"<<m.text(x.first)<<",\"channel_log_probability\":"<<m.channel(x.first)<<",\"objective\":"<<x.second<<"}";}std::cout<<"]}\n";
}
