// Complete public-book fork census; physical affine prefix outputs, integer counts.
// One process, one thread. No random subset is used for exact expectations.
#include <array>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <iterator>
#include <string>
#include <unordered_map>
#include <vector>
struct Cell {std::string id;int A,alpha;std::vector<int> beta,read;};
struct Pair {uint32_t a,b;};
int mod(int x){x%=83;return x<0?x+83:x;}
int main(int argc,char**argv){
 assert(argc==6);
 std::ifstream cf(argv[1]);int nk;cf>>nk;std::vector<Cell> keys;
 for(int i=0;i<nk;i++){Cell k;cf>>k.id>>k.A>>k.alpha;k.beta.resize(k.A);k.read.resize(k.A);for(int&x:k.beta)cf>>x;for(int&x:k.read)cf>>x;keys.push_back(k);}
 std::ifstream f(argv[2],std::ios::binary);std::string s((std::istreambuf_iterator<char>(f)),{});assert(s.size()>129);
 int A=std::stoi(argv[5]);for(unsigned char c:s)assert(c>=1&&c<=A);
 std::unordered_map<uint64_t,std::vector<int>> groups;groups.reserve(s.size());uint64_t code=0,base=1;
 for(int j=0;j<9;j++)base*=31;
 for(int i=0;i<(int)s.size();i++){
  if(i>=10)code-=(unsigned char)s[i-10]*base;
  code=code*31+(unsigned char)s[i];int at=i+1;
  if(at>=10&&at+128<(int)s.size())groups[code].push_back(at);
 }
 std::vector<Pair> pairs;std::vector<unsigned char> durations;std::array<uint64_t,129> hist{};
 for(const auto&[key,ps]:groups)for(int i=0;i<(int)ps.size();i++)for(int j=i+1;j<(int)ps.size();j++){
  int a=ps[i],b=ps[j];if(s[a]==s[b])continue;
  int K=1;while(K<128&&s[a+K]!=s[b+K])K++;
  pairs.push_back({(uint32_t)a,(uint32_t)b});durations.push_back(K);hist[K]++;
 }
 groups.clear();groups.rehash(0);
 std::ofstream pf(argv[4],std::ios::binary);pf.write((const char*)pairs.data(),pairs.size()*sizeof(Pair));pf.close();
 std::ofstream out(argv[3]);out<<"{\"forks\":"<<pairs.size()<<",\"histogram\":[";
 for(int k=0;k<=128;k++){if(k)out<<',';out<<hist[k];}out<<"],\"cells\":[";bool first=true;
 for(const Cell&k:keys){if(k.A!=A)continue;
  std::vector<int> power(s.size()+1,1),prefix(s.size()+1,0),inverse(s.size()+1,1);
  int ia=1;while(k.alpha*ia%83!=1)ia++;
  for(size_t t=0;t<s.size();t++){
   power[t+1]=power[t]*k.alpha%83;inverse[t+1]=inverse[t]*ia%83;
   prefix[t+1]=(prefix[t]+power[t]*k.beta[(unsigned char)s[t]-1])%83;
  }
  std::vector<unsigned char> outputs(s.size());std::array<uint64_t,32> natural{},absorbed{},sink{};uint64_t collision=0;
  for(const auto&p:pairs)collision+=k.beta[(unsigned char)s[p.a]-1]==k.beta[(unsigned char)s[p.b]-1];
  for(int lag=1;lag<=32;lag++){
   for(size_t a=0;a+lag<s.size();a++)outputs[a]=mod(inverse[a]*(prefix[a+lag]-prefix[a])+power[lag]*k.read[(unsigned char)s[a+lag]-1]);
   uint64_t full=0,diff=0,stop=0;
   for(size_t i=0;i<pairs.size();i++){
    const Pair&p=pairs[i];bool hit=outputs[p.a]==outputs[p.b];full+=hit;
    if(durations[i]>lag)diff+=hit;
    if(durations[i]==lag)stop+=hit;
   }
   natural[lag-1]=full;absorbed[lag-1]=diff;sink[lag-1]=stop;
  }
  uint64_t joined=0;for(int lag=0;lag<32;lag++){joined+=sink[lag];absorbed[lag]+=joined;}
  if(!first)out<<',';first=false;out<<"{\"id\":\""<<k.id<<"\",\"collision_forks\":"<<collision<<",\"natural_counts\":[";
  for(int t=0;t<32;t++){if(t)out<<',';out<<natural[t];}out<<"],\"absorbed_counts\":[";
  for(int t=0;t<32;t++){if(t)out<<',';out<<absorbed[t];}out<<"],\"joined_at_K\":[";
  for(int t=0;t<32;t++){if(t)out<<',';out<<sink[t];}out<<"]}";
  std::cerr<<k.id<<" A="<<A<<" forks="<<pairs.size()<<" complete\n";
 }
 out<<"]}\n";
}
