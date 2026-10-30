// Complete within-book census: same previous 10 letters, unequal next letter.
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <iterator>
#include <string>
#include <unordered_map>
#include <vector>
int main(int argc,char**argv){
  assert(argc==3);std::ifstream f(argv[1],std::ios::binary);std::string s((std::istreambuf_iterator<char>(f)),{});
  std::unordered_map<uint64_t,std::vector<int>> groups;groups.reserve(s.size());uint64_t code=0,base=1;
  for(int j=0;j<9;j++)base*=31;
  for(int i=0;i<(int)s.size();i++){
    if(i>=10)code-=(unsigned char)s[i-10]*base;
    code=code*31+(unsigned char)s[i];
    int at=i+1;if(at>=10&&at+128<(int)s.size())groups[code].push_back(at);
  }
  std::vector<unsigned long long> hist(129,0);unsigned long long eligible=0,contexts=0,overlap=0;
  for(const auto& [key,ps]:groups){if(ps.size()<2)continue;bool used=false;
    for(int i=0;i<(int)ps.size();i++)for(int j=i+1;j<(int)ps.size();j++){
      int a=ps[i],b=ps[j];if(s[a]==s[b])continue;used=true;eligible++;overlap+=(b-a<10);
      int k=1;while(k<128&&s[a+k]!=s[b+k])k++;hist[k]++;
    }contexts+=used;
  }
  std::ofstream o(argv[2]);o<<"{\"eligible_fork_pairs\":"<<eligible<<",\"contexts_with_fork\":"<<contexts<<",\"overlapping_phrase_pairs\":"<<overlap<<",\"histogram\":[";
  for(int k=0;k<=128;k++){if(k)o<<",";o<<hist[k];}o<<"]}\n";
}
