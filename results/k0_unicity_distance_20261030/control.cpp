// Independent forward card-location oracle vs support.cpp's normalized inverse DFA.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <functional>
#include <iostream>
#include <map>

#include <numeric>
#include <random>
#include <set>
#include <stdexcept>
#include <vector>
using P=std::array<int,5>; using V=std::vector<uint32_t>;
int parity(const P&p){int z=0;for(int i=0;i<5;i++)for(int j=i+1;j<5;j++)z^=p[i]>p[j];return z;}
uint64_t tests=0,positive=0,ticks=0;std::vector<std::vector<uint64_t>>hits(13);std::array<P,2>us,inv;
void forward(int t,P pos,P bind,int used,uint64_t kernel){
 hits[t][kernel/64]|=uint64_t(1)<<(kernel%64);if(t==12)return;
 for(int a=0;a<2;a++){
  auto it=std::find(pos.begin(),pos.end(),a);int face=it-pos.begin();auto b=bind;int un=used;if(b[face]<0)b[face]=un++;
  P next=pos;for(int&x:next)x=inv[a][x];ticks++;forward(t+1,next,b,un,kernel*5+b[face]);
 }
}
int main(int argc,char**argv){
 if(argc!=3)throw std::runtime_error("automaton.bin receipt.json");std::ifstream f(argv[1],std::ios::binary);uint32_t n,k;f.read((char*)&n,4);f.read((char*)&k,4);if(n!=5||k!=51840)throw std::runtime_error("dimension");
 std::vector<uint64_t>keys(k);f.read((char*)keys.data(),k*8);std::vector<std::array<int32_t,5>>d(k);f.read((char*)d.data(),k*5*4);if(!f)throw std::runtime_error("automaton read");
 // Exact equivalence of named encryption maps: input-labelled partition refinement.
 std::vector<uint32_t>col(k,0),nc(k);int nclass=1,rounds=0;
 while(true){std::map<std::array<int64_t,4>,uint32_t>m;for(uint32_t i=0;i<k;i++){int r0=keys[i]&7,r1=(keys[i]>>3)&7;std::array<int64_t,4>s={r0,r1,col[d[i][r0]],col[d[i][r1]]};auto[it,b]=m.emplace(s,m.size());nc[i]=it->second;}rounds++;bool stop=m.size()==size_t(nclass);nclass=m.size();col.swap(nc);if(stop)break;}
 uint64_t size=1;for(int l=0;l<=12;l++){hits[l].resize((size+63)/64);size*=5;}
 std::vector<P>perms;P id={0,1,2,3,4},p=id;do{perms.push_back(p);}while(std::next_permutation(p.begin(),p.end()));int pairs=0;
 for(auto&a:perms)if(a[0]!=0&&a[1]!=0)for(auto&b:perms)if(b[0]!=1&&b[1]!=1&&parity(a)==parity(b)){
  us={a,b};for(int j=0;j<2;j++)for(int i=0;i<5;i++)inv[j][us[j][i]]=i;pairs++;P bind;bind.fill(-1);forward(0,id,bind,0,0);
 }
 std::vector<uint64_t>targets(13),weighted(13),accepted(13),named(13);std::vector<int>w;V all(k);std::iota(all.begin(),all.end(),0);std::vector<int>first_bad;
 std::function<void(int,int,int,uint64_t,const V&)>check=[&](int l,int mx,int last,uint64_t code,const V&v){
  targets[l]++;bool oracle=(hits[l][code/64]>>(code%64))&1,got=!v.empty();tests++;if(oracle!=got)throw std::runtime_error("WORD MISMATCH");
  uint64_t weight=1;for(int i=0;i<=mx;i++)weight*=5-i;weighted[l]+=weight;if(got){positive++;accepted[l]++;named[l]+=weight;}else if(first_bad.empty())first_bad=w;
  if(l==12)return;
  for(int c=0;c<=std::min(4,mx+1);c++)if(c!=last){V next;for(auto i:v)if(d[i][c]>=0)next.push_back(d[i][c]);std::sort(next.begin(),next.end());next.erase(std::unique(next.begin(),next.end()),next.end());w.push_back(c);check(l+1,std::max(mx,c),c,code*5+c,next);w.pop_back();}
 };
 check(0,-1,-1,0,all);
 std::mt19937 rng(388000000);int plant_pass=0,corrupt_fit=0,corrupt_unfit=0,plant_ticks=0;std::vector<int>bad_example,good_example;
 auto accept=[&](const std::vector<int>&w){V s=all;for(int c:w){V v;for(auto j:s)if(d[j][c]>=0)v.push_back(d[j][c]);std::sort(v.begin(),v.end());v.erase(std::unique(v.begin(),v.end()),v.end());s.swap(v);if(s.empty())return false;}return true;};
 for(int trial=0;trial<64;trial++){
  uint32_t idx=rng()%k;auto z=keys[idx];std::array<int,2>read;for(int&a:read){a=z&7;z>>=3;}for(auto&u:us)for(int&i:u){i=z&7;z>>=3;}for(int a=0;a<2;a++)for(int i=0;i<5;i++)inv[a][us[a][i]]=i;
  p=id;std::vector<int>cipher;for(int t=0;t<32;t++){int a=rng()%2;int c=std::find(p.begin(),p.end(),read[a])-p.begin();cipher.push_back(c);for(int&x:p)x=inv[a][x];plant_ticks++;}if(!accept(cipher))throw std::runtime_error("plant lost");plant_pass++;
  for(int j=0;j<32;j++){auto c=cipher;c[j]=(c[j]+1)%5;if(accept(c)){corrupt_fit++;if(good_example.empty())good_example=c;}else{corrupt_unfit++;if(bad_example.empty())bad_example=c;}}
 }
 std::ofstream out(argv[2]);out<<"{\"status\":\"PASS\",\"independent_action_pairs\":"<<pairs<<",\"forward_scatter_ticks\":"<<ticks<<",\"kernel_words_checked\":"<<tests<<",\"named_maps_K_eff\":"<<nclass<<",\"map_refinement_rounds\":"<<rounds<<",\"planted_pass\":"<<plant_pass<<",\"planted_ticks\":"<<plant_ticks<<",\"corrupted_supported\":"<<corrupt_fit<<",\"corrupted_unsupported\":"<<corrupt_unfit<<",\"lengths\":[";
 for(int l=0;l<=12;l++){if(l)out<<',';out<<"{\"L\":"<<l<<",\"kernels\":"<<targets[l]<<",\"realizable_kernels\":"<<accepted[l]<<",\"named_total\":"<<weighted[l]<<",\"named_realizable\":"<<named[l]<<"}";}out<<"],\"first_unsupported_kernel\":[";for(size_t i=0;i<first_bad.size();i++){if(i)out<<',';out<<first_bad[i];}out<<"]}\n";
 std::cout<<"PASS "<<tests<<" kernels, effective maps "<<nclass<<"\n";
}
