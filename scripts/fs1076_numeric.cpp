// Exact free-naming enumeration for five additional deleted-symbol puzzle recipes.
#include <algorithm>
#include <chrono>
#include <iostream>
#include <numeric>
#include <string>
#include <unordered_map>
#include <vector>
using Bits=unsigned __int128;
int mod(int x,int n){return(x%n+n)%n;}
int cnt(Bits b){return __builtin_popcountll((unsigned long long)b)+__builtin_popcountll((unsigned long long)(b>>64));}
int first(Bits b){return (unsigned long long)b?__builtin_ctzll((unsigned long long)b):64+__builtin_ctzll((unsigned long long)(b>>64));}
struct Edge{int p,p2,y,t,cp,cn;bool shifted;};
struct Key{int u,v,q;std::vector<int>x;};
struct Variant{std::string front;Key key;unsigned long long count=0;};
struct Class{std::string core;std::vector<Variant> vs;unsigned long long count=0;};
int main(int argc,char**argv){int M=atoi(argv[1]),N=atoi(argv[2]),A=atoi(argv[3]);double cap=atof(argv[4]);int limit=atoi(argv[5]),K=M==0?N:M==1?N-2:N-1,B;std::cin>>B;std::vector<std::vector<int>>ct(B);std::vector<int>seen(N);for(auto&r:ct){int n;std::cin>>n;r.resize(n);for(int&y:r){std::cin>>y;seen[y]=1;}}
 Bits ALL=(Bits(1)<<N)-1;auto less=[](int j){return(Bits(1)<<j)-1;};std::vector<int>odd(N-1),iodd(N-1);std::iota(odd.begin(),odd.end(),0);std::stable_sort(odd.begin(),odd.end(),[](int x,int y){return x%2>y%2;});for(int j=0;j<N-1;j++)iodd[odd[j]]=j;
 std::vector<Bits>base(K);for(int h=0;h<K;h++)for(int a=0;a<A;a++)base[h]|=Bits(1)<<mod(a+h,K);
 auto two=[&](int h,int p,int p2){if(p==p2)return Bits(0);int lo=std::min(p,p2),hi=std::max(p,p2);return ((base[h]&less(lo))|((base[h]<<1)&less(hi)&~less(lo+1))|((base[h]<<2)&~less(hi+1)))&ALL;};
 auto src=[&](int u,int v,int t,int p,int p2,int y,int carry){if(y==p||(M==1&&y==p2))return -1;if(M==0){int o=mod(u*t+v*t/N,N),z=mod(y-o,N),hole=mod(p-o,N);return z-(z>hole);}if(M==4)return mod(mod(y-p,N)-1-u*t-v*carry,N-1);int r=y-(y>p);if(M==1)r-=(y>p2);if(M==2)r=iodd[r];return mod(r-(M==3?u*(t^(t/2))+v*t:u*t+v),K);};
 int given_u=-1,given_v=-1,given_q=-1;std::vector<int>given(N);if(argc>8){given_u=atoi(argv[6]);given_v=atoi(argv[7]);given_q=atoi(argv[8]);for(int&j:given)std::cin>>j;}
 auto start=std::chrono::steady_clock::now();bool timeout=false,overflow=false;unsigned long long nodes=0,leaves=0,visits=0,assignments=0;std::vector<Class>classes;std::unordered_map<std::string,size_t>index;
 auto expired=[&](){if(std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count()>cap)timeout=true;return timeout;};
 for(int clock=0;clock<K*K&&!overflow&&!expired();clock++){int u=clock/K,v=clock%K;if(given_u>=0&&(u!=given_u||v!=given_v))continue;visits++;std::vector<Edge>edges;int nv=N+1;for(auto&r:ct){int p=N,p2=N,cp=nv++;for(int t=0;t<(int)r.size();t++){int cn=nv++;edges.push_back({p,p2,r[t],t,cp,cn,t==0});p2=p;p=r[t];cp=cn;}}
  std::vector<Bits>d(nv,ALL);if(given_u>=0){for(int j=0;j<N;j++)d[j]=Bits(1)<<given[j];d[N]=Bits(1)<<given_q;}if(M==4){for(int j=N+1;j<nv;j++)d[j]=7;for(auto&e:edges)if(e.t==0)d[e.cp]=1;}
  std::vector<std::vector<Bits>>rel(K,std::vector<Bits>(N));std::vector<Bits>un(K);
  if(M!=1&&M!=4){for(int h=0;h<K;h++)for(int p=0;p<N;p++)for(int y=0;y<N;y++){int a;if(y==p)continue;if(M==0){int z=mod(y-h,N),hole=mod(p-h,N);a=z-(z>hole);}else{int r=y-(y>p);if(M==2)r=iodd[r];a=mod(r-h,K);}if(a<A){rel[h][p]|=Bits(1)<<y;un[h]|=Bits(1)<<y;}}}
  if(M==4){for(int h=0;h<K;h++)for(int p=0;p<N;p++)for(int a=0;a<A;a++)rel[h][p]|=Bits(1)<<mod(p+1+mod(a+h,K),N);}
  bool ok=true;for(auto&e:edges)if(M!=4){int h=M==0?mod(u*e.t+v*e.t/N,K):M==3?mod(u*(e.t^(e.t/2))+v*e.t,K):mod(u*e.t+v,K);Bits allowed=M==1?(base[h]|base[h]<<1|base[h]<<2)&ALL:un[h];d[e.y]&=allowed;if(!d[e.y]){ok=false;break;}}if(!ok)continue;
  auto prop=[&](std::vector<Bits>&ds){bool change=true;while(change){if(expired())return false;change=false;Bits singles=0;for(int j=0;j<N;j++)if(seen[j]&&cnt(ds[j])==1){if(singles&ds[j])return false;singles|=ds[j];}for(int j=0;j<N;j++)if(seen[j]&&cnt(ds[j])>1){Bits nd=ds[j]&~singles;if(!nd)return false;if(nd!=ds[j]){ds[j]=nd;change=true;}}
   for(size_t ei=0;ei<edges.size();ei++){if((ei&31)==0&&expired())return false;auto&e=edges[ei];int h=M==0?mod(u*e.t+v*e.t/N,K):M==3?mod(u*(e.t^(e.t/2))+v*e.t,K):mod(u*e.t+v,K);Bits np=0,ny=0,np2=0,ncp=0,ncn=0,ps=ds[e.p];while(ps){int p=first(ps);ps&=ps-1;
    if(M==1){Bits p2s=ds[e.p2];while(p2s){int raw=first(p2s);p2s&=p2s-1;int p2=e.shifted?mod(raw+1,N):raw;if(e.shifted&&raw!=p)continue;Bits ys=two(h,p,p2)&ds[e.y];if(ys){np|=Bits(1)<<p;np2|=Bits(1)<<raw;ny|=ys;}}}
    else if(M==4){Bits cs=ds[e.cp];while(cs){int c=first(cs);cs&=cs-1;Bits ys=rel[mod(u*e.t+v*c,K)][p]&ds[e.y];while(ys){int y=first(ys);ys&=ys-1;int a=src(u,v,e.t,p,0,y,c),nc=((a+c)/13)%3;if(!(ds[e.cn]&(Bits(1)<<nc)))continue;np|=Bits(1)<<p;ny|=Bits(1)<<y;ncp|=Bits(1)<<c;ncn|=Bits(1)<<nc;}}}
    else{Bits ys=rel[h][p]&ds[e.y];if(ys){np|=Bits(1)<<p;ny|=ys;}}
   }if(!np||!ny)return false;auto narrow=[&](int j,Bits b){if(ds[j]!=b){ds[j]=b;change=true;}};narrow(e.p,np);narrow(e.y,ny);if(M==1){if(!np2)return false;narrow(e.p2,np2);}if(M==4){if(!ncp||!ncn)return false;narrow(e.cp,ncp);narrow(e.cn,ncn);}
  }}
  std::vector<int>match(N,-1);auto aug=[&](auto&&self,int i,Bits&used)->bool{Bits bs=ds[i]&~used;while(bs){int j=first(bs);bs&=bs-1;if(used&(Bits(1)<<j))continue;used|=Bits(1)<<j;if(match[j]<0||self(self,match[j],used)){match[j]=i;return true;}}return false;};for(int i=0;i<N;i++)if(seen[i]){Bits used=0;if(!aug(aug,i,used))return false;}return true;};
  auto dfs=[&](auto&&self,std::vector<Bits>ds)->void{nodes++;if(timeout||overflow||!prop(ds))return;int choice=-1,best=N+1;for(int j=0;j<N;j++)if(seen[j]&&cnt(ds[j])>1&&cnt(ds[j])<best){choice=j;best=cnt(ds[j]);}if(choice<0&&cnt(ds[N])>1)choice=N;
   if(choice>=0){Bits bs=ds[choice];while(bs&&!timeout&&!overflow){int j=first(bs);bs&=bs-1;auto nd=ds;nd[choice]=Bits(1)<<j;self(self,std::move(nd));}return;}
   assignments++;int q=first(ds[N]);std::vector<int>x(N,-1);Bits used=0;for(int j=0;j<N;j++)if(seen[j]){x[j]=first(ds[j]);used|=ds[j];}for(int j=0;j<N;j++)if(!seen[j]){x[j]=first(ALL&~used);used|=Bits(1)<<x[j];}std::string core,front;for(auto&r:ct){int p=q,p2=(q+1)%N,c=0,t=0;for(int label:r){int y=x[label],a=src(u,v,t,p,p2,y,c);if(a<0||a>=A)return;core+=t?char(97+a):'@';if(!t)front+=char(97+a);p2=p;p=y;c=((a+c)/13)%3;t++;}}
   leaves++;size_t ci;auto it=index.find(core);if(it==index.end()){if((int)classes.size()>=limit){overflow=true;return;}ci=classes.size();index.emplace(core,ci);classes.push_back({core,{},0});}else ci=it->second;auto&cl=classes[ci];cl.count++;auto vi=std::find_if(cl.vs.begin(),cl.vs.end(),[&](auto&z){return z.front==front;});if(vi==cl.vs.end())cl.vs.push_back({front,{u,v,q,x},1});else vi->count++;
  };dfs(dfs,d);
 }
 auto pk=[&](Key&k){std::cout<<"{\"key\":["<<k.u<<","<<k.v<<","<<k.q<<"],\"inverse\":[";for(int j=0;j<N;j++){if(j)std::cout<<",";std::cout<<k.x[j];}std::cout<<"]}";};
 std::cout<<"{\"status\":\""<<(timeout?"TIMEOUT":overflow?"CLASS_CAP":"COMPLETE")<<"\",\"clock_visits\":"<<visits<<",\"nodes\":"<<nodes<<",\"leaves\":"<<leaves<<",\"assignments\":"<<assignments<<",\"seconds\":"<<std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count()<<",\"classes\":[";for(size_t i=0;i<classes.size();i++){auto&c=classes[i];if(i)std::cout<<",";std::cout<<"{\"core\":\""<<c.core<<"\",\"class_size\":"<<c.count<<",\"canonical\":";pk(c.vs[0].key);std::cout<<",\"variants\":[";for(size_t j=0;j<c.vs.size();j++){auto&v=c.vs[j];if(j)std::cout<<",";std::cout<<"{\"first\":\""<<v.front<<"\",\"key_count\":"<<v.count<<",\"representative\":";pk(v.key);std::cout<<"}";}std::cout<<"]}";}std::cout<<"]}\n";
}
