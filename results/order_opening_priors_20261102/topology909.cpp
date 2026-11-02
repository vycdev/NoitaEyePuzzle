// Exact GL_COPY_mu12 latent construction; IID rejection conditional on component.
// Numerical RNG is an ensemble sampler, never a cipher or a graded key choice.
#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <iomanip>
#include <limits>
#include <random>
#include <string>
#include <vector>
static const int lengths[9]={98,102,117,101,136,123,118,119,113};
struct Tree { int d[9][9]={}; int order[9],parent[8],raw[8]; };
static void build(Tree &t){
 for(int j=1;j<9;j++){
  int b=t.order[j],a=t.order[t.parent[j-1]];
  int d=std::min(t.raw[j-1],std::min(lengths[a],lengths[b])-2);
  for(int k=0;k<j;k++){
   int c=t.order[k];t.d[b][c]=t.d[c][b]=c==a?d:std::min(d,t.d[a][c]);
  }
 }
}
static Tree draw(std::mt19937_64 &rng){
 Tree t;for(int i=0;i<9;i++)t.order[i]=i;
 for(int i=8;i>0;i--){int k=std::uniform_int_distribution<int>(0,i)(rng);std::swap(t.order[i],t.order[k]);}
 for(int j=1;j<9;j++){
  t.parent[j-1]=std::uniform_int_distribution<int>(0,j-1)(rng);
  double u=(rng()>>11)*0x1.0p-53;
  t.raw[j-1]=int(std::log1p(-u)/std::log(12.0/13.0));
 }
 build(t);return t;
}
static int root(const Tree &t){int d=10000;for(int a=0;a<9;a++)for(int b=a+1;b<9;b++)d=std::min(d,t.d[a][b]);return d;}
static int flags(const Tree &t){
 int d=root(t),rep[9],sizes[9]={},ng=0;
 for(int b=0;b<9;b++){
  int gi=0;while(gi<ng && t.d[b][rep[gi]]<=d)gi++;
  if(gi==ng)rep[ng++]=b;sizes[gi]++;
 }
 if(ng!=2 || !((sizes[0]==3 && sizes[1]==6)||(sizes[0]==6 && sizes[1]==3)))return 0;
 int f=1;
 for(int a=0;a<9;a++)for(int b=a+1;b<9;b++){
  bool same=(a<3)==(b<3);if((t.d[a][b]>d)!=same)return f;
 }
 f|=2;
 int da=t.d[0][1],db=t.d[3][5],dc=t.d[4][6],dd=t.d[6][7];
 if(!(da>d && db>d && dc>db && dd>dc))return f;
 for(int a=0;a<9;a++)for(int b=a+1;b<9;b++){
  int want=d;
  if(a<3 && b<3)want=da;
  else if(a>=3){
   want=db;
   if(a!=3 && a!=5 && b!=3 && b!=5){want=dc;if(a>=6 && b>=6)want=dd;}
  }
  if(t.d[a][b]!=want)return f;
 }
 return f|4;
}
extern "C" int replay909(const int *order,const int *parent,const int *raw,int *out){
 Tree t;std::copy(order,order+9,t.order);std::copy(parent,parent+8,t.parent);std::copy(raw,raw+8,t.raw);build(t);
 int k=0;for(int a=0;a<9;a++)for(int b=a+1;b<9;b++)out[k++]=t.d[a][b];return flags(t);
}
static void row(std::ostream &o,const Tree &t,uint64_t draw_index){
 o<<"{\"draw_index\":"<<draw_index<<",\"order\":[";
 for(int i=0;i<9;i++){if(i)o<<',';o<<t.order[i];}o<<"],\"parent_indices\":[";
 for(int i=0;i<8;i++){if(i)o<<',';o<<t.parent[i];}o<<"],\"raw_geom\":[";
 for(int i=0;i<8;i++){if(i)o<<',';o<<t.raw[i];}o<<"],\"tree\":[";
 int k=0;for(int a=0;a<9;a++)for(int b=a+1;b<9;b++){if(k++)o<<',';o<<'['<<a<<','<<b<<','<<t.d[a][b]<<']';}
 o<<"],\"component_flags\":"<<flags(t)<<"}\n";
}
// Conditional full topology without rare-event rejection. Each supplied clade
// must induce a connected subtree of the latent recursive parent tree. When b
// arrives, its parent is therefore in the smallest clade containing b that has
// an earlier member. Every joining edge at a fork has that fork's depth.
// Sum the independent parent choices and capped geometric pmfs into one fork
// weight, then sum increasing fork depths by a five-node dynamic program.
static const int masks[5]={511,7,504,464,448};
static const int kids[5][3]={{1,2,-1},{-1,-1,-1},{3,-1,-1},{4,-1,-1},{-1,-1,-1}};
struct DP {long double f[5][135]={},suffix[5][136]={};};
static long double pmf[135][135];
static void init_pmf(){
 long double q=12.0L/13.0L,p=1.0L/13.0L,pow=1;
 for(int d=0;d<135;d++){
  for(int cap=0;cap<135;cap++)pmf[cap][d]=d>cap?0:(d==cap?pow:p*pow);
  pow*=q;
 }
}
static int join_node(int b,int prior){
 for(int n=4;n>=0;n--)if((masks[n]&(1<<b)) && (masks[n]&prior))return n;
 return -1;
}
static long double partition(const int *order,DP &dp){
 long double w[5][135];for(auto &a:w)std::fill(a,a+135,1.L);
 int prior=1<<order[0];
 for(int j=1;j<9;j++){
  int b=order[j],n=join_node(b,prior),allowed=masks[n]&prior;
  for(int d=0;d<135;d++){
   long double sum=0;
   for(int a=0;a<9;a++)if(allowed&(1<<a))sum+=pmf[std::min(lengths[a],lengths[b])-2][d];
   w[n][d]*=sum/j;
  }
  prior|=1<<b;
 }
 for(int n=4;n>=0;n--){
  dp.suffix[n][135]=0;
  for(int d=134;d>=0;d--){
   long double v=w[n][d];for(int k:kids[n])if(k>=0)v*=dp.suffix[k][d+1];
   dp.f[n][d]=v;dp.suffix[n][d]=dp.suffix[n][d+1]+v;
  }
 }
 return dp.suffix[0][0];
}
extern "C" double partition909(const int *order,double *out){
 init_pmf();DP dp;long double z=partition(order,dp);int k=0;
 for(int n=0;n<5;n++)for(int d=0;d<135;d++)out[k++]=double(dp.f[n][d]);return double(z);
}
static long double uniform(std::mt19937_64 &rng){return (rng()>>11)*0x1.0p-53L;}
static void sample_depths(int n,int parent,const DP &dp,std::mt19937_64 &rng,int *depth){
 long double target=uniform(rng)*dp.suffix[n][parent+1],sum=0;int d=parent+1;
 for(;d<134;d++){sum+=dp.f[n][d];if(target<sum)break;}
 depth[n]=d;for(int k:kids[n])if(k>=0)sample_depths(k,d,dp,rng,depth);
}
static int full_exact(uint64_t count,uint64_t seed,const std::string &prefix){
 init_pmf();std::vector<std::array<int,9>> orders;std::vector<long double> cdf;
 int order[9]={0,1,2,3,4,5,6,7,8};long double total=0;DP dp;
 auto start=std::chrono::steady_clock::now();
 do{
  long double z=partition(order,dp);total+=z;std::array<int,9> a;std::copy(order,order+9,a.begin());orders.push_back(a);cdf.push_back(total);
 }while(std::next_permutation(order,order+9));
 std::cerr<<"enumeration complete orders="<<orders.size()<<" probability="<<std::setprecision(18)<<total/orders.size()<<std::endl;
 std::mt19937_64 rng(seed);std::ofstream data(prefix+".jsonl");
 for(uint64_t i=0;i<count;i++){
  long double target=uniform(rng)*total;size_t idx=std::upper_bound(cdf.begin(),cdf.end(),target)-cdf.begin();if(idx==orders.size())idx--;
  Tree t;std::copy(orders[idx].begin(),orders[idx].end(),t.order);partition(t.order,dp);int depth[5];sample_depths(0,-1,dp,rng,depth);
  int prior=1<<t.order[0];
  for(int j=1;j<9;j++){
   int b=t.order[j],n=join_node(b,prior),d=depth[n],allowed=masks[n]&prior;long double sum=0;
   for(int a=0;a<9;a++)if(allowed&(1<<a))sum+=pmf[std::min(lengths[a],lengths[b])-2][d];
   long double u=uniform(rng)*sum,acc=0;int parent=-1;
   for(int k=0;k<j;k++)if(allowed&(1<<t.order[k])){
    int a=t.order[k];acc+=pmf[std::min(lengths[a],lengths[b])-2][d];parent=k;if(u<acc)break;
   }
   t.parent[j-1]=parent;int cap=std::min(lengths[b],lengths[t.order[parent]])-2;
   t.raw[j-1]=d;
   if(d==cap)t.raw[j-1]+=int(std::log1p(-double(uniform(rng)))/std::log(12.0/13.0));
   prior|=1<<b;
  }
  build(t);if(!(flags(t)&4)){std::cerr<<"conditional construction fault\n";return 4;}row(data,t,i);
 }
 long double probability=total/orders.size();
 // All partition arithmetic is a positive rational circuit (+,*,/) from exact
 // integers; no cancellation, overflow or underflow. <10^10 operations bounds
 // every path including the 9! accumulation. Standard gamma_N error bounds
 // therefore enclose the exact rational answer, even when long double=double.
 long double u=std::numeric_limits<long double>::epsilon()/2;
 long double gamma=1e10L*u/(1-1e10L*u);
 std::ofstream receipt(prefix+"_receipt.json");receipt<<std::setprecision(21);
 receipt<<"{\"mode\":\"full_exact\",\"seed\":"<<seed<<",\"arm\":2,\"draws\":0,\"accepted\":"<<count<<",\"orders_enumerated\":"<<orders.size()<<",\"probability\":"<<probability<<",\"probability_certified_interval\":["<<probability/(1+gamma)<<','<<probability/(1-gamma)<<"],\"positive_circuit_operation_bound\":10000000000,\"unit_roundoff\":"<<u<<",\"relative_gamma_bound\":"<<gamma<<",\"seconds\":"<<std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count()<<"}\n";
 return 0;
}
int main(int argc,char **argv){
 if(argc!=6){std::cerr<<"mode n seed arm output-prefix\n";return 2;}
 std::string mode=argv[1],prefix=argv[5];uint64_t n=std::stoull(argv[2]),seed=std::stoull(argv[3]);int arm=std::stoi(argv[4]);
 if(mode=="full_exact")return full_exact(n,seed,prefix);
 std::mt19937_64 rng(seed);uint64_t matches[3]={},draws=0,accepted=0;std::ofstream data(prefix+".jsonl");
 auto start=std::chrono::steady_clock::now();
 while(mode=="census"?draws<n:accepted<n){
  Tree t=draw(rng);int f=flags(t);for(int k=0;k<3;k++)matches[k]+=(f&(1<<k))!=0;
  if(mode=="census"){if(draws<32)row(data,t,draws);}
  else if(f&(1<<arm)){row(data,t,draws);accepted++;}
  draws++;
  if((draws&((1ULL<<24)-1))==0){
   double seconds=std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count();
   std::cerr<<"draws="<<draws<<" accepted="<<accepted<<" seconds="<<seconds<<std::endl;
   // Own-child bound only; no process discovery or intervention.
   if(seconds>5400){std::cerr<<"5400-second generator cap\n";return 3;}
  }
 }
 double seconds=std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count();
 std::ofstream receipt(prefix+"_receipt.json");
 receipt<<"{\"mode\":\""<<mode<<"\",\"seed\":"<<seed<<",\"arm\":"<<arm<<",\"draws\":"<<draws<<",\"accepted\":"<<accepted<<",\"matches\":["<<matches[0]<<','<<matches[1]<<','<<matches[2]<<"],\"seconds\":"<<seconds<<"}\n";
}
