#include <array>
#include <cstdint>
#include <fstream>
#include <map>
#include <iostream>
int main(int argc, char** argv) {
 if(argc!=2) return 2;
 std::map<std::array<int,8>,uint64_t> counts;
 for(uint32_t code=0;code<(1u<<24);++code) {
  uint32_t x=code; std::array<int,8> a{};
  for(int i=0;i<8;++i){++a[x&7u];x>>=3;}
  ++counts[a];
 }
 std::ofstream f(argv[1]); uint64_t total=0;
 for(auto const& [a,n]:counts){for(int x:a)f<<x<<' ';f<<n<<'\n';total+=n;}
 std::cout<<counts.size()<<' '<<total<<'\n';
}
