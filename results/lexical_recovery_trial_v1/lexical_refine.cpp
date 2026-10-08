#include <algorithm>
#include <cmath>
#include <iomanip>
#include <iostream>
#include <limits>
#include <map>
#include <set>
#include <string>
#include <vector>
using Map=std::vector<int>;
struct Node{std::vector<int> next;double end=-std::numeric_limits<double>::infinity();};
static double la(double a,double b){if(!std::isfinite(a))return b;if(!std::isfinite(b))return a;double m=std::max(a,b);return m+std::log1p(std::exp(std::min(a,b)-m));}
struct Model{
 int A;std::vector<Node> trie;std::map<int,double> lm;std::vector<double> z;
 Model(int a):A(a),trie(1){trie[0].next.assign(A,-1);}
 void add(const std::vector<int>& t,double p){int x=0;for(int c:t){if(trie[x].next[c]<0){trie[x].next[c]=trie.size();Node n;n.next.assign(A,-1);trie.push_back(std::move(n));}x=trie[x].next[c];}trie[x].end=p;auto it=lm.find((int)t.size());if(it==lm.end())lm[t.size()]=p;else it->second=la(it->second,p);}
 void normalizers(int n){z.assign(n+1,-std::numeric_limits<double>::infinity());z[0]=0;for(int j=1;j<=n;++j)for(auto [l,p]:lm)if(l<=j)z[j]=la(z[j],z[j-l]+p);}
 double score(const std::vector<int>& s)const{int n=s.size();std::vector<double>d(n+1,-std::numeric_limits<double>::infinity());d[0]=0;for(int i=0;i<n;++i){int x=0;for(int j=i;j<n;++j){x=trie[x].next[s[j]];if(x<0)break;if(std::isfinite(trie[x].end))d[j+1]=la(d[j+1],d[i]+trie[x].end);}}return d[n]-z[n];}
};
struct Case{std::vector<std::vector<int>> bodies;};
struct Scored{Map key;double value;};
int main(){std::ios::sync_with_stdio(false);std::cin.tie(nullptr);int A,T;if(!(std::cin>>A>>T))return 2;Model model(A);for(int k=0;k<T;++k){int n;std::cin>>n;std::vector<int>t(n);for(int&x:t)std::cin>>x;double p;std::cin>>p;model.add(t,p);}int B;std::cin>>B;Case c;int maxlen=0;for(int i=0;i<B;++i){int n;std::cin>>n;maxlen=std::max(maxlen,n);std::vector<int>b(n);for(int&x:b)std::cin>>x;c.bodies.push_back(std::move(b));}model.normalizers(maxlen);int N;std::cin>>N;std::vector<Map> input(N);for(auto&m:input){m.resize(83);for(int&x:m)std::cin>>x;}
 auto legal=[&](const Map&m){for(auto&b:c.bodies){std::vector<int>last(A,-1);for(int q:b){int x=m[q];if(last[x]==q)return false;last[x]=q;}}return true;};
 auto objective=[&](const Map&m){double val=0;std::vector<int> pool(A);for(int x:m)++pool[x];for(auto&b:c.bodies){std::vector<int>s;s.reserve(b.size());std::vector<int>seen(A);std::vector<int>last(A,-1);for(int q:b){int x=m[q];s.push_back(x);int denom=pool[x]-(last[x]>=0?1:0);if(denom<=0)return -std::numeric_limits<double>::infinity();val-=std::log(denom);last[x]=q;++seen[x];}val+=model.score(s);}return val;};
 std::map<Map,double> unique;for(auto&m:input)if(legal(m))unique.emplace(m,objective(m));std::vector<Scored> all;for(auto&[m,v]:unique)all.push_back({m,v});std::sort(all.begin(),all.end(),[](auto&a,auto&b){if(a.value!=b.value)return a.value>b.value;return a.key<b.key;});if(all.size()>4)all.resize(4);
 std::vector<Scored> finals;for(auto seed:all){Map cur=seed.key;double curv=seed.value;int accepted=0;for(int step=0;step<10;++step){Scored best{cur,curv};Map trial=cur;for(int i=0;i<83;++i){int old=trial[i];for(int x=0;x<A;++x)if(x!=old){trial[i]=x;if(legal(trial)){double v=objective(trial);if(v>best.value+1e-12||(std::abs(v-best.value)<=1e-12&&trial<best.key))best={trial,v};}}trial[i]=old;}
   for(int i=0;i<83;++i)for(int j=i+1;j<83;++j)if(trial[i]!=trial[j]){std::swap(trial[i],trial[j]);if(legal(trial)){double v=objective(trial);if(v>best.value+1e-12||(std::abs(v-best.value)<=1e-12&&trial<best.key))best={trial,v};}std::swap(trial[i],trial[j]);}
   if(best.value<=curv+1e-12)break;cur=best.key;curv=best.value;++accepted;}
  finals.push_back({cur,curv});}
 std::sort(finals.begin(),finals.end(),[](auto&a,auto&b){if(a.value!=b.value)return a.value>b.value;return a.key<b.key;});std::set<Map> seen;std::vector<Scored> dedup;for(auto&x:finals)if(seen.insert(x.key).second)dedup.push_back(x);
 std::cout<<std::setprecision(17)<<"{\"status\":\"COMPLETE\",\"legal_input_maps\":"<<unique.size()<<",\"unique_input_maps\":"<<unique.size()<<",\"top4\":[";for(size_t i=0;i<all.size();++i){if(i)std::cout<<",";std::cout<<"{\"score\":"<<all[i].value<<",\"map\":[";for(int j=0;j<83;++j){if(j)std::cout<<",";std::cout<<all[i].key[j];}std::cout<<"]}";}std::cout<<"],\"finalists\":[";for(size_t i=0;i<dedup.size();++i){if(i)std::cout<<",";std::cout<<"{\"score\":"<<dedup[i].value<<",\"map\":[";for(int j=0;j<83;++j){if(j)std::cout<<",";std::cout<<dedup[i].key[j];}std::cout<<"]}";}std::cout<<"]}\n";
}
