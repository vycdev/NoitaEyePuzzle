// Replays the SAME 64 step388 controls, with an independent physical decoder.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <random>
#include <stdexcept>
#include <vector>
struct K{std::array<int,2>r;std::array<std::array<int,5>,2>inv;};
int main(int argc,char**argv){
 if(argc!=3)throw std::runtime_error("automaton.bin receipt");std::ifstream f(argv[1],std::ios::binary);uint32_t n,m;f.read((char*)&n,4);f.read((char*)&m,4);if(n!=5||m!=51840)throw std::runtime_error("size");std::vector<uint64_t>code(m);f.read((char*)code.data(),8*m);std::vector<std::array<int32_t,5>>delta(m);f.read((char*)delta.data(),20*m);if(!f)throw std::runtime_error("input");
 std::vector<K>keys(m);for(uint32_t i=0;i<m;i++){auto z=code[i];for(int&a:keys[i].r){a=z&7;z>>=3;}for(auto&inv:keys[i].inv)for(int j=0;j<5;j++){int v=z&7;z>>=3;inv[v]=j;}}
 uint64_t attempted=0,ticks=0;
 auto physical=[&](const std::vector<int>&c){for(auto&k:keys){attempted++;std::array<int,5>pos={0,1,2,3,4};bool ok=true;for(int face:c){ticks++;int a=pos[face]==k.r[0]?0:pos[face]==k.r[1]?1:-1;if(a<0){ok=false;break;}for(int&x:pos)x=k.inv[a][x];}if(ok)return true;}return false;};
 auto normalized=[&](const std::vector<int>&c){std::vector<uint32_t>s(m);std::iota(s.begin(),s.end(),0);for(int face:c){std::vector<uint32_t>v;for(auto j:s)if(delta[j][face]>=0)v.push_back(delta[j][face]);std::sort(v.begin(),v.end());v.erase(std::unique(v.begin(),v.end()),v.end());s.swap(v);if(s.empty())return false;}return true;};
 std::mt19937 rng(388000000);int plants=0,yes=0,no=0;
 for(int trial=0;trial<64;trial++){
  uint32_t idx=rng()%m;auto&k=keys[idx];std::array<int,5>pos={0,1,2,3,4};std::vector<int>c;
  for(int t=0;t<32;t++){int a=rng()%2;int face=std::find(pos.begin(),pos.end(),k.r[a])-pos.begin();c.push_back(face);for(int&x:pos)x=k.inv[a][x];}
  if(!physical(c)||!normalized(c))throw std::runtime_error("plant failed");plants++;
  for(int j=0;j<32;j++){auto x=c;x[j]=(x[j]+1)%5;bool a=physical(x),b=normalized(x);if(a!=b)throw std::runtime_error("corruption mismatch");if(a)yes++;else no++;}
 }
 if(plants!=64||yes!=92||no!=1956)throw std::runtime_error("original trial replay changed");
 std::ofstream o(argv[2]);o<<"{\"status\":\"PASS\",\"same_original_trials\":true,\"namespace_base\":388000000,\"plants\":"<<plants<<",\"corruptions_checked_word_by_word\":2048,\"corrupted_supported\":"<<yes<<",\"corrupted_unsupported\":"<<no<<",\"physical_initial_keys_examined\":"<<attempted<<",\"physical_character_checks\":"<<ticks<<",\"decoder\":\"Original fixed key; scatter every face position with inverse U; never conjugate actions or use normalized transitions for the physical verdict.\"}\n";
 std::cout<<"PASS physical corruption audit, "<<ticks<<" checks\n";
}
