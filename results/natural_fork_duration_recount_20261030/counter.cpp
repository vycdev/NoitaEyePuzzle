#include <fstream>
#include <iostream>
#include <iterator>
#include <string>
#include <unordered_map>
#include <vector>
#include <array>
int main(int argc,char**argv) {
 if(argc!=2) return 2;
 std::ifstream in(argv[1],std::ios::binary); std::string s((std::istreambuf_iterator<char>(in)),{});
 std::unordered_map<std::string,std::vector<int>> index;
 for(int p=10;p+128<(int)s.size();++p) index[s.substr(p-10,10)].push_back(p);
 std::array<unsigned long long,129> h{}; unsigned long long count=0, contexts=0, overlaps=0;
 for(auto &entry:index) { bool used=false; auto &v=entry.second;
  for(size_t i=0;i<v.size();++i) for(size_t j=i+1;j<v.size();++j) {
   int a=v[i],b=v[j]; if(s[a]==s[b]) continue;
   used=true; ++count; overlaps+=(b-a<10); int k=1;
   while(k<128 && s[a+k]!=s[b+k]) ++k; ++h[k];
  } contexts+=used;
 }
 std::cout<<"{\"eligible_fork_pairs\":"<<count<<",\"contexts_with_fork\":"<<contexts<<",\"overlapping_phrase_pairs\":"<<overlaps<<",\"histogram\":[";
 for(int k=0;k<=128;++k) {if(k) std::cout<<','; std::cout<<h[k];} std::cout<<"]}";
}
