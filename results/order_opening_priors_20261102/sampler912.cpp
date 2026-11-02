// Step912 normalized order-aware writers. Serial, ensemble RNG only.
#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <iomanip>
#include <random>
#include <string>
#include <unordered_map>
#include <vector>
using Key=std::array<int,8>;
static const int lengths[9]={98,102,117,101,136,123,118,119,113};
static const int orders[3][9]={{0,1,2,3,4,5,6,7,8},{0,2,4,6,8,1,3,5,7},{1,3,5,7,0,2,4,6,8}};
struct Hash{size_t operator()(Key const &k) const{size_t h=12345;for(int v:k)h=(h^v)*1099511628211ULL;return h;}};
static double u(std::mt19937_64&r){return (r()>>11)*0x1.0p-53;}
static int ri(std::mt19937_64&r,int n){return std::uniform_int_distribution<int>(0,n-1)(r);}
static int geom(std::mt19937_64&r){return int(std::log1p(-u(r))/std::log(12./13.));}
struct Node{int mask,depth=0;std::vector<Node> child;};
static Node batch(const std::vector<int>&o,int law,std::mt19937_64&r){
 Node t{0};for(int b:o)t.mask|=1<<b;int n=o.size();if(n==1)return t;
 std::vector<int> ends;
 if(n<=3){for(int i=1;i<n;i++)ends.push_back(i);}
 else if(law==4){
  int b=1+ri(r,3);bool grouped=b==1||ri(r,2)==0;
  if(grouped)ends.push_back(b);else for(int i=1;i<=b;i++)ends.push_back(i);
 }else{
  int k=2+ri(r,2);int a=1+ri(r,n-1);ends.push_back(a);
  if(k==3){int b=1+ri(r,n-2);if(b>=a)b++;ends.push_back(b);std::sort(ends.begin(),ends.end());}
 }
 ends.push_back(n);int begin=0;
 for(int end:ends){t.child.push_back(batch(std::vector<int>(o.begin()+begin,o.begin()+end),law,r));begin=end;}
 return t;
}
static int height(const Node&t){if(t.child.empty())return -1;int h=-1;for(auto &c:t.child)h=std::max(h,height(c));return h+1;}
static void depths(Node&t,int parent,std::mt19937_64&r){
 if(t.child.empty())return;int cap=10000;for(int b=0;b<9;b++)if(t.mask&(1<<b))cap=std::min(cap,lengths[b]-2-height(t));
 t.depth=std::min(cap,parent+1+geom(r));for(auto &c:t.child)depths(c,t.depth,r);
}
static void keys(const Node&t,Key&key,int&j){if(t.child.empty())return;key[j++]=t.mask;for(auto &c:t.child)keys(c,key,j);}
static Key draw(int law,int alpha,int oc,std::mt19937_64&r){
 std::vector<int>o(orders[oc],orders[oc]+9);Key key{};int count=0;
 if(law==0){
  struct Edge{int a,b,d;};std::array<Edge,8>e;
  for(int j=1;j<9;j++){
   double total=0;for(int i=0;i<j;i++)total+=std::pow(double(j-i),-alpha);
   double target=u(r)*total,acc=0;int i=0;
   for(;i<j-1;i++){acc+=std::pow(double(j-i),-alpha);if(target<acc)break;}
   int a=o[i],b=o[j];e[j-1]={a,b,std::min(geom(r),std::min(lengths[a],lengths[b])-2)};
  }
  std::sort(e.begin(),e.end(),[](Edge a,Edge b){return a.d>b.d;});int comp[9];for(int i=0;i<9;i++)comp[i]=1<<i;
  for(int j=0;j<8;){int end=j+1;while(end<8&&e[end].d==e[j].d)end++;
   for(int k=j;k<end;k++){int a=comp[e[k].a],b=comp[e[k].b],c=a|b;for(int i=0;i<9;i++)if(comp[i]==a||comp[i]==b)comp[i]=c;}
   for(int k=j;k<end;k++){int c=comp[e[k].a];bool seen=false;for(int i=0;i<count;i++)seen|=key[i]==c;if(!seen)key[count++]=c;}
   j=end;
  }
 }else{
  if(law==2){for(int i=0;i<8;i+=2)if(ri(r,2))std::swap(o[i],o[i+1]);}
  if(law==3||law==4){
   std::vector<int>out;bool seen[5]={};for(int b:o){int group=b/2;if(seen[group])continue;seen[group]=true;
    if(group==4)out.push_back(8);else{int a=2*group,c=a+1;if(ri(r,2))std::swap(a,c);out.push_back(a);out.push_back(c);}}
   o=out;
  }
  Node t=batch(o,law,r);depths(t,-1,r);keys(t,key,count);
 }
 std::sort(key.begin(),key.end());return key;
}
static void list(std::ostream&f,const Key&key){f<<'[';for(int j=0;j<8;j++){if(j)f<<',';f<<key[j];}f<<']';}
// Exact marginal of any fixed topology under a specified recursive-copy order.
extern "C" double copy_probability912(const int*kk,const int*order,int alpha){
 std::vector<int>mask;for(int i=0;i<8;i++)if(kk[i])mask.push_back(kk[i]);
 std::sort(mask.begin(),mask.end(),[](int a,int b){int aa=__builtin_popcount(a),bb=__builtin_popcount(b);return aa==bb?a<b:aa<bb;});
 int N=mask.size();std::vector<std::vector<int>>kids(N);
 for(int c=0;c<N-1;c++){int parent=-1;for(int n=c+1;n<N;n++)if((mask[n]&mask[c])==mask[c]){parent=n;break;}if(parent<0)return -1;kids[parent].push_back(c);}
 long double w[8][135],f[8][135]={},suf[8][136]={};for(int n=0;n<N;n++)std::fill(w[n],w[n]+135,1.L);
 int prior=1<<order[0];long double q=12.L/13,p=1.L/13;
 for(int j=1;j<9;j++){
  int b=order[j],n=0;while(n<N&&!((mask[n]&(1<<b))&&(mask[n]&prior)))n++;if(n==N)return -1;
  long double den=0;for(int i=0;i<j;i++)den+=std::pow((long double)(j-i),-alpha);
  long double power=1;
  for(int d=0;d<135;d++){
   long double mass=0;for(int i=0;i<j;i++){int a=order[i];if(!(mask[n]&(1<<a)))continue;int cap=std::min(lengths[a],lengths[b])-2;
    if(d<=cap)mass+=std::pow((long double)(j-i),-alpha)*power*(d==cap?1:p);}
   w[n][d]*=mass/den;power*=q;
  }prior|=1<<b;
 }
 for(int n=0;n<N;n++)for(int d=134;d>=0;d--){long double v=w[n][d];for(int c:kids[n])v*=suf[c][d+1];f[n][d]=v;suf[n][d]=suf[n][d+1]+v;}
 return (double)suf[N-1][0];
}
int main(int argc,char**argv){
 if(argc!=8){std::cerr<<"law alpha order seed rankN testN prefix\n";return 2;}
 int law=std::stoi(argv[1]),alpha=std::stoi(argv[2]),oc=std::stoi(argv[3]);uint64_t seed=std::stoull(argv[4]),rankN=std::stoull(argv[5]),testN=std::stoull(argv[6]);std::string prefix=argv[7];
 auto start=std::chrono::steady_clock::now();std::mt19937_64 rank(seed),test(seed^0xd37e420a912c9b57ULL);std::unordered_map<Key,uint64_t,Hash>hist;
 for(uint64_t i=0;i<rankN;i++)hist[draw(law,alpha,oc,rank)]++;
 std::vector<std::pair<Key,uint64_t>>top(hist.begin(),hist.end());std::sort(top.begin(),top.end(),[](auto&a,auto&b){return a.second==b.second?a.first<b.first:a.second>b.second;});if(top.size()>50)top.resize(50);
 hist.clear();hist.rehash(0);std::unordered_map<Key,int,Hash>lookup;for(int i=0;i<(int)top.size();i++)lookup[top[i].first]=i;std::vector<uint64_t>counts(top.size()+1);
 for(uint64_t i=0;i<testN;i++){auto key=draw(law,alpha,oc,test);auto it=lookup.find(key);counts[it==lookup.end()?top.size():it->second]++;}
 std::ofstream f(prefix+".json");f<<std::setprecision(17)<<"{\"law\":"<<law<<",\"alpha\":"<<alpha<<",\"order\":"<<oc<<",\"seed\":"<<seed<<",\"rank_n\":"<<rankN<<",\"test_n\":"<<testN<<",\"top\":[";
 for(int i=0;i<(int)top.size();i++){if(i)f<<',';f<<"{\"key\":";list(f,top[i].first);f<<",\"rank_count\":"<<top[i].second<<",\"count\":"<<counts[i]<<'}';}
 f<<"],\"residual_count\":"<<counts.back()<<",\"seconds\":"<<std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count()<<"}\n";
}
