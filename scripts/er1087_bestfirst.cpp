// Step1087 register chart adapter of certified1080 best-first selection.
// The factor, dynamic-programming and upward-rounding bounds are unchanged.
#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <limits>
#include <numeric>
#include <queue>
#include <string>
#include <unordered_map>
#include <vector>
using Bits=unsigned __int128;
int mod(int x,int n){x%=n;return x<0?x+n:x;}
int cnt(Bits b){return __builtin_popcountll((unsigned long long)b)+__builtin_popcountll((unsigned long long)(b>>64));}
int first(Bits b){return (unsigned long long)b?__builtin_ctzll((unsigned long long)b):64+__builtin_ctzll((unsigned long long)(b>>64));}
double upadd(double a,double b){return std::nextafter(a+b,std::numeric_limits<double>::infinity());}
struct Edge{int p,y,h,want;};
struct FactorKey{std::array<unsigned,5> masks{};int n=0;bool operator==(const FactorKey&o)const{return n==o.n&&masks==o.masks;}};
struct FactorHash{size_t operator()(const FactorKey&k)const{size_t h=k.n;for(auto v:k.masks)h=(h^v)*1099511628211ULL;return h;}};
struct Node{int clock;std::vector<Bits>d;std::vector<int>trace;double ub;unsigned long long id;};
struct WorseNode{bool operator()(const Node&a,const Node&b)const{return a.ub==b.ub?a.id>b.id:a.ub<b.ub;}};
struct Candidate{std::string core,text;std::vector<int>key,x,trace;double score;};
bool better(const Candidate&a,const Candidate&b){if(a.score!=b.score)return a.score>b.score;if(a.text!=b.text)return a.text<b.text;return a.trace<b.trace;}
int main(int argc,char**argv){
 if(argc<9)return 2;int M=atoi(argv[1]),N=atoi(argv[2]),A=atoi(argv[3]),ORDER=atoi(argv[7]),TOP=atoi(argv[5]);double cap=atof(argv[4]);bool tight=atoi(argv[8]);bool full_control=argc>9&&std::string(argv[9])=="full";
 auto start=std::chrono::steady_clock::now();bool timeout=false;auto expired=[&](){if(std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count()>=cap){timeout=true;return true;}return false;};
 int B;std::cin>>B;std::vector<std::vector<int>>ct(B);for(auto&r:ct){int n;std::cin>>n;r.resize(n);for(int&x:r)std::cin>>x;}
 std::vector<int>source_order(A);for(int&x:source_order)std::cin>>x;if(!std::cin)return 3;
 int fixed=0;std::cin>>fixed;std::vector<int>given;size_t symbols=0;for(auto&r:ct)symbols+=r.size();if(fixed){given.resize(symbols);for(int&v:given)std::cin>>v;if(!std::cin)return 7;}
 std::vector<size_t>powers(ORDER+1,1),offset(ORDER+1);size_t total=0;for(int j=1;j<=ORDER;j++){powers[j]=powers[j-1]*A;offset[j]=total;total+=powers[j];}
 std::vector<double>lp(total);std::ifstream table(argv[6],std::ios::binary);table.read((char*)lp.data(),total*sizeof(double));if(!table)return 4;
 double maxabs=0;for(double z:lp){if(!std::isfinite(z)||z>0)return 5;maxabs=std::max(maxabs,std::abs(z));}
 // A conservative gamma_n summation-error allowance also dominates the1076
 // sequential double sum. Upward additions bound real sums of table doubles.
 const double roundoff=2.0*symbols*symbols*maxabs*std::numeric_limits<double>::epsilon();
 std::vector<std::vector<double>>relaxed(ORDER+1,std::vector<double>(A,-INFINITY));
 for(int n=1;n<=ORDER;n++)for(size_t j=0;j<powers[n];j++)relaxed[n][j%A]=std::max(relaxed[n][j%A],lp[offset[n]+j]);
 int K=1,H=1+2*B,SWITCH;std::cin>>SWITCH;
 std::vector<std::vector<int>> inverse_chart(B,std::vector<int>(N));
 for(int b=0;b<B;b++)for(int s=0;s<N;s++){int y;std::cin>>y;if(y<0||y>=N)return 8;inverse_chart[b][y]=s;}
 Bits ALL=(Bits(1)<<N)-1;
 auto source=[&](int h,int p,int y){
  int before=p,after=y;
  if(h){int b=(h-1)/2;after=inverse_chart[b][y];if(h%2==0)before=inverse_chart[b][p];}
  int a=mod(after-before,N)-1;return a>=0&&a<A?a:-1;
 };
 std::vector<std::vector<Bits>>rel(H,std::vector<Bits>(N));std::vector<Bits>un(H);std::vector<signed char>src(H*N*N,-1);
 for(int h=0;h<H;h++)for(int p=0;p<N;p++)for(int y=0;y<N;y++){int a=source(h,p,y);if(a>=0&&a<A){rel[h][p]|=Bits(1)<<y;un[h]|=Bits(1)<<y;src[(h*N+p)*N+y]=source_order[a];}}
 std::vector<Bits>bychar,unchar;if(fixed){bychar.resize(H*N*A);unchar.resize(H*A);for(int h=0;h<H;h++)for(int p=0;p<N;p++)for(int y=0;y<N;y++){int a=src[(h*N+p)*N+y];if(a>=0){bychar[(h*N+p)*A+a]|=Bits(1)<<y;unchar[h*A+a]|=Bits(1)<<y;}}}
 auto allowed=[&](const Edge&e,int p){return e.want<0?rel[e.h][p]:bychar[(e.h*N+p)*A+e.want];};
 std::vector<int>seen(N);for(auto&r:ct)for(int y:r)seen[y]=1;
 std::vector<std::vector<Edge>>edges(K*K);std::vector<std::vector<int>>positions(K*K);
 unsigned long long unary_pass=0,roots=0,nodes=0,leaves=0,assignments=0,seq=0,pruned=0,factors=0,dp_calls=0,dp_fallbacks=0;
 double max_pruned=-INFINITY;
 std::unordered_map<FactorKey,double,FactorHash>factor_cache;
 auto factor=[&](const std::vector<unsigned>&masks,int t,int n){
  FactorKey fk;fk.n=n;unsigned long long combinations=1;for(int j=0;j<n;j++){fk.masks[j]=masks[t-n+1+j];combinations*=__builtin_popcount(fk.masks[j]);}
  auto found=factor_cache.find(fk);if(found!=factor_cache.end())return found->second;
  double val=-INFINITY;
  if(combinations<=4096){auto visit=[&](auto&&self,int j,size_t ix)->void{if(j==n){val=std::max(val,lp[offset[n]+ix]);return;}unsigned b=fk.masks[j];while(b){int x=__builtin_ctz(b);b&=b-1;self(self,j+1,ix*A+x);}};visit(visit,0,0);}
  else{unsigned b=fk.masks[n-1];while(b){int x=__builtin_ctz(b);b&=b-1;val=std::max(val,relaxed[n][x]);}}
  if(factor_cache.size()>250000)factor_cache.clear();factor_cache.emplace(fk,val);return val;
 };
 auto propagate=[&](int clock,std::vector<Bits>&ds){bool changed=true;while(changed){changed=false;Bits singles=0;
  for(int i=0;i<N;i++)if(seen[i]&&cnt(ds[i])==1){if(singles&ds[i])return false;singles|=ds[i];}
  for(int i=0;i<N;i++)if(seen[i]&&cnt(ds[i])>1){Bits nd=ds[i]&~singles;if(!nd)return false;if(nd!=ds[i]){ds[i]=nd;changed=true;}}
  for(auto&e:edges[clock]){Bits ps=ds[e.p],ys=ds[e.y],np=0,ny=0;while(ps){int p=first(ps);ps&=ps-1;Bits q=allowed(e,p)&ys;if(q){np|=Bits(1)<<p;ny|=q;}}if(!np||!ny)return false;if(np!=ds[e.p]){ds[e.p]=np;changed=true;}if(ny!=ds[e.y]){ds[e.y]=ny;changed=true;}}
 }
 std::vector<int>match(N,-1);auto aug=[&](auto&&self,int i,Bits&used)->bool{Bits b=ds[i]&~used;while(b){int j=first(b);b&=b-1;if(used&(Bits(1)<<j))continue;used|=Bits(1)<<j;if(match[j]<0||self(self,match[j],used)){match[j]=i;return true;}}return false;};
 std::vector<int>order;for(int i=0;i<N;i++)if(seen[i])order.push_back(i);std::stable_sort(order.begin(),order.end(),[&](int a,int b){return cnt(ds[a])<cnt(ds[b]);});for(int i:order){Bits used=0;if(!aug(aug,i,used))return false;}return true;};
 auto bound=[&](int clock,const std::vector<Bits>&ds){
  std::vector<unsigned>domain(edges[clock].size());
  for(size_t ei=0;ei<domain.size();ei++){auto&e=edges[clock][ei];Bits ps=ds[e.p];unsigned mask=0;while(ps){int p=first(ps);ps&=ps-1;Bits ys=ds[e.y]&allowed(e,p);while(ys){int y=first(ys);ys&=ys-1;mask|=1U<<src[(e.h*N+p)*N+y];}}domain[ei]=mask;}
  double full=0;size_t off=0;
  for(auto&r:ct){std::vector<unsigned>masks;for(size_t t=0;t<r.size();t++)masks.push_back(domain[positions[clock][off+t]]);
   double cheap=0;for(int t=0;t<(int)masks.size();t++){cheap=upadd(cheap,factor(masks,t,std::min(t+1,ORDER)));factors++;}
   double body=cheap;
   if(tight){dp_calls++;std::unordered_map<size_t,double>dp{{0,0}},next;size_t work=0;bool fallback=false;
    for(int t=0;t<(int)masks.size();t++){next.clear();int n=std::min(t+1,ORDER);for(auto [context,score]:dp){unsigned choices=masks[t];while(choices){int x=__builtin_ctz(choices);choices&=choices-1;size_t ix=context*A+x;double val=upadd(score,lp[offset[n]+ix]);size_t nx=ix%powers[ORDER-1];auto it=next.find(nx);if(it==next.end())next.emplace(nx,val);else it->second=std::max(it->second,val);if(++work>200000){fallback=true;break;}}if(fallback)break;}if(fallback)break;dp.swap(next);}
    if(!fallback){double best=-INFINITY;for(auto [ctx,val]:dp)best=std::max(best,val);body=std::min(body,best);}else dp_fallbacks++;
   }
   full=upadd(full,body);off+=r.size();if(expired())return 0.0;
  }
  // Each body was summed independently; add rounding slack sufficient for the
  // alternative1076 single sequential double sum across all body boundaries.
  return std::nextafter(full+roundoff,std::numeric_limits<double>::infinity());
 };
 std::priority_queue<Node,std::vector<Node>,WorseNode>queue;
 std::vector<Candidate>best,full_classes;
 auto cutoff=[&](){return best.size()>=size_t(TOP)?best.back().score:-INFINITY;};
 auto admit=[&](Candidate c){auto it=std::find_if(best.begin(),best.end(),[&](const Candidate&z){return z.core==c.core;});if(it==best.end())best.push_back(std::move(c));else if(better(c,*it))*it=std::move(c);std::sort(best.begin(),best.end(),better);if(best.size()>size_t(TOP))best.pop_back();};
 for(int clock=0;clock<K*K;clock++){
  if(expired())break;roots++;int u=clock/K,v=clock%K;std::vector<Bits>d(N+1,ALL);bool ok=true;std::unordered_map<long long,int>unique;size_t off=0;
  for(int bi=0;bi<B;bi++){auto&r=ct[bi];int p=N;for(int t=0;t<(int)r.size();t++){int y=r[t],h=t<SWITCH?0:1+2*bi+(t>SWITCH),want=fixed?given[off+t]:-1;d[y]&=fixed?unchar[h*A+want]:un[h];if(!d[y]){ok=false;break;}long long code=((h*(N+1LL)+p)*N+y)*(A+1)+want+1;auto [it,inserted]=unique.emplace(code,edges[clock].size());if(inserted)edges[clock].push_back({p,y,h,want});positions[clock].push_back(it->second);p=y;}if(!ok)break;off+=r.size();}
  if(!ok)continue;unary_pass++;nodes++;if(!propagate(clock,d))continue;double ub=bound(clock,d);if(timeout)break;queue.push({clock,std::move(d),{},ub,seq++});
 }
 bool roots_complete=roots==static_cast<unsigned long long>(K*K)&&!timeout;
 while(roots_complete&&!queue.empty()&&!expired()){
  if(queue.top().ub<cutoff())break;
  Node node=queue.top();queue.pop();int clock=node.clock,choice=-1,minsize=N+1;
  for(int i=0;i<N;i++)if(seen[i]&&cnt(node.d[i])>1&&cnt(node.d[i])<minsize){choice=i;minsize=cnt(node.d[i]);}
  if(choice>=0){Bits b=node.d[choice];while(b&&!expired()){int j=first(b);b&=b-1;auto nd=node.d;nd[choice]=Bits(1)<<j;nodes++;if(!propagate(clock,nd))continue;double ub=bound(clock,nd);if(timeout)break;if(ub<cutoff()){pruned++;max_pruned=std::max(max_pruned,ub);continue;}auto trace=node.trace;trace.push_back(j);queue.push({clock,std::move(nd),std::move(trace),ub,seq++});}continue;}
  assignments++;std::vector<int>x(N,-1);Bits used=0;for(int i=0;i<N;i++)if(seen[i]){x[i]=first(node.d[i]);used|=node.d[i];}for(int i=0;i<N;i++)if(!seen[i]){x[i]=first(ALL&~used);used|=Bits(1)<<x[i];}
  int u=clock/K,v=clock%K;Bits qs=node.d[N];while(qs){int q=first(qs);qs&=qs-1;leaves++;Candidate c;c.x=x;c.key={u,v,q};c.trace={clock};c.trace.insert(c.trace.end(),node.trace.begin(),node.trace.end());c.trace.push_back(q);c.score=0;
   for(int bi=0;bi<B;bi++){auto&r=ct[bi];size_t context=0;int p=q;for(int t=0;t<(int)r.size();t++){int h=t<SWITCH?0:1+2*bi+(t>SWITCH),a=src[(h*N+p)*N+x[r[t]]],n=std::min(t+1,ORDER);if(a<0)return 6;context=(context*A+a)%powers[n];c.score+=lp[offset[n]+context];c.text+=char(97+a);c.core+=t?char(97+a):'@';p=x[r[t]];}}
   if(full_control){auto it=std::find_if(full_classes.begin(),full_classes.end(),[&](const Candidate&z){return z.text==c.text;});if(it==full_classes.end())full_classes.push_back(c);else if(better(c,*it))*it=c;}
   admit(std::move(c));
  }
 }
 bool certified=roots_complete&&!timeout&&(queue.empty()||queue.top().ub<cutoff());
 std::string status=certified?(best.empty()?"EMPTY":"CERTIFIED_TOPK"):"UNRESOLVED";
 std::cout<<std::setprecision(17)<<"{\"status\":\""<<status<<"\",\"tight_bound\":"<<(tight?"true":"false")<<",\"K\":"<<TOP<<",\"roots_complete\":"<<(roots_complete?"true":"false")<<",\"clock_visits\":"<<roots<<",\"unary_pass\":"<<unary_pass<<",\"nodes\":"<<nodes<<",\"leaves\":"<<leaves<<",\"assignments\":"<<assignments<<",\"frontier_nodes\":"<<queue.size()<<",\"score_pruned\":"<<pruned<<",\"factor_terms\":"<<factors<<",\"dp_calls\":"<<dp_calls<<",\"dp_fallbacks\":"<<dp_fallbacks<<",\"frontier_upper\":";
 auto number=[&](double x){if(std::isfinite(x))std::cout<<x;else std::cout<<"null";};number(queue.empty()?-INFINITY:queue.top().ub);std::cout<<",\"max_pruned_upper\":";number(max_pruned);std::cout<<",\"cutoff\":";number(cutoff());std::cout<<",\"seconds\":"<<std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count()<<",\"classes\":[";
 for(size_t i=0;i<best.size();i++){auto&c=best[i];if(i)std::cout<<",";std::cout<<"{\"core\":\""<<c.core<<"\",\"text\":\""<<c.text<<"\",\"log_likelihood\":"<<c.score<<",\"solution\":{\"key\":["<<c.key[0]<<","<<c.key[1]<<","<<c.key[2]<<"],\"inverse\":[";for(int j=0;j<N;j++){if(j)std::cout<<",";std::cout<<c.x[j];}std::cout<<"]},\"traversal_trace\":[";for(size_t j=0;j<c.trace.size();j++){if(j)std::cout<<",";std::cout<<c.trace[j];}std::cout<<"]}";}
 std::cout<<"],\"full_classes\":[";
 for(size_t i=0;i<full_classes.size();i++){auto&c=full_classes[i];if(i)std::cout<<",";std::cout<<"{\"core\":\""<<c.core<<"\",\"text\":\""<<c.text<<"\",\"log_likelihood\":"<<c.score<<",\"solution\":{\"key\":["<<c.key[0]<<","<<c.key[1]<<","<<c.key[2]<<"],\"inverse\":[";for(int j=0;j<N;j++){if(j)std::cout<<",";std::cout<<c.x[j];}std::cout<<"]},\"traversal_trace\":[";for(size_t j=0;j<c.trace.size();j++){if(j)std::cout<<",";std::cout<<c.trace[j];}std::cout<<"]}";}
 std::cout<<"]}\n";
}
