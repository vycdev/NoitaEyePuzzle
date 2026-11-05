// Exact ciphertext-only deleted-symbol puzzle solver; one serial worker.
#include <algorithm>
#include <array>
#include <chrono>
#include <iostream>
#include <numeric>
#include <vector>
#include <string>
#include <unordered_map>
#include <limits>
using Bits=unsigned __int128;
int mod(int x,int n){x%=n;return x<0?x+n:x;}
int cnt(Bits b){return __builtin_popcountll((unsigned long long)b)+__builtin_popcountll((unsigned long long)(b>>64));}
int first(Bits b){return (unsigned long long)b?__builtin_ctzll((unsigned long long)b):64+__builtin_ctzll((unsigned long long)(b>>64));}
struct Edge{int p,y,h;};
struct Solution{int u,v,q;std::vector<int>x;};
struct Variant{std::string first;Solution key;unsigned long long count;};
struct Class{std::string core;std::vector<Variant> variants;unsigned long long count=0;};
int main(int argc,char**argv){
 if(argc<6)return 2;int M=atoi(argv[1]),N=atoi(argv[2]),A=atoi(argv[3]);double cap=atof(argv[4]);int limit=atoi(argv[5]);int lo=argc>6?atoi(argv[6]):0,hi=argc>7?atoi(argv[7]):-1;
 int B;std::cin>>B;std::vector<std::vector<int>>ct(B);for(auto&r:ct){int n;std::cin>>n;r.resize(n);for(int&x:r)std::cin>>x;}
 int K=M==1?N:N-1;if(hi<0)hi=K*K;Bits ALL=(Bits(1)<<N)-1;
 std::vector<int>w(N-1),iw(N-1);std::iota(w.begin(),w.end(),0);std::stable_sort(w.begin(),w.end(),[](int a,int b){return a%3<b%3;});for(int i=0;i<N-1;i++)iw[w[i]]=i;
 auto source=[&](int h,int p,int y){if(p==y)return -1;if(M==1){int z=mod(y-h,N),hole=mod(p-h,N);return z-(z>hole);}int rank=y-(y>p);if(M==2){int cut=N/2;if(rank>=cut)rank=N-2-(rank-cut);}if(M==3)rank=iw[rank];return mod(rank-h,N-1);};
 std::vector<std::vector<Bits>>rel(K,std::vector<Bits>(N));std::vector<Bits>un(K);
 for(int h=0;h<K;h++)for(int p=0;p<N;p++)for(int y=0;y<N;y++){int a=source(h,p,y);if(a>=0&&a<A){rel[h][p]|=Bits(1)<<y;un[h]|=Bits(1)<<y;}}
 auto start=std::chrono::steady_clock::now();bool timeout=false,overflow=false;unsigned long long visits=0,unary_pass=0,nodes=0,leaves=0;std::vector<Class>sol;std::unordered_map<std::string,size_t> index;unsigned long long assignments=0;bool count_overflow=false;
 std::vector<int>seen(N);for(auto&r:ct)for(int y:r)seen[y]=1;
 auto expired=[&](){if(std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count()>cap){timeout=true;return true;}return false;};
 for(int clock=lo;clock<hi;clock++){
  if(expired()||overflow)break;visits++;int u=clock/K,v=clock%K,period=M==2?11:M==3?3:7;
  std::vector<Bits>d(N+1,ALL);bool ok=true;std::vector<Edge>edges;
  for(auto&r:ct){int p=N;for(int t=0;t<(int)r.size();t++){int y=r[t],h=mod(u*t+v*(t/period),K);d[y]&=un[h];if(!d[y]){ok=false;break;}edges.push_back({p,y,h});p=y;}if(!ok)break;}
  if(!ok)continue;unary_pass++;
  auto propagate=[&](std::vector<Bits>&ds){bool changed=true;while(changed){changed=false;Bits singles=0;
    for(int i=0;i<N;i++)if(seen[i]&&cnt(ds[i])==1){if(singles&ds[i])return false;singles|=ds[i];}
    for(int i=0;i<N;i++)if(seen[i]&&cnt(ds[i])>1){Bits nd=ds[i]&~singles;if(!nd)return false;if(nd!=ds[i]){ds[i]=nd;changed=true;}}
    for(auto&e:edges){Bits ps=ds[e.p],ys=ds[e.y],np=0,ny=0;while(ps){int p=first(ps);ps&=ps-1;Bits q=rel[e.h][p]&ys;if(q){np|=Bits(1)<<p;ny|=q;}}if(!np||!ny)return false;if(np!=ds[e.p]){ds[e.p]=np;changed=true;}if(ny!=ds[e.y]){ds[e.y]=ny;changed=true;}}
   }
   // Exact Hall feasibility by an augmenting-path maximum matching.
   std::vector<int>match(N,-1);auto aug=[&](auto&&self,int i,Bits&used)->bool{Bits b=ds[i]&~used;while(b){int j=first(b);b&=b-1;if(used&(Bits(1)<<j))continue;used|=Bits(1)<<j;if(match[j]<0||self(self,match[j],used)){match[j]=i;return true;}}return false;};
   std::vector<int>order;for(int i=0;i<N;i++)if(seen[i])order.push_back(i);std::stable_sort(order.begin(),order.end(),[&](int a,int b){return cnt(ds[a])<cnt(ds[b]);});for(int i:order){Bits used=0;if(!aug(aug,i,used))return false;}return true;};
  auto dfs=[&](auto&&self,std::vector<Bits> ds)->void{
   nodes++;if((nodes&255)==0&&expired())return;if(timeout||overflow||!propagate(ds))return;int choice=-1,best=N+1;
   // q is enumerated only after all emitted ranks, and is outside all-different.
   for(int i=0;i<N;i++)if(seen[i]&&cnt(ds[i])>1&&cnt(ds[i])<best){choice=i;best=cnt(ds[i]);}
   if(choice<0){std::vector<int>x(N,-1);Bits used=0;for(int i=0;i<N;i++)if(seen[i]){x[i]=first(ds[i]);used|=ds[i];}for(int i=0;i<N;i++)if(!seen[i]){int j=first(ALL&~used);x[i]=j;used|=Bits(1)<<j;}
    assignments++;std::string core;for(auto&r:ct){for(int t=0;t<(int)r.size();t++){int h=mod(u*t+v*(t/period),K);core+=t?char(97+source(h,x[r[t-1]],x[r[t]])):'@';}}
    auto it=index.find(core);size_t ci;if(it==index.end()){if((int)sol.size()>=limit){overflow=true;return;}ci=sol.size();index.emplace(core,ci);sol.push_back({core,{ },0});}else ci=it->second;
    Bits qs=ds[N];while(qs){int q=first(qs);qs&=qs-1;leaves++;std::string front;for(auto&r:ct)if(!r.empty())front+=char(97+source(0,q,x[r[0]]));
     auto& cl=sol[ci];if(cl.count==std::numeric_limits<unsigned long long>::max()){count_overflow=true;overflow=true;return;}cl.count++;
     auto vi=std::find_if(cl.variants.begin(),cl.variants.end(),[&](const Variant& z){return z.first==front;});if(vi==cl.variants.end())cl.variants.push_back({front,{u,v,q,x},1});else vi->count++;
    }return;}
   Bits b=ds[choice];while(b&&!timeout&&!overflow){int j=first(b);b&=b-1;auto nd=ds;nd[choice]=Bits(1)<<j;self(self,std::move(nd));}
  };dfs(dfs,d);
 }
 auto printkey=[&](const Solution&s){std::cout<<"{\"key\":["<<s.u<<","<<s.v<<","<<s.q<<"],\"inverse\":[";for(int j=0;j<N;j++){if(j)std::cout<<",";std::cout<<s.x[j];}std::cout<<"]}";};
 std::cout<<"{\"status\":\""<<(timeout?"TIMEOUT":overflow?"CLASS_CAP":"COMPLETE")<<"\",\"clock_interval\":["<<lo<<","<<hi<<"],\"clock_visits\":"<<visits<<",\"unary_pass\":"<<unary_pass<<",\"nodes\":"<<nodes<<",\"leaves\":"<<leaves<<",\"assignments\":"<<assignments<<",\"count_overflow\":"<<(count_overflow?"true":"false")<<",\"seconds\":"<<std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count()<<",\"classes\":[";
 for(size_t i=0;i<sol.size();i++){auto&s=sol[i];if(i)std::cout<<",";std::cout<<"{\"core\":\""<<s.core<<"\",\"class_size\":"<<s.count<<",\"canonical\":";printkey(s.variants[0].key);std::cout<<",\"variants\":[";
 for(size_t j=0;j<s.variants.size();j++){auto&v=s.variants[j];if(j)std::cout<<",";std::cout<<"{\"first\":\""<<v.first<<"\",\"key_count\":"<<v.count<<",\"representative\":";printkey(v.key);std::cout<<"}";}std::cout<<"]}";}std::cout<<"]}\n";
}
