// Step 388. Serial exact positive-support automaton, no ciphertext inputs.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <numeric>
#include <set>
#include <stdexcept>
#include <unordered_map>
#include <vector>
using P=std::array<int,8>;
using V=std::vector<uint32_t>;
int N,A; P ID;
int parity(const P&p){int b=0;for(int i=0;i<N;i++)for(int j=i+1;j<N;j++)b^=p[i]>p[j];return b;}
uint64_t key(const std::vector<int>&r,const std::vector<P>&u){uint64_t z=0;int b=0;for(int x:r){z|=uint64_t(x)<<b;b+=3;}for(auto&p:u)for(int i=0;i<N;i++){z|=uint64_t(p[i])<<b;b+=3;}return z;}
void unpack(uint64_t z,std::vector<int>&r,std::vector<P>&u){for(int&i:r){i=z&7;z>>=3;}for(auto&p:u)for(int i=0;i<N;i++){p[i]=z&7;z>>=3;}}
P conj(const P&p,const P&g){P q=ID;for(int i=0;i<N;i++)q[g[i]]=g[p[i]];return q;}
struct VH{size_t operator()(const V&v)const{size_t h=0x9e3779b97f4a7c15ULL;for(auto x:v)h=(h^(x+0x9e3779b9+(h<<6)+(h>>2)));return h;}};
std::string str128(__uint128_t z){if(!z)return "0";std::string s;while(z){s+=char('0'+z%10);z/=10;}std::reverse(s.begin(),s.end());return s;}
int main(int argc,char**argv){
 if(argc!=7)throw std::runtime_error("N A maxL max_subsets seconds prefix");
 N=std::stoi(argv[1]);A=std::stoi(argv[2]);int maxL=std::stoi(argv[3]),maxsets=std::stoi(argv[4]);double cap=std::stod(argv[5]);std::string out=argv[6];
 if(N>7||A!=2)throw std::runtime_error("pilot supports A2 N<=7");
 auto begin=std::chrono::steady_clock::now();auto elapsed=[&](){return std::chrono::duration<double>(std::chrono::steady_clock::now()-begin).count();};
 std::iota(ID.begin(),ID.end(),0);std::vector<P>perms;P p=ID;do{perms.push_back(p);}while(std::next_permutation(p.begin(),p.begin()+N));
 uint64_t forecast=uint64_t(N)*(N-1);uint64_t fac=1;for(int i=1;i<N;i++)fac*=i;uint64_t one=(N-A)*fac;forecast*=one*one/2;
 std::cerr<<"raw coordinate-quotient states "<<forecast<<"\n";
 if(forecast>5000000) {std::cout<<"{\"status\":\"FORECAST_LIMIT\",\"states\":"<<forecast<<"}\n";return 0;}
 std::vector<uint64_t>keys;keys.reserve(forecast);std::vector<int>r(A);std::vector<P>u(A);
 for(r[0]=0;r[0]<N;r[0]++)for(r[1]=0;r[1]<N;r[1]++)if(r[0]!=r[1]){
  std::vector<P>leg[2][2];for(auto&p:perms)for(int a=0;a<A;a++){bool ok=true;for(int b=0;b<A;b++)ok&=p[r[b]]!=r[a];if(ok)leg[a][parity(p)].push_back(p);}
  for(int b=0;b<2;b++)for(auto&p:leg[0][b])for(auto&q:leg[1][b]){u={p,q};keys.push_back(key(r,u));}
 }
 std::sort(keys.begin(),keys.end());auto findkey=[&](uint64_t z){auto it=std::lower_bound(keys.begin(),keys.end(),z);if(it==keys.end()||*it!=z)throw std::runtime_error("transition closure");return uint32_t(it-keys.begin());};
 std::vector<std::array<int32_t,8>>delta(keys.size());
 for(size_t i=0;i<keys.size();i++){
  delta[i].fill(-1);unpack(keys[i],r,u);
  for(int a=0;a<A;a++){auto g=u[a];std::vector<int>nr=r;std::vector<P>nu=u;for(int&x:nr)x=g[x];for(auto&x:nu)x=conj(x,g);delta[i][r[a]]=findkey(key(nr,nu));}
 }
 // Equality of future ciphertext languages, NOT encryption-map equality.
 std::vector<uint32_t>color(keys.size(),0),nc(keys.size());int nclasses=1,iterations=0;
 while(true){std::map<std::array<int32_t,8>,uint32_t>classes;for(size_t i=0;i<keys.size();i++){std::array<int32_t,8>s; s.fill(-2);for(int c=0;c<N;c++)s[c]=delta[i][c]<0?-1:color[delta[i][c]];auto[it,added]=classes.emplace(s,classes.size());nc[i]=it->second;}
  iterations++;bool stable=classes.size()==size_t(nclasses);color.swap(nc);nclasses=classes.size();std::cerr<<"minimize "<<iterations<<" "<<nclasses<<"\n";if(stable)break;
 }
 std::vector<std::array<int32_t,8>>md(nclasses);std::vector<uint32_t>rep(nclasses);
 for(size_t i=0;i<keys.size();i++){rep[color[i]]=i;for(int c=0;c<N;c++)md[color[i]][c]=delta[i][c]<0?-1:color[delta[i][c]];}
 // Explicit face permutation group: exact canonicalization of candidate subsets.
 std::vector<std::vector<uint32_t>>images(perms.size(),std::vector<uint32_t>(nclasses));
 for(size_t k=0;k<perms.size();k++)for(int i=0;i<nclasses;i++){unpack(keys[rep[i]],r,u);for(int&x:r)x=perms[k][x];for(auto&x:u)x=conj(x,perms[k]);images[k][i]=color[findkey(key(r,u))];}
 std::cerr<<"automorphisms ready at "<<elapsed()<<"\n";
 auto canonical=[&](V v){
  std::sort(v.begin(),v.end());v.erase(std::unique(v.begin(),v.end()),v.end());if(v.empty())return v;
  std::array<uint32_t,8>cnt{};for(auto i:v)for(int c=0;c<N;c++)cnt[c]+=md[i][c]>=0;
  std::array<uint32_t,8>ordered=cnt;std::sort(ordered.begin(),ordered.begin()+N);
  V best;for(size_t k=0;k<perms.size();k++){bool ok=true;for(int c=0;c<N;c++)if(cnt[c]!=ordered[perms[k][c]]){ok=false;break;}if(!ok)continue;V w;w.reserve(v.size());for(auto i:v)w.push_back(images[k][i]);std::sort(w.begin(),w.end());if(best.empty()||w<best)best.swap(w);}
  return best;
 };
 std::vector<V>sets;std::vector<std::vector<std::pair<uint32_t,int>>>edges;std::unordered_map<V,uint32_t,VH>lookup;
 V initial(nclasses);std::iota(initial.begin(),initial.end(),0);initial=canonical(initial);sets.push_back(initial);lookup.emplace(initial,0);edges.emplace_back();
 std::vector<__uint128_t>counts(1,1);std::ofstream curves(out+"_curves.jsonl");std::ofstream progress(out+"_progress.jsonl");
 curves<<"{\"L\":0,\"realizable\":\"1\",\"denominator\":\"1\",\"fraction\":1}\n";curves.flush();
 __uint128_t den=1;size_t done=0;bool tail=false,limited=false;
 for(int l=1;l<=maxL;l++){
  std::vector<__uint128_t>next(sets.size());size_t upto=counts.size();
  for(size_t i=0;i<upto;i++)if(counts[i]){
   if(edges[i].empty()){
    V ss=sets[i];std::map<uint32_t,int>dest;
    for(int c=0;c<N;c++){
     V v;v.reserve(ss.size());for(auto s:ss)if(md[s][c]>=0)v.push_back(md[s][c]);if(v.empty())continue;v=canonical(std::move(v));
     auto it=lookup.find(v);uint32_t j;if(it==lookup.end()){j=sets.size();lookup.emplace(v,j);sets.push_back(std::move(v));edges.emplace_back();}else j=it->second;dest[j]++;
    }
    for(auto [j,m]:dest)edges[i].push_back({j,m});
    done++;
   }
   if(next.size()<sets.size())next.resize(sets.size());for(auto[j,m]:edges[i])next[j]+=counts[i]*m;
   if(sets.size()>size_t(maxsets)||elapsed()>cap){limited=true;break;}
  }
  if(limited)break;counts.swap(next);__uint128_t sum=0;size_t active=0;for(auto z:counts){sum+=z;active+=z!=0;}den=l==1?N:den*(N-1);
  double f=(long double)sum/(long double)den;
  curves<<"{\"L\":"<<l<<",\"realizable\":\""<<str128(sum)<<"\",\"denominator\":\""<<str128(den)<<"\",\"fraction\":"<<std::scientific<<f<<",\"subsets\":"<<sets.size()<<",\"active\":"<<active<<",\"seconds\":"<<elapsed()<<"}\n";curves.flush();
  progress<<"{\"L\":"<<l<<",\"sets\":"<<sets.size()<<",\"seconds\":"<<elapsed()<<"}\n";progress.flush();std::cerr<<"L "<<l<<" f "<<f<<" subsets "<<sets.size()<<" t "<<elapsed()<<"\n";
  if(f<.001){tail=true;break;}
 }
 std::ofstream summary(out+"_summary.json");summary<<"{\"N\":"<<N<<",\"A\":"<<A<<",\"coordinate_quotient_keys\":"<<keys.size()<<",\"future_language_classes\":"<<nclasses<<",\"minimization_rounds\":"<<iterations<<",\"subsets\":"<<sets.size()<<",\"computed_edges\":"<<done<<",\"tail_reached\":"<<(tail?"true":"false")<<",\"limited\":"<<(limited?"true":"false")<<",\"seconds\":"<<elapsed()<<"}\n";
 std::ofstream raw(out+"_automaton.bin",std::ios::binary);uint32_t nn=N,kk=keys.size();raw.write((char*)&nn,4);raw.write((char*)&kk,4);raw.write((char*)keys.data(),8*keys.size());for(auto&row:delta)raw.write((char*)row.data(),4*N);
 std::cout<<"finished seconds "<<elapsed()<<"\n";
}
